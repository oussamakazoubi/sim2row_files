import argparse
import sys
from boat_oars_rower_s_system import BOR_system
import math
import pandas as pd
import os


# ============================================================
#   THIS CLASS IS FOR GUI — PHYSICS-CONSISTENT
# ============================================================
class S2RSimulation:
    """
    Thin clean API between GUI and BOR_system.
    GUI only receives:
        • frames = dict(segment_name → (p1,p2))
        • dt     = physical timestep
        • csv_data = pandas DataFrame with simulation data
    """

    def __init__(self, yaml_file):
        self.yaml_file = yaml_file
        self._load_bor()
        self.csv_data = None
        self._load_csv_data()

    # ------------------------------------------------------------
    def _load_bor(self):
        """Reset BOR_system for clean deterministic behavior."""
        self.bor = BOR_system(yaml_sim_file=self.yaml_file)
        self.bor.compute_mass()
        self.bor.init_pos()
        self.bor.update_rowers_pos()

    # ------------------------------------------------------------
    def _load_csv_data(self):
        """Load CSV data from root folder if it exists."""
        csv_path = os.path.join(os.path.dirname(self.yaml_file), "data.csv")
        if not os.path.exists(csv_path):
            # Try alternative path (same directory as script)
            csv_path = "data.csv"
        
        if os.path.exists(csv_path):
            try:
                self.csv_data = pd.read_csv(csv_path)
            except Exception as e:
                print(f"Warning: Could not load CSV data: {e}")
                self.csv_data = None
        else:
            print("Warning: data.csv not found")
            self.csv_data = None

    # ------------------------------------------------------------
    def get_initial_parameters(self):
        rower = self.bor.rower[0]

        return {
            "cadence": rower.stroke_rate,

            "a_sig_legs": rower.a_sig_legs,
            "k_drive_legs": rower.k_drive_legs,
            "k_recovery_legs": rower.k_recovery_legs,
            "leg_catch_Zangle": math.degrees(rower.leg_catch_Zangle),

            "a_sig_trunk": rower.a_sig_trunk,
            "k_drive_trunk": rower.k_drive_trunk,
            "k_recovery_trunk": rower.k_recovery_trunk,
            "trunk_catch_Zangle": math.degrees(rower.trunk_catch_Zangle),

            "a_sig_arms": rower.a_sig_arms,
            "k_drive_arms": rower.k_drive_arms,
            "k_recovery_arms": rower.k_recovery_arms,
            "shoulder_elbow_Zangle": math.degrees(rower.shoulder_elbow_Zangle),
        }

    # ------------------------------------------------------------
    def _apply_parameters(self, params):
        """Apply GUI parameters back into BOR_system."""
        rower = self.bor.rower[0]

        rower.stroke_rate = params["cadence"]
        rower.t_stroke = 60.0 / rower.stroke_rate

        # Legs
        rower.a_sig_legs = params["a_sig_legs"]
        rower.k_drive_legs = params["k_drive_legs"]
        rower.k_recovery_legs = params["k_recovery_legs"]
        rower.leg_catch_Zangle = math.radians(params["leg_catch_Zangle"])

        # Trunk
        rower.a_sig_trunk = params["a_sig_trunk"]
        rower.k_drive_trunk = params["k_drive_trunk"]
        rower.k_recovery_trunk = params["k_recovery_trunk"]
        rower.trunk_catch_Zangle = math.radians(params["trunk_catch_Zangle"])

        # Arms
        rower.a_sig_arms = params["a_sig_arms"]
        rower.k_drive_arms = params["k_drive_arms"]
        rower.k_recovery_arms = params["k_recovery_arms"]
        rower.shoulder_elbow_Zangle = math.radians(params["shoulder_elbow_Zangle"])

    # ------------------------------------------------------------
    def run_simulation(self, params):
        """
        GUI calls this to animate.
        Returns: frames, dt, csv_data
        """
        self._load_bor()
        self._apply_parameters(params)

        rower = self.bor.rower[0]
        rower.t_release_t_stroke_ratio = 1.0 / (1.0 + 1.0 / rower.drive2recovery_ratio)

        v_moy, frames = self.bor.solv_Newton_law_one_stroke(save=True)

        dt = self.bor.timestep_dtc

        return frames, dt, self.csv_data
    
    # ------------------------------------------------------------
    def get_csv_columns(self):
        """Return available CSV columns for graph selection."""
        if self.csv_data is not None:
            return list(self.csv_data.columns)
        return []


# ============================================================
#   CLI ENTRY POINT
# ============================================================

def main():
    parser = argparse.ArgumentParser(description="S2R Rowing Simulation")
    parser.add_argument("yaml", help="Simulation YAML file (e.g. sim.yaml)")
    parser.add_argument("--gui", action="store_true", help="Launch graphical interface")

    args = parser.parse_args()

    if args.gui:
        from gui.main_gui import launch_gui
        launch_gui(args.yaml)
    else:
        print("Running headless simulation...")
        sim = S2RSimulation(args.yaml)
        params = sim.get_initial_parameters()
        frames, dt, csv_data = sim.run_simulation(params)
        print(f"Simulation completed: {len(frames)} frames, dt = {dt:.5f}s")


if __name__ == "__main__":
    main()