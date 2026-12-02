"""Check the repository's tracked paths against the round directory convention."""

import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys


ROUND = re.compile(r"round[1-9][0-9]*")
CATEGORIES = {"netlists", "schematics", "tb", "results", "figures", "design", "reports"}
SHARED = {"REF", "model", "sim", "audit"}
ROOT_FILES = {".gitattributes", ".gitignore", "AGENTS.md", "README.md"}


def is_rnl_source(path):
    name = path.name.lower()
    if name.endswith((".rnl", ".rnl.sp")):
        return True
    if path.suffix.lower() not in {".sp", ".spi", ".spice", ".cir", ".scs"}:
        return False
    with path.open("rb") as stream:
        return any(re.match(rb"^\s*\*\s*@rnl\b", line, re.I) for line in stream)


def layout_error(path):
    parts = PurePosixPath(path).parts
    top = parts[0]
    if ROUND.fullmatch(top):
        if parts[1:] == ("README.md",):
            return None
        if len(parts) >= 3 and parts[1] in CATEGORIES:
            if parts[1] != "schematics" and is_rnl_source(Path(path)):
                return f"可编辑的 RNL 原理图源文件应放在 {top}/schematics/。"
            return None
        return f"请按用途放入 {top}/ 下的分类目录，可选 {', '.join(sorted(CATEGORIES))}。"
    if (len(parts) == 1 and top in ROOT_FILES) or (top == ".github" and len(parts) > 1):
        return None
    if top in SHARED and len(parts) > 1:
        if any(ROUND.fullmatch(part.lower()) for part in parts[1:-1]):
            return "轮次专用目录应放在仓库根目录对应的 roundN/ 下。"
        return None
    return "当轮材料应放在 roundN/ 对应分类下。全项目资料请使用 README 中的共用目录。"


def main():
    tracked = subprocess.check_output(["git", "ls-files", "-z"])
    failed = False
    for raw_path in tracked.split(b"\0"):
        if raw_path:
            path = os.fsdecode(raw_path)
            message = layout_error(path)
            if message:
                print(f"{path!r} — {message}", file=sys.stderr)
                failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
