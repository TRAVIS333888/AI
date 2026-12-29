# Desktop Puppy V3

A playful Windows desktop corgi pet built with Python and PySide6.

## Features
- Pick up the puppy with the left mouse button, drag it, and release to throw it. Gravity, bounce and randomized screen-edge cling reactions are included.
- Right-click the puppy for the activity menu: fetch, mouse chase, hide-and-peek, play dead, upside-down nap, jumping, tug-of-war/bone, random prank, feeding and sleep.
- Always-on-top toggle and optional Windows startup shortcut.
- Multi-monitor-aware screen bounds for movement and throwing.

## Build on GitHub Actions
1. Upload the contents of this folder to the root of your GitHub repository (keep `.github/workflows/build.yml` and `assets/puppy_sheet.png`).
2. Commit to the `main` branch.
3. Open **Actions** and wait for **Build Desktop Puppy V3 for Windows** to complete.
4. Open the successful run and download artifact **DesktopPuppy-V3-Windows-EXE**.
5. Extract it and run `DesktopPuppyV3.exe`.

## Local development
```powershell
python -m pip install -r requirements.txt
python desktop_puppy.py
```

The included character artwork is a 3x3 sprite sheet. Some playful actions use rotations, movement physics and drawn toy overlays; this is a 2D transparent desktop character with 3D-style artwork, not a real-time 3D model. Test the generated executable on Windows before relying on startup behavior.
