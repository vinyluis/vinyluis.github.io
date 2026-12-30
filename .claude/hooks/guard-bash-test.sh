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
run 'git -C /repo reset --hard' 2              # global options before the subcommand
run 'git -C /repo push --force origin main' 2
run 'git -c a.b=c add -A' 2
run 'git add ./' 2
run 'git commit -n -m x' 2
run 'git commit -anm x' 2
run 'git checkout -- .' 2
run 'git checkout HEAD -- .' 2
run 'git restore --worktree .' 2
run 'git restore --staged --worktree .' 2
run 'git clean -d -f' 2
run 'git clean -d --force' 2
run 'git push origin +main' 2
run 'git push origin +main:main' 2
run 'git push -fu origin main' 2
run 'git push --force origin refs/heads/main' 2
run 'git push --force origin HEAD:refs/heads/develop' 2
run 'git push --force origin HEAD' 2
run 'git push --force origin release/1.0' 2
run 'git push --force --all origin' 2
run 'git push --mirror origin' 2
run 'git push origin --delete develop' 2
run 'git push origin :main' 2
run 'rm -rf ~/*' 2
run 'rm -rf "$HOME"/' 2
run 'rm -rf ~; echo done' 2
run 'rm -rf /; echo done' 2
run 'echo hi && rm -r -f /*' 2
run 'bash -lc "cd x; git reset --hard"' 2
run 'x=$(git reset --hard)' 2
run 'echo "$(git reset --hard)"' 2             # substitution inside double quotes
run 'echo "`git reset --hard`"' 2
run $'git status\ngit reset --hard' 2          # newline separates commands
run $'cat <<E\ndon\'t\nE\ngit reset --hard' 2  # apostrophe in a heredoc
run $'# don\'t keep edits\ngit reset --hard\n# we\'re clean' 2  # apostrophes in comments
run $'cat <<E\ndon\'t\nE\ngit add -A\n# it\'s done' 2
run 'git push --force origin 2>&1' 2           # a redirection is not a branch
run 'git push -f origin 2>&1 | tail -5' 2
run 'git push >/dev/null --force origin main' 2
run 'git push --force origin "$BRANCH"' 2      # the target cannot be checked
run 'git push --force origin $(git branch --show-current)' 2
run 'git -C $(git rev-parse --show-toplevel) reset --hard' 2
run 'git commit -m $(date +%s) --no-verify' 2
run $'bash <<E\ngit reset --hard\nE' 2         # a heredoc that a shell runs
run $'cat <<E | bash\ngit reset --hard\nE' 2
run 'bash <<< "git reset --hard"' 2
run $'git reset \\\n  --hard' 2
run '(cd x && git reset --hard)' 2
run 'if true; then git reset --hard; fi' 2
run $'git -C /repo \\\n  reset --hard' 2     # line continuation before the subcommand
run $'git push --force \\\n  origin' 2
run $'bash -c "git reset \\\n  --hard"' 2
run $'x=$((1 << 3))\ngit reset --hard' 2       # a shift is not a heredoc
run "$(printf 'echo %s' "$(printf '$(%.0s' {1..1500})")" 2  # a failed check blocks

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
run $'npm test \\\n  -- --watch' 0
run $'git commit -m "$(cat <<\'E\'\nDon\'t run git reset --hard (ever)\nE\n)"' 0
run $'cat > notes.md <<\'E\'\ngit reset --hard\nE\necho ok' 0
run "git commit -m 'Explain \`git reset --hard\`'" 0
run 'git commit -m "Explain \`git reset --hard\`"' 0
run 'ls # never git reset --hard' 0
run 'git push --force origin feature/x 2>&1 | tail -5' 0
run 'git push -u origin "$BRANCH"' 0
run 'git log foo#bar && echo $((1 + 2))' 0
run 'git commit -m "Explain why git reset --hard is blocked"' 0
run 'git commit -m "Document --no-verify"' 0
run 'git commit -mnew' 0
run 'git push --force origin feature/x && git checkout develop' 0
run 'git push origin feature/x && gh pr create --base develop -f' 0
run 'git push origin feat && rm -f tmp.txt' 0
run 'git push -u origin feature/main-page' 0
run 'git push origin --delete feature/x' 0
run 'git restore --staged .' 0
run 'git checkout develop -- src/main.py' 0
run 'git add .gitignore .claude/lessons.md' 0
run 'git clean -nd' 0
run 'gh pr merge 1 --merge' 0
run 'rm -rf ~/tmp/build/' 0
run 'rm -rf ./dist/*' 0

printf '\n%d passed, %d failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
