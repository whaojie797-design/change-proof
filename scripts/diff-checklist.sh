#!/usr/bin/env bash
# change-proof — diff checklist generator (pure shell version).
#
# Scans `git diff` and prints an INITIAL verification checklist.
# This script does NOT run tests and does NOT replace human review or tests.
#
# Usage:
#   bash scripts/diff-checklist.sh             # vs HEAD (staged + unstaged)
#   bash scripts/diff-checklist.sh main        # diff against a branch/commit
#   bash scripts/diff-checklist.sh --cached    # staged only

set -u

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "[change-proof] not a git repository or git not found." >&2
  exit 1
fi

REF="${1:-}"
if [ "$REF" = "--cached" ]; then
  DIFF_OUT="$(git diff --no-color --name-status --cached -- .)"
else
  if [ -n "$REF" ]; then
    DIFF_OUT="$(git diff --no-color --name-status "$REF" -- .)"
  else
    DIFF_OUT="$(git diff --no-color --name-status HEAD -- .)"
  fi
fi

if [ -z "$DIFF_OUT" ]; then
  echo "[change-proof] no diff detected — nothing to scan."
  echo "Reminder: this script only seeds a checklist; it does NOT replace review/tests."
  exit 0
fi

printf '%.0s=' {1..72}; echo
echo " change-proof — initial verification checklist (DRAFT, not a conclusion)"
printf '%.0s=' {1..72}; echo
echo
echo "NOTE: This checklist is generated from git diff facts only."
echo "      It does NOT run tests and does NOT replace human review."
echo "      Fill in real status (通过/失败/未执行) when writing CHANGE_PROOF.md."
echo

echo "## 1. 变更范围 / Scope"
echo "$DIFF_OUT" | awk -F'\t' '{
  st=$1; path=$NF;
  if (st ~ /^A/) a=a"    + "path"\n";
  else if (st ~ /^M/) m=m"    M "path"\n";
  else if (st ~ /^D/) d=d"    - "path"\n";
  else if (st ~ /^R/) r=r"    R "path"\n";
}
END {
  if (a) print "- added:"; printf "%s", a;
  if (m) print "- modified:"; printf "%s", m;
  if (d) print "- deleted:"; printf "%s", d;
  if (r) print "- renamed:"; printf "%s", r;
}'
echo

echo "## 2. 风险提示 / Risk hints (keyword-based, NOT a verdict)"
HIT=0
for kw in auth password token secret permission jwt cors rbac; do
  if echo "$DIFF_OUT" | grep -iq "$kw"; then
    echo "- [auth/permission] keyword '$kw' matched in diff paths"
    HIT=1
  fi
done
for kw in migration "alter table" "create table" "drop table" prisma knex alembic; do
  if echo "$DIFF_OUT" | grep -iq "$kw"; then
    echo "- [sql/db] keyword '$kw' matched in diff paths"
    HIT=1
  fi
done
for kw in eval "new Function" child_process subprocess; do
  if echo "$DIFF_OUT" | grep -iq "$kw"; then
    echo "- [eval/exec] keyword '$kw' matched in diff paths"
    HIT=1
  fi
done
[ "$HIT" = "0" ] && echo "- no high-risk keyword matched (still review manually)."
echo

echo "## 3. 验证计划 / Verification plan (to be filled)"
echo "- [ ] typecheck: __ 未执行"
echo "- [ ] lint: __ 未执行"
echo "- [ ] tests: __ 未执行"
echo "- [ ] build: __ 未执行"
echo "- [ ] manual steps: __ 待补充"
echo

echo "## 4. 待人工复核 / Human review checklist"
echo "- [ ] 接口契约是否向后兼容？"
echo "- [ ] 鉴权/越权是否覆盖？"
echo "- [ ] 数据迁移是否可逆？"
echo "- [ ] 回滚命令是否可执行？"
echo "- [ ] 是否有未覆盖路径需要补测试？"
echo

echo "## 5. 下一步 / Next steps"
echo "- load references/default-rules.md + matching stack rules"
echo "- run the 5 phases and write CHANGE_PROOF.md"
echo "- every test NOT actually run must be marked 未执行 (NEVER forge 通过)"
echo
