# Native runtime libraries for the pip-installed PySide6 in .venv, plus uv.
# Enter with: nix-shell
{ pkgs ? import <nixpkgs> { } }:

pkgs.mkShell {
  packages = with pkgs; [ uv ];

  LD_LIBRARY_PATH = pkgs.lib.makeLibraryPath (with pkgs; [
    libglvnd
    wayland
    fontconfig
    freetype
    harfbuzz
    glib
    dbus
    libxkbcommon
    libx11
    libxcb
    libxcursor
    libxrandr
    libxi
    libxrender
    xcb-util-cursor
    xcbutilimage
    xcbutilkeysyms
    xcbutilrenderutil
    xcbutilwm
  ]);
}
