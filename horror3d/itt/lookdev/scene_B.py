import os, runpy
os.environ["LOOK"] = "B"
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "scene.py"), run_name="__main__")
