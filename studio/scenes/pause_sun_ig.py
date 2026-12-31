"""Instagram 7.5 s cut of pause_sun (same scene, IG flag from the file name)."""
import os, runpy
os.environ["SUN_IG"] = "1"
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pause_sun.py"), run_name="__main__")
