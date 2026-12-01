"""Rebuilds every board of the canvas into design/canvas/project/, and then the site: its assets
(site_page.py) and every page, from the games under data/games/ (sitegen.py).

    python design/gen/build.py

Needs Python 3.10 or later and numpy. Each generator also runs on its own and takes the board height
as its only argument (python design/gen/w3.py 4370).
"""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
BOARDS = ["site_page", "complogo", "comp", "compmas", "w3", "g0", "g3", "priv", "sitegen"]

for name in BOARDS:
    subprocess.run([sys.executable, str(HERE / (name + ".py"))], check=True)
