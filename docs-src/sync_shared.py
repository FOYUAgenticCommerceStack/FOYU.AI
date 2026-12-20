"""Copy the shared docs theme and helpers (docs-src/shared) into a product repository's docs-site/shared, or check
that a copy is identical.

    python docs-src/sync_shared.py                                       # copy into ../foyu-{magister,pay,bridge,trust}
    python docs-src/sync_shared.py ../foyu-pay ../foyu-magister          # copy
    python docs-src/sync_shared.py --check ../foyu-pay ../foyu-magister  # exit 1 if a copy differs
"""

from __future__ import annotations

import filecmp
import shutil
import sys
from pathlib import Path

SHARED = Path(__file__).resolve().parent / "shared"


def files(root: Path) -> set[str]:
    return {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts}


def main(argv: list[str]) -> int:
    check = "--check" in argv
    repos = [Path(a) for a in argv if a != "--check"]
    if not repos:  # default: the product repositories checked out next to this one
        repos = [p for p in (SHARED.parents[2] / f"foyu-{n}" for n in ("magister", "pay", "bridge", "trust")) if p.exists()]
    bad = 0
    for repo in repos:
        dest = repo / "docs-site" / "shared"
        if check:
            have, want = (files(dest) if dest.exists() else set()), files(SHARED)
            diff = sorted((have ^ want) | {f for f in have & want if not filecmp.cmp(dest / f, SHARED / f, shallow=False)})
            if diff:
                bad += 1
                print(f"{repo}: docs-site/shared differs from docs-src/shared: {', '.join(diff)}")
            continue
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(SHARED, dest, ignore=shutil.ignore_patterns("__pycache__"))
        print(f"{repo}: docs-site/shared updated")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
