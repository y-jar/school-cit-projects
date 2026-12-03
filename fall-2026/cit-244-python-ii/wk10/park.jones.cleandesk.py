"""park.jones.cleandesk.py - CleanDesk entry point.

Jar
CIT 244: Python II, week 10

What it does:
Starts the CleanDesk Tkinter application.

How to use:
    nix-shell
    python3 park.jones.cleandesk.py

BUILD ROLE:
Keep this file thin. It only starts the GUI. Put behavior in gui_app.py,
cleaning_rules.py, or record_store.py.

DELIVER ROLE:
The filename carries Jar's name, as dev-expectations.md requires. Cite this
file in the header block of the deliverable.
"""

# version: 0.1

try:
    from gui_app import main
except ModuleNotFoundError as error:
    if error.name in {"tkinter", "_tkinter"}:
        raise SystemExit(
            "Tkinter is not available in this Python. Run inside nix-shell."
        ) from error
    raise


if __name__ == "__main__":
    main()
