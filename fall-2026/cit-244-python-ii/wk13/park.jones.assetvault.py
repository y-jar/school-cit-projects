# park.jones.assetvault.py - AssetVault (CIT 244 wk13)
# version: 0.5

"""Thin entry point for the AssetVault inventory management GUI.

Author: Jones Park.

This module starts the Tkinter GUI. If Tkinter is not available, it prints
the ``nix-shell`` instruction instead of crashing.

Usage:
    python3 park.jones.assetvault.py
"""

import sys

# BUILD ROLE: the entry point is deliberately thin. The real view and
# controller live in gui_app.py.
# DELIVER ROLE: the submitted app with the student's name in the filename.


def main() -> int:
    try:
        import tkinter  # noqa: F401
    except ImportError:
        print("Tkinter is not available. Run the app inside nix-shell:")
        print("  nix-shell")
        print("  python3 park.jones.assetvault.py")
        return 1

    from gui_app import main as run_gui

    run_gui()
    return 0


if __name__ == "__main__":
    sys.exit(main())
