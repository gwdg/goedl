{
  description = "GOEDL data catalog";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  outputs = {
    self,
    nixpkgs,
  }: let
    systems = [
      "x86_64-linux"
      "aarch64-linux"
      "x86_64-darwin"
      "aarch64-darwin"
    ];
    forAll = f:
      nixpkgs.lib.genAttrs systems (
        system: f nixpkgs.legacyPackages.${system}
      );
  in {
    packages = forAll (pkgs: {
      default = pkgs.python312Packages.buildPythonApplication {
        pname = "goedl";
        version = "0.1.0";
        src = ./.;
        pyproject = true;
        build-system = [
          pkgs.python312Packages.setuptools
        ];
      };
    });
    devShells = forAll (pkgs: {
      default = pkgs.mkShell {
        packages = [
          pkgs.uv
          pkgs.python312
          pkgs.ruff
        ];
        UV_PYTHON = "${pkgs.python312}/bin/python3.12";
        UV_PYTHON_DOWNLOADS = "never";
      };
    });
  };
}
