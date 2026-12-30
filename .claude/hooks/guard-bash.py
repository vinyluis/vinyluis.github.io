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
import os
import re
import sys

BLOCK_EXIT_CODE = 2
ALLOW_EXIT_CODE = 0

PROTECTED_BRANCHES = frozenset({"develop", "master", "main"})
PROTECTED_PREFIX = "release/"
HEADS_PREFIX = "refs/heads/"

# Targets that make a recursive force-delete catastrophic rather than routine, after
# trailing slashes and globs are removed. The empty string is the filesystem root.
CATASTROPHIC_RM_TARGETS = frozenset({"", "~", "$HOME", "${HOME}", os.path.expanduser("~")})

# Pathspecs that mean "everything here".
WHOLE_TREE_PATHS = frozenset({".", "./", "*", ":/"})

SHELLS = frozenset({"bash", "sh", "zsh", "dash"})

# Longest operators first, so that "<<<" is not read as "<<" and "<".
REDIRECTION = re.compile(r"&>>?|<<<|<<-?|<>|>>|>\||[<>]&?")

# Options whose value is the next token, so it is not mistaken for a subcommand or a ref.
GIT_VALUE_OPTIONS = frozenset(
  {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env"}
)
PUSH_VALUE_OPTIONS = frozenset({"-o", "--push-option", "--repo", "--receive-pack", "--exec"})

# Short options that take a value: the rest of their cluster is that value, not flags.
COMMIT_VALUE_FLAGS = "mFCctSu"
PUSH_VALUE_FLAGS = "o"
CLEAN_VALUE_FLAGS = "e"


class _ShellReader:
  """Collect the simple commands in a shell string, including those in substitutions.

  ``shlex`` is not enough here: it knows nothing about comments, heredocs or redirections,
  so an apostrophe in a comment can hide the commands after it and ``2>&1`` looks like an
  argument. This reader covers what the guard needs and is not a full shell parser.

  Quoted text stays part of its word, so a commit message that mentions a blocked command
  is not mistaken for one. Heredoc bodies are data unless their line runs a shell. A
  substitution leaves ``$()`` in the word, marking a value the guard cannot know.
  """

  def __init__(self, text: str) -> None:
    self.text = text
    self.pos = 0
    self.commands: list[list[str]] = []
    self.heredocs: list[tuple[str, bool]] = []
    self.line_start = 0
    self._read()

  def _read(self, nested: bool = False) -> None:
    """Read commands up to the end, or up to the closing parenthesis when nested."""
    text = self.text
    tokens: list[str] = []
    self.commands.append(tokens)
    word: str | None = None
    target: str | None = None  # the redirection operator whose target comes next
    depth = 0

    def end_word() -> None:
      """Store the current word as an argument or as a redirection target."""
      nonlocal word, target
      if word is None:
        return
      if target is None:
        tokens.append(word)
      elif target in ("<<", "<<-"):
        self.heredocs.append((word, target == "<<-"))
      elif target == "<<<" and _runs_shell([tokens]):
        self.commands.extend(_ShellReader(word).commands)
      word = target = None

    while self.pos < len(text):
      char = text[self.pos]
      redirection = REDIRECTION.match(text, self.pos)
      if text.startswith("\\\n", self.pos):
        self.pos += 2  # a line continuation separates nothing and adds nothing
      elif text.startswith(("$(", "<(", ">("), self.pos):
        self.pos += 2
        self._read(nested=True)
        word = (word or "") + "$()"
      elif char in "\"'`\\":
        ansi = char == "'" and bool(word) and word.endswith("$")
        word = (word or "") + self._quoted(char, ansi)
      elif char == "#" and word is None:
        end = text.find("\n", self.pos)
        self.pos = len(text) if end < 0 else end
      elif redirection:
        if word is not None and word.isdigit():
          word = None  # a file descriptor, as in 2>&1
        end_word()
        target = redirection.group()
        self.pos = redirection.end()
      elif char in " \t\r":
        end_word()
        self.pos += 1
      elif char in "\n;&|()":
        end_word()
        self.pos += 1
        if char == ")" and nested and depth == 0:
          return
        depth += {"(": 1, ")": -1}.get(char, 0)
        if char == "\n":
          self._heredoc_bodies()
        tokens = []
        self.commands.append(tokens)
      else:
        word = (word or "") + char
        self.pos += 1
    end_word()

  def _quoted(self, quote: str, ansi: bool) -> str:
    """Consume an escape, a quoted string or a backtick substitution; return its text.

    :param quote [str]: the character at the current position
    :param ansi [bool]: whether this is a ``$'...'`` string, where backslash escapes
    """
    text = self.text
    self.pos += 1
    if quote == "\\":
      char = text[self.pos:self.pos + 1]
      self.pos += 1
      return char

    content = ""
    while self.pos < len(text) and text[self.pos] != quote:
      char = text[self.pos]
      if char == "\\" and (quote != "'" or ansi):
        escaped = text[self.pos + 1:self.pos + 2]
        content += "" if escaped == "\n" else escaped
        self.pos += 2
      elif quote == '"' and char == "`":
        content += self._quoted("`", False)
      elif quote == '"' and text.startswith("$(", self.pos):
        self.pos += 2
        self._read(nested=True)
        content += "$()"
      else:
        content += char
        self.pos += 1
    self.pos += 1
    if quote == "`":
      self.commands.extend(_ShellReader(content).commands)
      return "$()"
    return content

  def _heredoc_bodies(self) -> None:
    """Skip the heredoc bodies that start here, reading those a shell would run."""
    runs_shell = _runs_shell(self.commands[self.line_start:])
    for delimiter, strip_tabs in self.heredocs:
      body: list[str] = []
      start = self.pos
      while self.pos < len(self.text):
        line, _, _ = self.text[self.pos:].partition("\n")
        self.pos += len(line) + 1
        if (line.lstrip("\t") if strip_tabs else line) == delimiter:
          break
        body.append(line)
      else:
        # No delimiter, so this was probably not a heredoc (1 << 3): read it as commands.
        self.pos = start
        continue
      if runs_shell:
        self.commands.extend(_ShellReader("\n".join(body)).commands)
    self.heredocs = []
    self.line_start = len(self.commands)


def _runs_shell(commands: list[list[str]]) -> bool:
  """Return True when any of the commands invokes a shell.

  :param commands [list[list[str]]]: token lists of simple commands
  """
  return any(os.path.basename(token) in SHELLS for tokens in commands for token in tokens)


def _short_flags(args: list[str], value_flags: str = "") -> set[str]:
  """Return the letters of all short options, including clusters such as ``-fu``.

  :param args [list[str]]: the arguments to scan
  :param value_flags [str]: letters that take a value, which ends their cluster
  """
  flags: set[str] = set()
  for arg in args:
    if not arg.startswith("-") or arg.startswith("--"):
      continue
    for letter in arg[1:]:
      flags.add(letter)
      if letter in value_flags:
        break
  return flags


def _positionals(args: list[str], value_options: frozenset[str] = frozenset()) -> list[str]:
  """Return the arguments that are neither options nor option values.

  :param args [list[str]]: the arguments to scan
  :param value_options [frozenset[str]]: options that consume the next argument
  """
  found: list[str] = []
  skip = False
  for arg in args:
    if skip:
      skip = False
    elif arg in value_options:
      skip = True
    elif not arg.startswith("-"):
      found.append(arg)
  return found


def _is_protected(branch: str) -> bool:
  """Return True for a branch whose history is shared.

  :param branch [str]: the branch name, without ``refs/heads/``
  """
  return branch in PROTECTED_BRANCHES or branch.startswith(PROTECTED_PREFIX)


def _push_violation(args: list[str]) -> str | None:
  """Return a block reason for the arguments of a git push, if any.

  :param args [list[str]]: the arguments after ``push``
  """
  flags = _short_flags(args, PUSH_VALUE_FLAGS)
  force = "f" in flags or any(arg.startswith("--force") for arg in args)
  delete = "d" in flags or "--delete" in args
  if "--mirror" in args:
    return "git push --mirror overwrites and deletes every branch on the remote."
  if force and ("--all" in args or "--branches" in args):
    return "Force-pushing all branches rewrites the protected ones too."

  refspecs = _positionals(args, PUSH_VALUE_OPTIONS)[1:]
  if force and not refspecs:
    return (
      "Force push with no explicit remote and branch. The target resolves to the "
      "current branch, which this guard cannot verify is safe. Name them explicitly "
      "(git push --force origin <branch>) if the target is a feature branch."
    )
  for refspec in refspecs:
    forced = force or refspec.startswith("+")
    source, colon, target = refspec.lstrip("+").partition(":")
    branch = (target if colon else source).removeprefix(HEADS_PREFIX)
    if (delete or (colon and not source)) and _is_protected(branch):
      return f"Deleting {branch} on the remote removes a shared branch."
    if forced and _is_protected(branch):
      return (
        f"Force-pushing to {branch} rewrites shared history and discards commits other "
        "clones may already have."
      )
    if forced and (branch in ("", "HEAD", "@") or "$" in branch):
      return "Force push to an unnamed branch. Name the target branch explicitly."
  return None


def _git_violation(args: list[str]) -> str | None:
  """Return a block reason for a git invocation, if any.

  :param args [list[str]]: the arguments after ``git``
  """
  index = 0
  while index < len(args) and args[index].startswith("-"):
    index += 2 if args[index] in GIT_VALUE_OPTIONS else 1
  if index >= len(args):
    return None
  subcommand, rest = args[index], args[index + 1:]
  whole_tree = any(path in WHOLE_TREE_PATHS for path in _positionals(rest))

  if "--no-verify" in rest or (
    subcommand == "commit" and "n" in _short_flags(rest, COMMIT_VALUE_FLAGS)
  ):
    return "--no-verify bypasses pre-commit hooks. If a hook fails, fix what it caught."
  if "--no-gpg-sign" in rest:
    return "--no-gpg-sign bypasses commit signing."
  if subcommand == "push":
    return _push_violation(rest)
  if subcommand == "add" and (whole_tree or "--all" in rest or "A" in _short_flags(rest)):
    return (
      "Bulk staging sweeps in unrelated files, build artifacts, and worktree noise. "
      "Stage files by name."
    )
  if subcommand == "reset" and "--hard" in rest:
    return "git reset --hard discards uncommitted work irreversibly."
  if subcommand == "clean" and (
    "--force" in rest or "f" in _short_flags(rest, CLEAN_VALUE_FLAGS)
  ):
    return "git clean -f deletes untracked files irreversibly."
  if subcommand in ("checkout", "restore") and whole_tree:
    flags = _short_flags(rest)
    staged = "--staged" in rest or "S" in flags
    worktree = "--worktree" in rest or "W" in flags
    if subcommand == "checkout" or worktree or not staged:
      return "This discards all uncommitted changes in the working tree."
  return None


def _rm_violation(args: list[str]) -> str | None:
  """Return a block reason for a recursive force-delete of root or the home directory.

  :param args [list[str]]: the arguments after ``rm``
  """
  flags = _short_flags(args)
  recursive = "--recursive" in args or bool(flags & {"r", "R"})
  force = "--force" in args or "f" in flags
  if not (recursive and force):
    return None
  for target in _positionals(args):
    if target and re.sub(r"/[/*]*$", "", target) in CATASTROPHIC_RM_TARGETS:
      return "Recursive force-delete targeting root or the home directory."
  return None


def evaluate(command: str) -> str | None:
  """Return a block reason for the command, or None to allow it.

  :param command [str]: the full shell command string
  """
  for tokens in _ShellReader(command).commands:
    for index, token in enumerate(tokens):
      name, args = os.path.basename(token), tokens[index + 1:]
      nested: list[str] = []
      reason = None
      if name == "git":
        reason = _git_violation(args)
      elif name == "rm":
        reason = _rm_violation(args)
      elif name == "eval":
        nested = [" ".join(args)]
      elif name in SHELLS and "c" in _short_flags(args):
        nested = _positionals(args)
      reason = reason or next(filter(None, map(evaluate, nested)), None)
      if reason:
        return reason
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

  try:
    reason = evaluate(command)
  except Exception as error:  # noqa: BLE001 - any failure here means "not checked"
    # Unlike a malformed payload, this concerns a single command, so fail closed.
    reason = f"the command could not be checked ({type(error).__name__}). Simplify it."
  if reason is None:
    return ALLOW_EXIT_CODE

  print(f"Blocked by .claude/hooks/guard-bash.py: {reason}", file=sys.stderr)
  return BLOCK_EXIT_CODE


if __name__ == "__main__":
  sys.exit(main())
