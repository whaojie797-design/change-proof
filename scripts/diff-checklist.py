#!/usr/bin/env python3
"""change-proof — diff checklist generator.

Scans `git diff` and prints an INITIAL verification checklist.
This script does NOT run tests and does NOT replace human review or tests.
It only gathers facts (files, extensions, keywords) to seed CHANGE_PROOF.md.

Usage:
    python3 scripts/diff-checklist.py            # staged + unstaged vs HEAD
    python3 scripts/diff-checklist.py main       # diff against a branch/commit
    python3 scripts/diff-checklist.py --cached   # staged only

Exit code 0 on success, non-zero if git is missing or not a repo.
"""
from __future__ import annotations

import os
import subprocess
import sys

# Keywords that hint at higher-risk changes -> surface in risk section.
RISK_KEYWORDS = {
    "security": ["auth", "password", "token", "secret", "permission", "rbac", "jwt", "cors"],
    "migration": ["migration", "migrate", "alter table", "create table", "drop", "rename"],
    "perf": ["for ", "while ", "select ", "query", "index", "cache", "await "],
    "config": ["env", "config", "default", ".env", "settings"],
}

RISK_HINTS = {
    "auth/permission": ["auth", "permission", "rbac", "jwt", "token", "password", "secret", "login", "session"],
    "sql/db": ["migration", "alter table", "create table", "drop table", "rename", "prisma", "knex", "alembic", "orm"],
    "eval/exec": ["eval(", "exec(", "new Function", "child_process", "subprocess", "os.system"],
    "dangerous-render": ["dangerouslySetInnerHTML", "innerHTML"],
    "config/env": [".env", "process.env", "os.environ", "settings"],
}


def run(cmd: list[str]) -> str:
    try:
        out = subprocess.run(
            cmd, capture_output=True, text=True, errors="replace", check=False
        )
        return out.stdout
    except FileNotFoundError:
        return ""


def git_available() -> bool:
    return bool(run(["git", "rev-parse", "--is-inside-work-tree"]).strip())


def collect_diff(args: list[str]) -> str:
    # name-status: A/M/D + path, one per line
    base = ["git", "diff", "--no-color", "--name-status"]
    if args and args[0] == "--cached":
        base.append("--cached")
        ref = []
    elif args and not args[0].startswith("-"):
        ref = [args[0]]
    else:
        ref = []
    return run(base + ref + ["--", "."]) + run(["git", "diff", "--no-color", "--name-status", "--diff-filter=A", "HEAD"] if not ref else [])


def parse_files(diff_out: str) -> list[tuple[str, str]]:
    files = []
    for line in diff_out.splitlines():
        line = line.strip()
        if not line:
            continue
        # format: STATUS\tPATH  or STATUS\tOLD\tNEW (renames)
        parts = line.split("\t")
        if len(parts) >= 2:
            status = parts[0][:1].upper()
            path = parts[-1]
            files.append((status, path))
    # dedupe keeping order
    seen = set()
    uniq = []
    for s, p in files:
        if p not in seen:
            seen.add(p)
            uniq.append((s, p))
    return uniq


def ext_of(path: str) -> str:
    _, e = os.path.splitext(path)
    return e.lower().lstrip(".") or "(no ext)"


def grep_diff_for_hints(paths: list[str]) -> dict[str, list[str]]:
    """Return map: hint-category -> list of file paths that matched."""
    hits: dict[str, list[str]] = {k: [] for k in RISK_HINTS}
    if not paths:
        return hits
    # Get the actual diff text (limited) to scan for keywords.
    diff_text = run(["git", "diff", "--no-color", "-U0", "--"] + paths)
    blob = diff_text.lower()
    # Also match by path name.
    paths_blob = "\n".join(p.lower() for p in paths)
    for cat, kws in RISK_HINTS.items():
        for kw in kws:
            if kw in blob or kw in paths_blob:
                # find which files contain the kw in their diff hunks
                for p in paths:
                    seg = run(["git", "diff", "--no-color", "-U0", "--", p]).lower()
                    if kw in seg or kw in p.lower():
                        if p not in hits[cat]:
                            hits[cat].append(p)
    return hits


def main() -> int:
    args = [a for a in sys.argv[1:] if a not in ("-h", "--help")]
    if "-h" in sys.argv or "--help" in sys.argv:
        print(__doc__)
        return 0

    if not git_available():
        print("[change-proof] not a git repository or git not found.", file=sys.stderr)
        return 1

    diff_out = collect_diff(args)
    files = parse_files(diff_out)

    if not files:
        print("[change-proof] no diff detected — nothing to scan.")
        print("Reminder: this script only seeds a checklist; it does NOT replace review/tests.")
        return 0

    added = [p for s, p in files if s == "A"]
    modified = [p for s, p in files if s == "M"]
    deleted = [p for s, p in files if s == "D"]
    renamed = [p for s, p in files if s.startswith("R")]

    ext_counts: dict[str, int] = {}
    for _, p in files:
        e = ext_of(p)
        ext_counts[e] = ext_counts.get(e, 0) + 1

    hints = grep_diff_for_hints([p for _, p in files])

    print("=" * 72)
    print(" change-proof — initial verification checklist (DRAFT, not a conclusion)")
    print("=" * 72)
    print()
    print("NOTE: This checklist is generated from `git diff` facts only.")
    print("      It does NOT run tests and does NOT replace human review.")
    print("      Fill in real status (通过/失败/未执行) when writing CHANGE_PROOF.md.")
    print()

    print("## 1. 变更范围 / Scope")
    print(f"- files changed: {len(files)} (added {len(added)}, modified {len(modified)}, deleted {len(deleted)}, renamed {len(renamed)})")
    print("- by extension:", ", ".join(f".{e}×{c}" for e, c in sorted(ext_counts.items(), key=lambda x: -x[1])))
    if added:
        print("- added:")
        for p in added:
            print(f"    + {p}")
    if modified:
        print("- modified:")
        for p in modified:
            print(f"    M {p}")
    if deleted:
        print("- deleted:")
        for p in deleted:
            print(f"    - {p}")
    print()

    print("## 2. 风险提示 / Risk hints (keyword-based, NOT a verdict)")
    any_hit = False
    for cat, paths in hints.items():
        if paths:
            any_hit = True
            print(f"- [{cat}] possibly touches: {', '.join(paths)}")
    if not any_hit:
        print("- no high-risk keyword matched (still review manually).")
    print()

    print("## 3. 验证计划 / Verification plan (to be filled)")
    print("- [ ] typecheck: __ 未执行")
    print("- [ ] lint: __ 未执行")
    print("- [ ] tests: __ 未执行")
    print("- [ ] build: __ 未执行")
    print("- [ ] manual steps: __ 待补充")
    print()

    print("## 4. 待人工复核 / Human review checklist")
    print("- [ ] 接口契约是否向后兼容？")
    print("- [ ] 鉴权/越权是否覆盖？")
    print("- [ ] 数据迁移是否可逆？")
    print("- [ ] 回滚命令是否可执行？")
    print("- [ ] 是否有未覆盖路径需要补测试？")
    print()

    print("## 5. 下一步 / Next steps")
    print("- load references/default-rules.md + matching stack rules")
    print("- run the 5 phases and write CHANGE_PROOF.md")
    print("- every test NOT actually run must be marked 未执行 (NEVER forge 通过)")
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
