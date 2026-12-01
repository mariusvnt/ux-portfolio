"""ACE's screens for the monitor (public/media/ace/), from the raw Blender
captures in the ACE project (portfolio/screenshots/raw/).

usage: python scripts/ace-screens.py <raw folder> <out folder>

Each capture is Blender's whole window, 2560 by 1369: wider than the
monitor's 16:9 screen. Rather than crop it, its top bar and status bar,
whose outer rows are one plain colour, grow by 37 px each, so the window
fills the screen whole.

The Add menu was captured over the node editor alone
(01_addmenu_ace_area.png); the view under it is the one in 04_modes.png,
so the menu, and only the menu, is set into that window, where the
editor sits.
"""
import sys
from pathlib import Path

from PIL import Image

raw, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)

PAD = 37
BAR = (24, 24, 24)  # Blender's top bar and status bar, at their outer edge

# The node editor's place in the window (left, top), and the Add menu with
# its Audio Core Engine submenu, in the editor's own pixels.
EDITOR = (761, 26)
MENU = (341, 150, 1154, 743)

SCREENS = {
    "add-menu": "04_modes",
    "loudness": "02_scale",
    "gate": "03_gate",
    "envelope-follow": "04_env_follow",
    "envelope-spring": "04_env_spring",
    "ignored-link": "05_ignored",
    "source": "06_source",
    "audio-preview": "08_preview",
}

for name, capture in SCREENS.items():
    window = Image.open(raw / f"{capture}.png").convert("RGB")
    if name == "add-menu":
        menu = Image.open(raw / "01_addmenu_ace_area.png").convert("RGB").crop(MENU)
        window.paste(menu, (EDITOR[0] + MENU[0], EDITOR[1] + MENU[1]))
    screen = Image.new("RGB", (window.width, window.height + 2 * PAD), BAR)
    screen.paste(window, (0, PAD))
    screen.save(out / f"{name}.webp", quality=90, method=6)
    print(name, screen.size)
