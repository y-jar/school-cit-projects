# shell.nix - devdesk development environment (CIT 244 wk8)
# version: 1.2
{
  pkgs ? import <nixpkgs> { },
}:
let
  # One interpreter carries every runtime and test dependency so the app and
  # pytest always import the same Tkinter and requests builds.
  pythonEnv = pkgs.python313.withPackages (pythonPackages: [
    pythonPackages.requests
    pythonPackages.pytest
    pythonPackages.tkinter
  ]);
  # Typst needs an explicit font directory and family names in this shell.
  dejavuFontPath = "${pkgs.dejavu_fonts}/share/fonts/truetype";
in
pkgs.mkShell {
  buildInputs = with pkgs; [
    # [python]
    pythonEnv

    # [document export]
    pandoc
    typst
    dejavu_fonts

    # [base]
    git
    neovim
    vim

    # [utility]
    jq
    yq-go
    htop
    btop
  ];

  shellHook = ''
    echo -e " \e[1;33mdevdesk\e[0m - CIT 244 wk8"
    echo -e "| Commands:"
    echo -e "|   'run'  -> python3 park.jones.devdesk.py"
    echo -e "|   'runtests' -> python3 -m pytest -v"
    echo -e "|   'pdf'  -> export the week 8 deliverable with pandoc + typst"
    echo -e "|"

    # Launch the dashboard.
    alias run="python3 park.jones.devdesk.py"
    # Run the full unit test suite.
    alias runtests="python3 -m pytest -v"
    # Export the markdown deliverable to PDF beside it. Images resolve from
    # the wk8 directory, so the export runs there in a subshell.
    pdf() {
        (
            cd docjar/notebin/wk8 || return 1
            pandoc park.jones.devdeskwk8.md \
                -o park.jones.devdeskwk8.pdf \
                --pdf-engine=typst \
                --pdf-engine-opt=--font-path=${dejavuFontPath} \
                -V mainfont="DejaVu Sans" \
                -V monofont="DejaVu Sans Mono"
        )
    }
  '';
}
