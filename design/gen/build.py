"""Rebuilds every board of the canvas into design/canvas/project/.

    python design/gen/build.py

Needs Python 3.10 or later and numpy. Each generator also runs on its own and takes the board height
as its only argument (python design/gen/w3.py 4370).
"""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
BOARDS = ["complogo", "comp", "compmas", "w3", "g0", "g3", "priv"]

for name in BOARDS:
    subprocess.run([sys.executable, str(HERE / (name + ".py"))], check=True)
