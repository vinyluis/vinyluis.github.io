#!/usr/bin/env python3
"""PreToolUse guard that blocks destructive and bypass shell commands.

Wired against the Bash tool in ``.claude/settings.json``. Reads the tool-call payload on
stdin and exits 2 to block, which surfaces the stderr message to Claude and prevents the
command from running.

Why a hook rather than an instruction: instruction compliance is probabilistic, and these
particular failures are unrecoverable — overwritten history, a bypassed pre-commit gate,
a wiped working tree. Anything absolute and mechanically detectable belongs in a program.

Scope is deliberately narrow. A guard that fires on legitimate work gets disabled, and it
takes the real protections with it. Every rule here should have no false positives on
ordinary development; judgment calls belong in the rules files instead.
"""

from __future__ import annotations

import json
import re
import shlex
import sys

BLOCK_EXIT_CODE = 2
ALLOW_EXIT_CODE = 0

PROTECTED_BRANCHES = ("develop", "master", "main")

# Targets that make a recursive force-delete catastrophic rather than routine.
CATASTROPHIC_RM_TARGETS = frozenset({"/", "/*", "~", "~/", "$HOME", "${HOME}"})

SHELL_SEPARATORS = frozenset({"&&", "||", ";", "|", "&"})

# Simple substring/regex rules: (pattern, reason shown to the model).
PATTERN_RULES: list[tuple[re.Pattern[str], str]] = [
  (
    re.compile(r"--no-verify\b"),
    "--no-verify bypasses pre-commit hooks. If a hook fails, fix what it caught.",
  ),
  (
    re.compile(r"--no-gpg-sign\b"),
    "--no-gpg-sign bypasses commit signing.",
  ),
  (
    re.compile(r"\bgit\s+(?:-\S+\s+)*add\s+(?:-\S+\s+)*(?:-A\b|--all\b|\.(?:\s|$)|\*(?:\s|$))"),
    "Bulk staging sweeps in unrelated files, build artifacts, and worktree noise. "
    "Stage files by name.",
  ),
  (
    re.compile(r"\bgit\s+(?:-\S+\s+)*reset\s+(?:-\S+\s+)*--hard\b"),
    "git reset --hard discards uncommitted work irreversibly.",
  ),
  (
    re.compile(r"\bgit\s+(?:-\S+\s+)*clean\s+(?:-\S*[fF]\S*)"),
    "git clean -f deletes untracked files irreversibly.",
  ),
  (
    re.compile(r"\bgit\s+(?:-\S+\s+)*(?:checkout|restore)\s+\.(?:\s|$)"),
    "This discards all uncommitted changes in the working tree.",
  ),
]

FORCE_PUSH_FLAGS = re.compile(r"(?:--force(?:-with-lease)?\b|(?<![\w-])-f(?![\w-])|\s\+[\w./-]+:)")
GIT_PUSH = re.compile(r"\bgit\s+(?:-\S+\s+)*push\b")


def _is_force_push(command: str) -> bool:
  """Return True when the command is a git push carrying any force variant.

  :param command [str]: the full shell command string
  """
  if not GIT_PUSH.search(command):
    return False
  return bool(FORCE_PUSH_FLAGS.search(command))


def _names_protected_branch(command: str) -> str | None:
  """Return the protected branch named in the command, if any.

  :param command [str]: the full shell command string
  """
  for branch in PROTECTED_BRANCHES:
    if re.search(rf"(?<![\w/-]){re.escape(branch)}(?![\w-])", command):
      return branch
  if re.search(r"(?<![\w/-])release/[\w./-]+", command):
    return "a release branch"
  return None


def _has_explicit_target(command: str) -> bool:
  """Return True when the push names both a remote and a refspec.

  A force push with no explicit target resolves against the current branch, which this
  guard cannot see — so it is treated as ambiguous and blocked. Naming the branch
  explicitly is the escape hatch.

  :param command [str]: the full shell command string
  """
  match = GIT_PUSH.search(command)
  if not match:
    return False
  tail = command[match.end():]
  positional = [
    token
    for token in tail.split()
    if not token.startswith("-") and token not in SHELL_SEPARATORS
  ]
  return len(positional) >= 2


def _catastrophic_rm(command: str) -> bool:
  """Return True for a recursive force-delete aimed at root or the home directory.

  :param command [str]: the full shell command string
  """
  try:
    tokens = shlex.split(command)
  except ValueError:
    tokens = command.split()

  index = 0
  while index < len(tokens):
    if tokens[index] != "rm":
      index += 1
      continue

    flags = ""
    targets: list[str] = []
    for token in tokens[index + 1:]:
      if token in SHELL_SEPARATORS:
        break
      if token.startswith("--"):
        flags += {"--recursive": "r", "--force": "f"}.get(token, "")
        continue
      if token.startswith("-"):
        flags += token[1:]
        continue
      targets.append(token)

    recursive_and_forced = ("r" in flags.lower()) and ("f" in flags.lower())
    if recursive_and_forced and any(target in CATASTROPHIC_RM_TARGETS for target in targets):
      return True
    index += 1

  return False


def evaluate(command: str) -> str | None:
  """Return a block reason for the command, or None to allow it.

  :param command [str]: the full shell command string
  """
  for pattern, reason in PATTERN_RULES:
    if pattern.search(command):
      return reason

  if _is_force_push(command):
    branch = _names_protected_branch(command)
    if branch:
      return (
        f"Force-pushing to {branch} rewrites shared history and discards commits other "
        "clones may already have."
      )
    if not _has_explicit_target(command):
      return (
        "Force push with no explicit remote and branch. The target resolves to the "
        "current branch, which this guard cannot verify is safe. Name them explicitly "
        "(git push --force origin <branch>) if the target is a feature branch."
      )

  if _catastrophic_rm(command):
    return "Recursive force-delete targeting root or the home directory."

  return None


def main() -> int:
  """Read the tool payload from stdin and decide whether to block."""
  try:
    payload = json.load(sys.stdin)
  except (json.JSONDecodeError, ValueError):
    # Fail open on an unparseable payload. Failing closed would block every Bash call and
    # wedge the session, and a malformed payload means the harness changed — not that
    # something dangerous is being attempted.
    print("guard-bash: could not parse tool payload; allowing.", file=sys.stderr)
    return ALLOW_EXIT_CODE

  if payload.get("tool_name") != "Bash":
    return ALLOW_EXIT_CODE

  command = payload.get("tool_input", {}).get("command", "")
  if not command:
    return ALLOW_EXIT_CODE

  reason = evaluate(command)
  if reason is None:
    return ALLOW_EXIT_CODE

  print(f"Blocked by .claude/hooks/guard-bash.py: {reason}", file=sys.stderr)
  return BLOCK_EXIT_CODE


if __name__ == "__main__":
  sys.exit(main())
