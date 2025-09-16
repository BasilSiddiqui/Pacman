A compact, single-file Pac-Man clone written in Python + Pygame.
This repository contains `pacman.py`, a self-contained game that uses only primitives (no external assets) and is easy to run and modify.

---

# Features

* Single-file implementation: `pacman.py`
* No external assets — everything is drawn with Pygame primitives
* Basic ghost AI, pellets, power-pellets, score tracking, win/lose screens
* Easy-to-edit ASCII maze (the `LEVEL` array) so you can design your own maps
* Runs on Windows/macOS/Linux where Python + Pygame are available

---

# Requirements

* Python 3.10 — 3.12 (tested with Python 3.12)
* pygame (tested with pygame 2.6.x)

Install pygame using pip (regular terminal or Anaconda Prompt):

```bash
pip install pygame
```

If you use a conda-managed environment:

```bash
# create env (optional)
conda create -n pacman python=3.12
conda activate pacman

# then install pygame with pip
pip install pygame
```

---

# How to run

1. Save `pacman.py` to a folder (for example `C:\Users\yourname\OneDrive\Desktop` or `~/Desktop`).
2. Open Terminal / Command Prompt / Anaconda Prompt and `cd` to that folder:

Windows (example):

```bash
cd "C:\Users\yourname\OneDrive\Desktop"
python pacman.py
```

macOS / Linux:

```bash
cd ~/Desktop
python3 pacman.py
```

If `pygame` prints `Hello from the pygame community` and the game window doesn't appear, ensure you ran the script file (e.g. `python pacman.py`) — not `python -m pygame` or `import pygame` in the interpreter.

---

# Controls

* Arrow keys — move Pac-Man
* ESC — quit

---

# Maze / Level editing

The maze is the `LEVEL` list near the top of the file. Each string is one row. The code expects a square grid of `ROWS = 21` × `COLS = 21`. Characters:

* `#` — wall
* `.` — pellet
* `o` — power pellet
* ` ` (space) — empty
* `P` — player start
* `G` — ghost start

**Important:** Every row must have exactly 21 characters and there must be 21 rows. If you change the maze and see an `IndexError: list index out of range`, check that every row has 21 characters (pad with spaces `" "` if needed).

---

# Common issues & fixes

* **IndexError: list index out of range** — usually because a row in `LEVEL` has the wrong length or `LEVEL` has the wrong number of rows. Make each line length = `COLS` (21) and number of lines = `ROWS` (21).
* **Game spawns too close to ghost** — edit `LEVEL` to move `P` and `G` further apart, or ask to modify code to implement lives/start invulnerability.
* **No window appears after running** — make sure you ran the script file (`python pacman.py`) and not an interactive `python` session with `import pygame`. Also ensure Pygame installed correctly.

---

# Possible improvements (ideas)

* Add lives and a HUD showing remaining lives
* Add sound effects and background music
* Replace primitive graphics with sprite sheets
* Smarter ghost AI (A\* pathfinding / chase/scatter/frightened modes)
* Multiple levels and level loader
* Save high scores to a local file
* Package as an executable using PyInstaller

If you want any of these, tell me which and I’ll update `pacman.py`.

---

# Contributing

This is a personal/learning project — feel free to:

* Fork / modify the `LEVEL` maze
* Submit a PR with enhancements (sound, better AI, UI polish)
* Open an issue if you find a bug

If you want, I can create a polished README, include screenshots, or prepare a release build.

---

# License

Include whatever license you prefer. Example (MIT):

```
MIT License

Copyright (c) 2025 Your Name

Permission is hereby granted...
```

(Replace with your chosen license text.)

---

# Credits

* Built with Python and Pygame
* Minimalist design — drawn with primitives for learning and quick edits

---
