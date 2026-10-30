#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""tkinter wizard and silent entry point for the OSP installer.

The window asks for a directory and an optional PATH entry, then runs
``scripts/osp_setup.py`` in a worker thread. ``--silent`` runs the same core
without a window and prints JSON, which is what the build self-test uses.
"""

import argparse
import json
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import osp_setup  # noqa: E402
from scripts.version import VERSION  # noqa: E402


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="osp-setup", description="Install OSP for the current user."
    )
    parser.add_argument("--silent", action="store_true", help="install without a window")
    parser.add_argument("--dir", dest="directory", default=None, help="install directory")
    parser.add_argument("--payload", default=None, help="staged payload directory")
    parser.add_argument("--port", type=int, default=6677, help="server port")
    parser.add_argument("--no-path", action="store_true", help="skip the PATH edit")
    parser.add_argument("--uninstall", action="store_true", help="remove the install")
    parser.add_argument("--yes", action="store_true", help="do not ask for confirmation")
    parser.add_argument("--json", action="store_true", help="print JSON")
    parser.add_argument("--skip-venv", action="store_true", help="test only: skip uv")
    return parser.parse_args(argv)


def resolve_directory(args) -> Path:
    if args.directory:
        return Path(args.directory).expanduser()
    return osp_setup.default_install_dir()


def resolve_payload(args) -> Path:
    """The bundled payload: PyInstaller's temp dir, ``--payload``, or build/."""
    frozen = getattr(sys, "_MEIPASS", None)
    if frozen:
        return Path(frozen) / "payload"
    if args.payload:
        return Path(args.payload).expanduser()
    return ROOT / "build" / "payload"


def app_version() -> str:
    path = ROOT / "pyproject.toml"
    if path.is_file():
        try:
            import tomllib

            data = tomllib.loads(path.read_text(encoding="utf-8"))
            return str(data["project"]["version"])
        except (KeyError, OSError, ValueError):
            pass
    return VERSION


def run_silent(args) -> int:
    try:
        if args.uninstall:
            report = osp_setup.uninstall(
                resolve_directory(args),
                remove_path_entry=not args.no_path,
            )
        else:
            report = osp_setup.install(
                resolve_directory(args),
                resolve_payload(args),
                app_version(),
                port=args.port,
                add_path=not args.no_path,
                skip_venv=args.skip_venv,
            )
    except Exception as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False))
        return 1

    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


def run_gui(args) -> int:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    root = tk.Tk()
    root.title("OSP Setup")
    root.resizable(False, False)

    directory = tk.StringVar(value=str(resolve_directory(args)))
    add_path = tk.BooleanVar(value=not args.no_path)
    status_text = tk.StringVar(value="Choose a folder, then install.")

    frame = ttk.Frame(root, padding=16)
    frame.grid(sticky="nsew")

    ttk.Label(frame, text="Install directory").grid(row=0, column=0, sticky="w")
    entry = ttk.Entry(frame, textvariable=directory, width=52)
    entry.grid(row=1, column=0, columnspan=2, sticky="we", pady=(4, 8))

    def browse():
        chosen = filedialog.askdirectory(
            initialdir=directory.get(), title="Install OSP"
        )
        if chosen:
            directory.set(chosen)

    ttk.Button(frame, text="Browse", command=browse).grid(
        row=1, column=2, padx=(8, 0), pady=(4, 8)
    )
    ttk.Checkbutton(frame, text="Add to PATH", variable=add_path).grid(
        row=2, column=0, columnspan=3, sticky="w", pady=(0, 8)
    )
    ttk.Label(frame, textvariable=status_text, wraplength=420).grid(
        row=3, column=0, columnspan=3, sticky="w", pady=(0, 12)
    )

    install_button = ttk.Button(frame, text="Install")
    install_button.grid(row=4, column=0, sticky="w")
    done_button = ttk.Button(frame, text="Done", command=root.destroy, state="disabled")
    done_button.grid(row=4, column=2, sticky="e")

    def finish(report):
        install_button.configure(state="disabled")
        done_button.configure(state="normal")
        status_text.set(
            f"Installed to {report['install']} (port {report['port']})."
        )

    def fail(error):
        install_button.configure(state="normal")
        status_text.set("Install failed.")
        messagebox.showerror("OSP Setup", str(error))

    def work():
        try:
            report = osp_setup.install(
                directory.get().strip(),
                resolve_payload(args),
                app_version(),
                port=args.port,
                add_path=add_path.get(),
                skip_venv=args.skip_venv,
            )
        except Exception as error:
            root.after(0, lambda error=error: fail(error))
            return
        root.after(0, lambda report=report: finish(report))

    def start():
        install_button.configure(state="disabled")
        status_text.set("Installing...")
        threading.Thread(target=work, daemon=True).start()

    install_button.configure(command=start)
    root.mainloop()
    return 0


def main(argv=None) -> int:
    args = parse_args(argv)
    if args.silent or args.json or args.uninstall:
        return run_silent(args)
    return run_gui(args)


if __name__ == "__main__":
    sys.exit(main())
