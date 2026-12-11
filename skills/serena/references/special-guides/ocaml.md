# OCaml Setup Guide

Serena uses `ocaml-lsp-server` (ocamllsp) but does not download it: OCaml
tooling is compiled from source against the environment, so install it with
opam.

## Prerequisites

On `PATH`:

- **opam** (OCaml package manager).
- **OCaml compiler** via opam: below 5.1 or at least 5.1.1 — OCaml **5.1.0 is
  not supported** by ocaml-lsp-server. Recommended: 4.14.x stable, or 5.2+ for
  cross-file references.
- **ocaml-lsp-server** and **dune**, installed via opam.

```text
opam switch create serena-ocaml ocaml-base-compiler.5.2.1
eval $(opam env)
opam install ocaml-lsp-server dune
opam exec -- ocamllsp --version
```

## Cross-file references

Project-wide references require:

- OCaml ≥ 5.2,
- ocaml-lsp-server ≥ 1.23.0,
- dune ≥ 3.16.0.

When those are met, Serena builds the cross-file index during startup via
`dune build @ocaml-index`. Without them, references are limited to the current
file.

## Using Serena with OCaml

- Serena detects `.ml`, `.mli`, `.re`, and `.rei` files.
- The server runs as `opam exec -- ocamllsp`, so the opam environment must be
  configured.
- The project should build with `dune build` before Serena is used.

## Troubleshooting

| Problem | Solution |
|---|---|
| `opam not found` | Install opam and add it to `PATH` |
| `OCaml 5.1.0 is incompatible` | Create a switch with 5.2.1 (or another supported version) |
| `ocaml-lsp-server not found` | `opam install ocaml-lsp-server` |
| Cross-file refs not working | Check the three versions above, then run `dune build` |
| Stale index | Rebuild with `dune build @ocaml-index` |

## OSP use

If references look file-local, verify the versions before concluding "no
callers"; otherwise fall back to file reads + grep. Installing opam packages is
environment setup, never work-item work.

## Source

Official OCaml setup guide, consulted 2026-12-11:
<https://oraios.github.io/serena/03-special-guides/ocaml_setup_guide_for_serena.html>.
