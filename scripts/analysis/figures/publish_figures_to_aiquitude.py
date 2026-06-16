#!/usr/bin/env python3
"""Publish generated figures to a GUI host without overwriting existing files.

This publisher is intentionally not based on rsync: rsync is excellent for
mirroring artifact trees, but here the goal is iterative visual comparison on
`aiquitude`, keeping the old figure and copying the new one as `name_(1).png`,
`name_(2).png`, etc.

Default mode is dry-run. Pass `--apply` to copy.
"""

from __future__ import annotations

import argparse
import shlex
import socket
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


SSH_BASE = ("ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10")
SCP_BASE = ("scp", "-p", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10")


@dataclass(frozen=True)
class PublishItem:
    source: Path
    remote_path: str
    collision: bool


def repo_root() -> Path:
    path = Path(__file__).resolve()
    for parent in path.parents:
        if (parent / ".git").exists():
            return parent
    return path.parents[3]


def resolve_local_path(value: str | Path, base: Path) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return base / path


def remote_run(host: str, command: str, *, check: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [*SSH_BASE, host, command],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=check,
    )


def remote_exists(host: str, remote_path: str) -> bool:
    command = "test -e " + shlex.quote(remote_path)
    return remote_run(host, command).returncode == 0


def remote_mkdir(host: str, remote_dir: str) -> None:
    command = "mkdir -p " + shlex.quote(remote_dir)
    remote_run(host, command, check=True)


def windows_collision_name(filename: str, index: int) -> str:
    path = Path(filename)
    if index == 0:
        return filename
    return f"{path.stem}_({index}){path.suffix}"


def next_remote_path(host: str, remote_dir: str, filename: str, reserved: set[str]) -> tuple[str, bool]:
    index = 0
    while True:
        candidate_name = windows_collision_name(filename, index)
        candidate_path = remote_dir.rstrip("/") + "/" + candidate_name
        if candidate_path not in reserved and not remote_exists(host, candidate_path):
            reserved.add(candidate_path)
            return candidate_path, index > 0
        index += 1


def iter_sources(source_dir: Path, formats: set[str], explicit_files: list[str] | None) -> list[Path]:
    if explicit_files:
        sources = [source_dir / name for name in explicit_files]
    else:
        sources = [p for p in sorted(source_dir.iterdir()) if p.is_file() and p.suffix.lower().lstrip(".") in formats]
    missing = [p for p in sources if not p.exists()]
    if missing:
        raise FileNotFoundError("Missing source file(s): " + ", ".join(str(p) for p in missing))
    return sources


def build_plan(source_dir: Path, host: str, remote_dir: str, formats: set[str], explicit_files: list[str] | None) -> list[PublishItem]:
    sources = iter_sources(source_dir, formats, explicit_files)
    reserved: set[str] = set()
    items: list[PublishItem] = []
    for source in sources:
        remote_path, collided = next_remote_path(host, remote_dir, source.name, reserved)
        items.append(PublishItem(source=source, remote_path=remote_path, collision=collided))
    return items


def copy_item(host: str, item: PublishItem) -> None:
    # OpenSSH scp defaults to SFTP mode on the current hosts, so parentheses in
    # the Windows-style suffix `_(1)` are valid path characters and must not be
    # shell-quoted here (quotes would become literal path characters).
    remote_spec = f"{host}:{item.remote_path}"
    subprocess.run([*SCP_BASE, str(item.source), remote_spec], check=True)


def print_plan(host: str, source_dir: Path, remote_dir: str, items: Iterable[PublishItem], *, apply: bool) -> None:
    print(f"Host origem: {socket.gethostname()}")
    print(f"Diretorio origem: {source_dir}")
    print(f"Host destino: {host}")
    print(f"Diretorio destino: {remote_dir}")
    print("Modo: " + ("APPLY" if apply else "DRY-RUN"))
    for item in items:
        marker = "collision" if item.collision else "new"
        print(f"{marker}: {item.source.name} -> {item.remote_path}")


def main() -> int:
    root = repo_root()
    parser = argparse.ArgumentParser(description="Publish figures to aiquitude with Windows-style collision suffixes.")
    parser.add_argument("--source-dir", required=True, help="Local source directory, relative to repo root or absolute.")
    parser.add_argument("--remote-host", default="aiquitude", help="SSH host alias. Default: aiquitude.")
    parser.add_argument("--remote-dir", required=True, help="Remote destination directory.")
    parser.add_argument("--formats", nargs="+", default=["png"], help="File formats to publish when --files is omitted. Default: png.")
    parser.add_argument("--files", nargs="+", help="Specific filenames inside --source-dir to publish.")
    parser.add_argument("--collision", choices=["windows"], default="windows", help="Collision policy. Currently only windows suffixes are supported.")
    parser.add_argument("--apply", action="store_true", help="Actually create remote dir and copy files. Omit for dry-run.")
    args = parser.parse_args()

    source_dir = resolve_local_path(args.source_dir, root)
    if not source_dir.is_dir():
        raise NotADirectoryError(source_dir)
    formats = {fmt.lower().lstrip(".") for fmt in args.formats}

    items = build_plan(source_dir, args.remote_host, args.remote_dir, formats, args.files)
    print_plan(args.remote_host, source_dir, args.remote_dir, items, apply=args.apply)
    if args.apply:
        remote_mkdir(args.remote_host, args.remote_dir)
        for item in items:
            copy_item(args.remote_host, item)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
