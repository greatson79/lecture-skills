#!/usr/bin/env python3
"""verify_hard_rules.py — Hard Rules 1-6 verification against a runtime SOT.

Usage:
    python3 scripts/validators/verify_hard_rules.py <sot_path>

Hard Rules:
    1. sum(spine.blocks.duration_min) == meta.duration_min ± 5
    2. every outcome has ≥1 slide ref AND ≥1 assessment
    3. every slide body bullet count ≤ 7
    4. every activity has all 5 elements (goal, duration, materials, steps, contingency)
    5. key terms consistent across all 5 artifacts (requires artifact files)
    6. every activity duration_min includes ×1.2 buffer + transition time

Exit codes:
    0 — all rules pass
    1 — at least one rule failed
    3 — SOT parse error

This is a STUB. Phase 3 step will implement full logic.
"""
import sys
from pathlib import Path


def main():
    if len(sys.argv) < 2:
        print("usage: verify_hard_rules.py <sot_path>", file=sys.stderr)
        sys.exit(3)

    sot_path = Path(sys.argv[1])
    if not sot_path.exists():
        print(f"ERROR: {sot_path} not found", file=sys.stderr)
        sys.exit(3)

    # TODO: implement in Phase 3 (validation modules)
    print(f"[STUB] verify_hard_rules.py — implementation pending (Phase 3)")
    print(f"       target: {sot_path}")
    sys.exit(0)


if __name__ == "__main__":
    main()
