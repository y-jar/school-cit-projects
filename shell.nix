# shell.nix - AssetVault (CIT 244 wk13)
# version: 0.1
#
# BUILD ROLE: provide Python with tkinter, pytest, and matplotlib. The host
# Python has tkinter but no pytest, so the test suite runs inside nix-shell.
# DELIVER ROLE: reproduction environment for the apps, tests, and charts.
#
# Use:
#   nix-shell
#   python3 park.jones.assetvault.py
#   python3 convert_app.py provided.info/inventory.provided/*.csv --out data/inventory.json
#   python3 benchmark_app.py data/inventory.json
#   python3 -m pytest -v
{ pkgs ? import <nixpkgs> { } }:

pkgs.mkShell {
  packages = [
    (pkgs.python3.withPackages (pythonPackages: [
      pythonPackages.tkinter
      pythonPackages.pytest
      pythonPackages.matplotlib
    ]))
  ];
}
