#!/usr/bin/env bash
# Tests for guard-bash.py. Run from the repo root: bash .claude/hooks/guard-bash-test.sh
#
# Exit 2 means the command is blocked; exit 0 means allowed. Add a case here whenever you
# add a rule to the guard — a guard with false positives gets disabled, and a guard with
# false negatives is decoration, so both directions need cases.

set -uo pipefail

pass=0
fail=0

run() {
  local command="$1" want="$2" code
  printf '{"tool_name":"Bash","tool_input":{"command":%s}}' \
    "$(python3 -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$command")" \
    | python3 .claude/hooks/guard-bash.py >/dev/null 2>&1
  code=$?
  if [ "$code" -eq "$want" ]; then
    pass=$((pass + 1))
  else
    fail=$((fail + 1))
    printf 'FAIL  exit=%s want=%s  %s\n' "$code" "$want" "$command"
  fi
}

# --- must block ---
run 'git push --force origin develop' 2
run 'git push -f origin main' 2
run 'git push --force-with-lease origin master' 2
run 'git push --force' 2                       # ambiguous target
run 'bash -c "git push --force origin main"' 2 # wrapper form
run 'git commit --no-verify -m "x"' 2
run 'git add -A' 2
run 'git add .' 2
run 'git add --all' 2
run 'git reset --hard HEAD~1' 2
run 'git clean -fd' 2
run 'git checkout .' 2
run 'git restore .' 2
run 'rm -rf /' 2
run 'rm -rf ~' 2

# --- must allow ---
run 'git push --force origin feature/my-thing' 0
run 'git push origin develop' 0
run 'git add src/main.py' 0
run 'git reset HEAD~1' 0
run 'git checkout -b feature/x' 0
run 'rm -rf /tmp/build' 0
run 'rm -rf node_modules' 0
run 'echo main && git status' 0
run 'git log --oneline develop..HEAD' 0
run 'npm test' 0

printf '\n%d passed, %d failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
