"""Rebuilds every board, then the site. Needs Python 3.10+ and numpy."""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
BOARDS = ["site_page", "complogo", "comp", "compmas", "w3", "g0", "g3", "priv", "sitegen"]

for name in BOARDS:
    subprocess.run([sys.executable, str(HERE / (name + ".py"))], check=True)
