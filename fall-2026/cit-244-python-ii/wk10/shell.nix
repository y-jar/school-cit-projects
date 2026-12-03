# shell.nix - CleanDesk (CIT 244 wk10)
# version: 1.0
#
# BUILD ROLE: provide Python with tkinter and pytest. The host Python on
# this machine has no _tkinter module, so a plain venv cannot run the GUI.
# DELIVER ROLE: reproduction environment for the app and test suite.
#
# Use:
#   nix-shell
#   python3 park.jones.cleandesk.py
#   python3 -m pytest -v
{ pkgs ? import <nixpkgs> { } }:

pkgs.mkShell {
  packages = [
    (pkgs.python3.withPackages (pythonPackages: [
      pythonPackages.tkinter
      pythonPackages.pytest
    ]))
  ];
}
