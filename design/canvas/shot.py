"""Shoots one board to a PNG with Chrome or Edge, without the canvas runtime (not in the repo)."""
import argparse
import json
import os
import pathlib
import re
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE / "project"
BLOBS = HERE / "_blob"
OUT = HERE / "shots"

CHROMES = [os.environ.get("CHROME", ""),
           r"C:\Program Files\Google\Chrome\Application\chrome.exe",
           r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
           "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
           "/usr/bin/google-chrome", "/usr/bin/chromium"]

# A full-page shot never scrolls, so the scroll fade-ins would stay hidden.
SHOWN = "<style>.rv{animation:none!important}html,body{margin:0}</style>"

# Headless Chrome does not move CSS animations forward by itself, so the page seeks them.
SEEK = ("<script>addEventListener('load',function(){document.getAnimations().forEach(function(a){"
        "try{if(a.timeline!==document.timeline)return;a.pause();a.currentTime=%d}catch(e){}})})</script>")


def chrome():
    return next(c for c in CHROMES if c and os.path.exists(c))


def plain(html, at):
    html = html.replace('<script src="./support.js"></script>', "")
    html = re.sub(r'<script type="text/x-dc"[\s\S]*?</script>', "", html)
    html = re.sub(r"\{\{[^}]*\}\}", "", html)

    def blob(m):
        hit = sorted(BLOBS.glob(m.group(1) + ".*"))
        return hit[0].as_uri() if hit else m.group(0)

    html = re.sub(r"/_blob/([0-9a-f]{32})", blob, html)
    return html.replace("</helmet>", SHOWN + SEEK % (at * 1000) + "</helmet>", 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("board", help="file name in design/canvas/project/")
    ap.add_argument("--at", type=float, default=12, help="second of the motion to stop at")
    ap.add_argument("--width", type=int, help="page width, the board's own by default")
    ap.add_argument("--height", type=int, help="page height, the board's own by default")
    ap.add_argument("--out", help="file name in design/canvas/shots/")
    a = ap.parse_args()

    size = json.loads((PROJECT / "canvas.json").read_text(encoding="utf-8"))["boards"][a.board]
    w, h = a.width or size["w"], a.height or size["h"]
    OUT.mkdir(exist_ok=True)
    page = OUT / ("_" + a.board.replace(".dc.html", ".html"))
    page.write_text(plain((PROJECT / a.board).read_text(encoding="utf-8"), a.at), encoding="utf-8", newline="\n")
    png = OUT / (a.out or a.board.replace(".dc.html", ".png"))
    subprocess.run([chrome(), "--headless", "--hide-scrollbars", "--no-sandbox", "--force-device-scale-factor=1",
                    "--window-size=%d,%d" % (w, h), "--virtual-time-budget=4000",
                    "--screenshot=" + str(png), page.as_uri()], check=True, capture_output=True)
    page.unlink()
    print(png.relative_to(HERE.parent.parent))


main()
