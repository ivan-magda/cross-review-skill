#!/usr/bin/env python3
"""Copy the public Markdown instructions into the script-free Claude bundle."""
from argparse import ArgumentParser
from pathlib import Path

root = Path(__file__).resolve().parents[1]
parser = ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true")
args = parser.parse_args()

source = root / "skills"
target = root / "plugin" / "skills"
expected = {}
for name in ("cross-review", "cross-check"):
    for path in ("SKILL.md", "references/cli.md", "references/reviewer-prompt.md"):
        file = Path(name, path)
        expected[file] = (source / file).read_bytes()

for file, data in expected.items():
    dest = target / file
    if not args.check:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    if not dest.is_file() or dest.read_bytes() != data:
        raise SystemExit(f"Run python3 scripts/sync-plugin.py to refresh {file}")

extra = {p.relative_to(target) for p in target.rglob("*") if p.is_file()} - expected.keys()
if extra:
    raise SystemExit(f"Unexpected files in plugin/skills: {sorted(extra)}")
