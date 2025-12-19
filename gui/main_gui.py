import sys
import locale

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QDoubleSpinBox, QSpinBox,
    QPushButton, QGroupBox, QCheckBox,
    QProgressDialog, QMessageBox, QComboBox, QSlider, QScrollArea
)
from PyQt5.QtCore import Qt, QTimer, QLocale
from PyQt5.QtGui import QDoubleValidator

from gui.viewer_3d import Viewer3D
from s2r_run import S2RSimulation


class MainWindow(QMainWindow):
    """
    Main GUI window for the S2R rowing simulation tool.

    Responsibilities
    ----------------
    • Provide user controls for rowing style parameters
    • Launch and manage simulations through S2RSimulation
    • Control playback and visualization via Viewer3D
    • Display simulation metadata (duration, frequency)
    • Allow graph axis selection and display control
    • Allow dynamic graph size adjustment
    • Support both comma and dot as decimal separator
    • Scrollable left panel for small screens
    """

    def __init__(self, yaml_file):
        """Initialize the main window, widgets, layouts, and signal bindings."""
        super().__init__()

        self.setWindowTitle("S2R – Rower Simulator")
        self.resize(1150, 720)

        # ============================================================
        # Simulation backend
        # ============================================================
        self.sim = S2RSimulation(yaml_file)
        initial = self.sim.get_initial_parameters()

        # ============================================================
        # Main layout
        # ============================================================
        main_widget = QWidget()
        main_layout = QHBoxLayout(main_widget)

        # ============================================================
        # LEFT PANEL — CONTROLS (with scroll area)
        # ============================================================
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setMinimumWidth(400)  # Ensure enough width for content + scrollbar
        
        left_panel_widget = QWidget()
        left_panel_widget.setMinimumWidth(380)  # Content width
        left_layout = QVBoxLayout(left_panel_widget)
        
        grid = QGridLayout()

        # ------------------------------------------------------------
        # GLOBAL PARAMETERS
        # ------------------------------------------------------------
        global_box = QGroupBox("Global")
        global_layout = QVBoxLayout()

        self.cadence = self.add_spinbox(
            "Cadence (spm)", initial["cadence"], global_layout
        )

        self.anim_duration_label = QLabel("Animation duration (s): 0.00")
        self.anim_frequency_label = QLabel("Animation frequency (Hz): 0.00")

        self.anim_duration_label.setStyleSheet("color: gray; font-style: italic;")
        self.anim_frequency_label.setStyleSheet("color: gray; font-style: italic;")

        global_layout.addWidget(self.anim_duration_label)
        global_layout.addWidget(self.anim_frequency_label)
        global_box.setLayout(global_layout)

        grid.addWidget(global_box, 1, 1)

        # ------------------------------------------------------------
        # LEGS PARAMETERS
        # ------------------------------------------------------------
        legs_box = QGroupBox("Style – Legs")
        legs_layout = QVBoxLayout()

        self.a_sig_legs = self.add_spinbox("a_sig_legs", initial["a_sig_legs"], legs_layout, step = 0.1)
        self.k_drive_legs = self.add_spinbox("k_drive_legs", initial["k_drive_legs"], legs_layout, step = 0.1)
        self.k_recovery_legs = self.add_spinbox("k_recovery_legs", initial["k_recovery_legs"], legs_layout, step = 0.1)
        self.leg_catch_Zangle = self.add_spinbox(
            "leg_catch_Zangle (deg)", initial["leg_catch_Zangle"], legs_layout
        )

        legs_box.setLayout(legs_layout)
        grid.addWidget(legs_box, 0, 0)

        # ------------------------------------------------------------
        # TRUNK PARAMETERS
        # ------------------------------------------------------------
        trunk_box = QGroupBox("Style – Trunk")
        trunk_layout = QVBoxLayout()

        self.a_sig_trunk = self.add_spinbox("a_sig_trunk", initial["a_sig_trunk"], trunk_layout, step = 0.1)
        self.k_drive_trunk = self.add_spinbox("k_drive_trunk", initial["k_drive_trunk"], trunk_layout, step = 0.1)
        self.k_recovery_trunk = self.add_spinbox("k_recovery_trunk", initial["k_recovery_trunk"], trunk_layout, step = 0.1)
        self.trunk_catch_Zangle = self.add_spinbox(
            "trunk_catch_Zangle (deg)", initial["trunk_catch_Zangle"], trunk_layout
        )

        trunk_box.setLayout(trunk_layout)
        grid.addWidget(trunk_box, 0, 1)

        # ------------------------------------------------------------
        # ARMS PARAMETERS
        # ------------------------------------------------------------
        arms_box = QGroupBox("Style – Arms")
        arms_layout = QVBoxLayout()

        self.a_sig_arms = self.add_spinbox("a_sig_arms", initial["a_sig_arms"], arms_layout, step = 0.1)
        self.k_drive_arms = self.add_spinbox("k_drive_arms", initial["k_drive_arms"], arms_layout, step = 0.1)
        self.k_recovery_arms = self.add_spinbox("k_recovery_arms", initial["k_recovery_arms"], arms_layout, step = 0.1)
        self.shoulder_elbow_Zangle = self.add_spinbox(
            "shoulder_elbow_Zangle (deg)", initial["shoulder_elbow_Zangle"], arms_layout
        )

        arms_box.setLayout(arms_layout)
        grid.addWidget(arms_box, 1, 0)

        left_layout.addLayout(grid)

        # ------------------------------------------------------------
        # GRAPH CONTROLS
        # ------------------------------------------------------------
        graph_box = QGroupBox("Graph Settings")
        graph_layout = QVBoxLayout()

        # Show graph checkbox
        self.checkbox_show_graph = QCheckBox("Show graph")
        self.checkbox_show_graph.setChecked(True)
        graph_layout.addWidget(self.checkbox_show_graph)

        # Get available columns from CSV
        csv_columns = self.sim.get_csv_columns()
        
        if csv_columns:
            # X-axis selection
            x_axis_layout = QHBoxLayout()
            x_axis_layout.addWidget(QLabel("X-axis:"))
            self.combo_x_axis = QComboBox()
            self.combo_x_axis.addItems(csv_columns)
            # Set default to 'time' if available
            if 'time' in csv_columns:
                self.combo_x_axis.setCurrentText('time')
            x_axis_layout.addWidget(self.combo_x_axis)
            graph_layout.addLayout(x_axis_layout)

            # Y-axis selection
            y_axis_layout = QHBoxLayout()
            y_axis_layout.addWidget(QLabel("Y-axis:"))
            self.combo_y_axis = QComboBox()
            self.combo_y_axis.addItems(csv_columns)
            # Set default to second column if available
            if len(csv_columns) > 1:
                self.combo_y_axis.setCurrentIndex(1)
            y_axis_layout.addWidget(self.combo_y_axis)
            graph_layout.addLayout(y_axis_layout)

            # Graph size slider
            size_label = QLabel("Graph size:")
            graph_layout.addWidget(size_label)
            
            size_slider_layout = QHBoxLayout()
            self.graph_size_slider = QSlider(Qt.Horizontal)
            self.graph_size_slider.setMinimum(50)   # 50% of default size
            self.graph_size_slider.setMaximum(200)  # 200% of default size
            self.graph_size_slider.setValue(100)    # 100% = default
            self.graph_size_slider.setTickPosition(QSlider.TicksBelow)
            self.graph_size_slider.setTickInterval(25)
            
            self.graph_size_label = QLabel("100%")
            self.graph_size_label.setMinimumWidth(45)
            self.graph_size_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            
            size_slider_layout.addWidget(self.graph_size_slider)
            size_slider_layout.addWidget(self.graph_size_label)
            graph_layout.addLayout(size_slider_layout)

        else:
            # No CSV data available
            no_data_label = QLabel("No CSV data available")
            no_data_label.setStyleSheet("color: red; font-style: italic;")
            graph_layout.addWidget(no_data_label)
            self.combo_x_axis = None
            self.combo_y_axis = None
            self.checkbox_show_graph.setEnabled(False)
            self.graph_size_slider = None

        graph_box.setLayout(graph_layout)
        left_layout.addWidget(graph_box)

        # ------------------------------------------------------------
        # APPLY BUTTON
        # ------------------------------------------------------------
        self.btn_apply = QPushButton("Apply Changes")
        self.btn_apply.setFixedHeight(40)
        left_layout.addWidget(self.btn_apply)

        # ============================================================
        # PLAYBACK CONTROLS
        # ============================================================
        play_box = QGroupBox("Playback")
        play_layout = QVBoxLayout()

        transport_layout = QHBoxLayout()
        self.btn_play = QPushButton("▶ Play")
        self.btn_pause = QPushButton("⏸ Pause")
        self.btn_reset = QPushButton("⏹ Reset")

        transport_layout.addWidget(self.btn_play)
        transport_layout.addWidget(self.btn_pause)
        transport_layout.addWidget(self.btn_reset)
        play_layout.addLayout(transport_layout)

        # ------------------------------------------------------------
        # FRAME STEPPING
        # ------------------------------------------------------------
        step_box = QGroupBox("Frame stepping")
        step_layout = QHBoxLayout()

        self.btn_step_back = QPushButton("⏮")
        self.btn_step_forward = QPushButton("⏭")

        self.step_spin = QSpinBox()
        self.step_spin.setMinimum(1)
        self.step_spin.setMaximum(10000)
        self.step_spin.setValue(1)

        step_layout.addWidget(self.btn_step_back)
        step_layout.addWidget(QLabel("Frames"))
        step_layout.addWidget(self.step_spin)
        step_layout.addWidget(self.btn_step_forward)
        step_layout.addStretch()

        step_box.setLayout(step_layout)
        play_layout.addWidget(step_box)

        # ------------------------------------------------------------
        # SPEED CONTROLS
        # ------------------------------------------------------------
        speed_box = QGroupBox("Speed")
        speed_box_layout = QVBoxLayout()

        speed_top = QHBoxLayout()
        speed_top.addWidget(QLabel("Multiplier (×)"))

        self.speed_spin = QDoubleSpinBox()
        self.speed_spin.setRange(0.1, 5.0)
        self.speed_spin.setDecimals(2)
        self.speed_spin.setSingleStep(0.05)
        self.speed_spin.setValue(1.0)
        # Allow both comma and dot
        self.speed_spin.setLocale(QLocale.c())
        
        # Override to accept comma as decimal separator
        original_validate = self.speed_spin.validate
        def custom_validate(input_str, pos):
            modified_input = input_str.replace(',', '.')
            return original_validate(modified_input, pos)
        self.speed_spin.validate = custom_validate
        
        original_valueFromText = self.speed_spin.valueFromText
        def custom_valueFromText(text):
            modified_text = text.replace(',', '.')
            return original_valueFromText(modified_text)
        self.speed_spin.valueFromText = custom_valueFromText

        speed_top.addWidget(self.speed_spin)
        speed_top.addStretch()
        speed_box_layout.addLayout(speed_top)

        presets = [0.25, 0.5, 1.0, 1.25, 1.5, 2.0]
        preset_layout = QGridLayout()

        for i, value in enumerate(presets):
            btn = QPushButton(f"{value:g}×")
            btn.setFixedWidth(55)
            btn.clicked.connect(lambda _, v=value: self.speed_spin.setValue(v))
            preset_layout.addWidget(btn, i // 3, i % 3)

        speed_box_layout.addLayout(preset_layout)
        speed_box.setLayout(speed_box_layout)
        play_layout.addWidget(speed_box)

        self.checkbox_loop = QCheckBox("Loop animation")
        self.checkbox_loop.setChecked(True)
        play_layout.addWidget(self.checkbox_loop)

        play_box.setLayout(play_layout)
        left_layout.addWidget(play_box)
        left_layout.addStretch()
        
        # Set the widget for scroll area
        scroll_area.setWidget(left_panel_widget)

        # ============================================================
        # RIGHT PANEL — 3D VIEWER
        # ============================================================
        right_layout = QVBoxLayout()
        self.viewer = Viewer3D(self)
        right_layout.addWidget(self.viewer)

        main_layout.addWidget(scroll_area, 1)
        main_layout.addLayout(right_layout, 4)
        self.setCentralWidget(main_widget)

        # ============================================================
        # SIGNAL CONNECTIONS
        # ============================================================
        self.btn_apply.clicked.connect(self.confirm_parameters)

        self.btn_play.clicked.connect(self.viewer.play)
        self.btn_pause.clicked.connect(self.viewer.pause)
        self.btn_reset.clicked.connect(self.viewer.reset)

        self.btn_step_forward.clicked.connect(
            lambda: self.viewer.step_forward(self.step_spin.value())
        )
        self.btn_step_back.clicked.connect(
            lambda: self.viewer.step_backward(self.step_spin.value())
        )

        self.speed_spin.valueChanged.connect(
            lambda v: setattr(self.viewer, "speed", v)
        )
        self.checkbox_loop.stateChanged.connect(
            lambda s: setattr(self.viewer, "loop_enabled", bool(s))
        )

        # Graph controls connections
        self.checkbox_show_graph.stateChanged.connect(self.on_graph_visibility_changed)
        if self.combo_x_axis:
            self.combo_x_axis.currentTextChanged.connect(self.on_graph_axis_changed)
        if self.combo_y_axis:
            self.combo_y_axis.currentTextChanged.connect(self.on_graph_axis_changed)
        if self.graph_size_slider:
            self.graph_size_slider.valueChanged.connect(self.on_graph_size_changed)

        QTimer.singleShot(0, self.confirm_parameters)


    # ==================================================================
    # GRAPH CONTROL HANDLERS
    # ==================================================================

    def on_graph_visibility_changed(self, state):
        """Handle graph visibility checkbox changes."""
        self.viewer.set_graph_visible(bool(state))

    def on_graph_axis_changed(self):
        """Handle graph axis selection changes."""
        if self.combo_x_axis and self.combo_y_axis:
            x_col = self.combo_x_axis.currentText()
            y_col = self.combo_y_axis.currentText()
            self.viewer.update_graph_axes(x_col, y_col)

    def on_graph_size_changed(self, value):
        """Handle graph size slider changes."""
        # Update label to show percentage
        self.graph_size_label.setText(f"{value}%")
        
        # Update viewer graph size (value is percentage: 50-200)
        self.viewer.set_graph_size_scale(value / 100.0)

    # ==================================================================
    # UTILITIES
    # ==================================================================

    def add_spinbox(self, label_text, default, layout, step=1.0):
        """
        Create a labeled QDoubleSpinBox and add it to a layout.
        Accepts both comma and dot as decimal separator.

        Parameters
        ----------
        label_text : str
            Label displayed next to the spinbox.
        default : float
            Initial value.
        layout : QLayout
            Parent layout.
        step : float, optional
            Increment/decrement step for arrow keys (default = 1.0).
        """
        label = QLabel(label_text)
        spin = QDoubleSpinBox()
        spin.setRange(-2000, 2000)
        spin.setDecimals(4)
        spin.setSingleStep(step)
        spin.setValue(default)
        
        # Use C locale (dot as decimal separator)
        spin.setLocale(QLocale.c())
        
        # Override textFromValue to handle comma input
        original_validate = spin.validate
        def custom_validate(input_str, pos):
            # Replace comma with dot before validation
            modified_input = input_str.replace(',', '.')
            return original_validate(modified_input, pos)
        
        spin.validate = custom_validate
        
        # Override valueFromText to handle comma
        original_valueFromText = spin.valueFromText
        def custom_valueFromText(text):
            # Replace comma with dot before conversion
            modified_text = text.replace(',', '.')
            return original_valueFromText(modified_text)
        
        spin.valueFromText = custom_valueFromText

        layout.addWidget(label)
        layout.addWidget(spin)
        return spin


    # ==================================================================
    # SIMULATION EXECUTION
    # ==================================================================

    def confirm_parameters(self):
        """Run the simulation and load animation frames."""
        self.show_loading()

        params = self.collect_params()

        def run():
            try:
                frames, dt, csv_data = self.sim.run_simulation(params)

                total_time = len(frames) * dt
                frequency = 1.0 / dt

                self.anim_duration_label.setText(
                    f"Animation duration (s): {total_time:.3f}"
                )
                self.anim_frequency_label.setText(
                    f"Animation frequency (Hz): {frequency:.3f}"
                )

                # Load animation with CSV data
                self.viewer.load_animation(frames, dt, csv_data)
                self.viewer.loop_enabled = self.checkbox_loop.isChecked()
                
                # Set initial graph visibility and axes
                self.viewer.set_graph_visible(self.checkbox_show_graph.isChecked())
                if self.combo_x_axis and self.combo_y_axis:
                    x_col = self.combo_x_axis.currentText()
                    y_col = self.combo_y_axis.currentText()
                    self.viewer.update_graph_axes(x_col, y_col)
                
                # Set initial graph size
                if self.graph_size_slider:
                    scale = self.graph_size_slider.value() / 100.0
                    self.viewer.set_graph_size_scale(scale)

            except Exception as e:
                 QMessageBox.critical(
                    self,
                    "Simulation Error",
                    "❌ The simulation failed.\n\n"
                    "Please check your parameters:\n\n"
                    "Technical details:\n"
                    f"{e}"
                )
            finally:
                self.loading.close()

        QTimer.singleShot(100, run)

    def collect_params(self):
        return {
            "cadence": self.cadence.value(),
            "a_sig_legs": self.a_sig_legs.value(),
            "k_drive_legs": self.k_drive_legs.value(),
            "k_recovery_legs": self.k_recovery_legs.value(),
            "leg_catch_Zangle": self.leg_catch_Zangle.value(),
            "a_sig_trunk": self.a_sig_trunk.value(),
            "k_drive_trunk": self.k_drive_trunk.value(),
            "k_recovery_trunk": self.k_recovery_trunk.value(),
            "trunk_catch_Zangle": self.trunk_catch_Zangle.value(),
            "a_sig_arms": self.a_sig_arms.value(),
            "k_drive_arms": self.k_drive_arms.value(),
            "k_recovery_arms": self.k_recovery_arms.value(),
            "shoulder_elbow_Zangle": self.shoulder_elbow_Zangle.value(),
        }

    def show_loading(self):
        self.loading = QProgressDialog(
            "⏳ Running Newton solver...", None, 0, 0, self
        )
        self.loading.setWindowModality(Qt.ApplicationModal)
        self.loading.setCancelButton(None)
        self.loading.show()


def launch_gui(yaml_file):
    app = QApplication(sys.argv)
    window = MainWindow(yaml_file)
    window.show()
    sys.exit(app.exec_())