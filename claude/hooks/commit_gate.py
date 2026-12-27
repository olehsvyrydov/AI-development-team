#!/usr/bin/env python3
"""PreToolUse hook: block `git commit`, `git push` and `gh pr create` while the
active ticket has an unmet hard, pre-implementation gate.

The active ticket is named in <repo>/.aidevteam/state/active-ticket.json and its
required gates are recorded in <repo>/.workflow-state.json. <repo> is the git top
level of the session's working directory. Anything that is not a guarded command
passes untouched, and a hook that cannot run (missing python3, crash, timeout)
lets the command through.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from collections import deque
from pathlib import Path
from typing import Iterator, NamedTuple

LEDGER_FILE = ".workflow-state.json"
ACTIVE_TICKET_FILE = Path(".aidevteam") / "state" / "active-ticket.json"
MAX_FILE_BYTES = 1024 * 1024
MAX_TOKENISED_COMMAND_CHARACTERS = 64 * 1024
MAX_ENV_STRINGS = 10
MAX_REASON_CHARACTERS = 2000
MAX_PATH_CHARACTERS = 200
PATH_ELLIPSIS = "..."
OMITTED_GATES_RESERVE = 40

PRE_IMPLEMENTATION = "pre_implementation"
REFUSALS = ("hard", "soft")
PHASES = (PRE_IMPLEMENTATION, "pre_done")
INVALID = "<invalid>"

TICKET_ID = re.compile(r"[A-Za-z0-9._-]{1,64}")
GATE_NAME = re.compile(r"[A-Z][A-Z0-9_]{0,63}")
OWNER = re.compile(r"/[a-z0-9-]{1,32}")

USER_DECISION = (
    "Clearing the active ticket or marking a gate passed is the user's decision "
    "— ask before editing the ledger."
)

PUNCTUATION = "();<>|&\n"
COMMENT_MAY_FOLLOW = frozenset(" \t;&|()")
COMMAND_MAY_FOLLOW = re.compile(r"[;&|(`]")
HEREDOC_START = re.compile(
    r"""(?<!<)<<(-?)(?!<)[ \t]*((?:'[^']*'|"[^"]*"|\\.|[^\s;&|()<>'"\\])+)"""
)
HEREDOC_END_QUOTING = re.compile(r"""['"\\]""")
QUOTING_STATES = frozenset({"'", '"', "\\"})
SEPARATOR_OPERATORS = frozenset({";;", "&&", "||", "|&", ";", "&", "|", "(", ")", "\n"})
REDIRECTION_OPERATORS = frozenset(
    {"<<<", "<<", ">>", "<&", ">&", "<>", ">|", "&>>", "&>", "<", ">"}
)
SHELL_OPERATORS = tuple(
    sorted(SEPARATOR_OPERATORS | REDIRECTION_OPERATORS, key=len, reverse=True)
)
SEGMENT_START_WORDS = frozenset(
    {"{", "!", "then", "do", "else", "elif", "if", "while", "until"}
)
ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")

ENV_SPLIT_STRING_OPTION = "--split-string"

WRAPPER_OPTIONS_WITH_VALUE = {
    "time": frozenset({"-f", "--format", "-o", "--output"}),
    "command": frozenset(),
    "builtin": frozenset(),
    "nice": frozenset({"-n", "--adjustment"}),
    "nohup": frozenset(),
    "stdbuf": frozenset({"-i", "-o", "-e", "--input", "--output", "--error"}),
    "timeout": frozenset({"-s", "--signal", "-k", "--kill-after"}),
    "env": frozenset({"-u", "--unset", "-C", "--chdir", ENV_SPLIT_STRING_OPTION}),
    "sudo": frozenset(
        {"-u", "--user", "-g", "--group", "-h", "--host", "-p", "--prompt",
         "-C", "--close-from", "-D", "--chdir", "-R", "--chroot",
         "-T", "--command-timeout", "-r", "--role", "-t", "--type",
         "-U", "--other-user"}
    ),
    "xargs": frozenset(
        {"-a", "--arg-file", "-d", "--delimiter", "-E", "-I", "-L",
         "-n", "--max-args", "-P", "--max-procs", "-s", "--max-chars",
         "--process-slot-var"}
    ),
    "exec": frozenset({"-a"}),
    "doas": frozenset({"-a", "-u", "-C"}),
    "ionice": frozenset({"-c", "--class", "-n", "--classdata"}),
    "chronic": frozenset(),
}
PROCESS_SELECTING_OPTIONS = {
    "ionice": frozenset({"-p", "--pid", "-P", "--pgid", "-u", "--uid"}),
}
WRAPPER_FLAG_LONG_OPTIONS = {
    "env": (
        "--ignore-environment", "--null", "--block-signal", "--default-signal",
        "--ignore-signal", "--list-signal-handling", "--debug", "--help", "--version",
    ),
    "sudo": (
        "--askpass", "--background", "--bell", "--edit", "--help", "--list", "--login",
        "--non-interactive", "--preserve-env", "--preserve-groups",
        "--remove-timestamp", "--reset-timestamp", "--set-home", "--shell", "--stdin",
        "--validate", "--version",
    ),
    "timeout": ("--foreground", "--help", "--preserve-status", "--verbose", "--version"),
    "nice": ("--help", "--version"),
    "stdbuf": ("--help", "--version"),
    "time": (
        "--append", "--help", "--portability", "--quiet", "--verbose", "--version",
    ),
    "xargs": (
        "--eof", "--exit", "--help", "--interactive", "--max-lines",
        "--no-run-if-empty", "--null", "--open-tty", "--replace", "--show-limits", "--verbose", "--version",
    ),
    "ionice": ("--help", "--ignore", "--version"),
}
WRAPPER_LONG_OPTIONS = {
    wrapper: tuple(flags) + tuple(sorted(
        option
        for option in WRAPPER_OPTIONS_WITH_VALUE[wrapper]
        | PROCESS_SELECTING_OPTIONS.get(wrapper, frozenset())
        if option.startswith("--")
    ))
    for wrapper, flags in WRAPPER_FLAG_LONG_OPTIONS.items()
}
GIT_INFORMATION_OPTIONS = frozenset({"--help", "-h", "--version"})
WRAPPER_POSITIONALS = {"timeout": 1}

GIT_OPTIONS_WITH_VALUE = frozenset(
    {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env",
     "--super-prefix", "--attr-source"}
)
GUARDED_GIT_SUBCOMMANDS = frozenset({"commit", "push"})
GH_OPTIONS_WITH_VALUE = frozenset({"-R", "--repo"})
GH_HELP_OPTIONS = frozenset({"--help", "-h"})
GUARDED_GH_COMMANDS = (("pr", "create"), ("pr", "new"))

GIT_OR_GH_WORD = re.compile(r"(?<![A-Za-z0-9_-])(?:git|gh)(?![A-Za-z0-9_-])")
GUARDED_TEXT_SEQUENCES = (
    (re.compile(r"(?<![A-Za-z0-9_-])git(?![A-Za-z0-9_-])"),
     re.compile(r"(?<![A-Za-z0-9_-])(?:commit|push)(?![A-Za-z0-9_-])")),
    (re.compile(r"(?<![A-Za-z0-9_-])gh(?![A-Za-z0-9_-])"),
     re.compile(r"(?<![A-Za-z0-9_-])pr(?![A-Za-z0-9_-])"),
     re.compile(r"(?<![A-Za-z0-9_-])(?:create|new)(?![A-Za-z0-9_-])")),
)


class Blocked(Exception):
    pass


class UnusablePayload(Exception):
    pass


def join_continuations(command: str) -> str:
    return command.replace("\\\n", "")


def without_comments(command: str) -> str:
    return "\n".join(line_without_comment(line) for line in command.split("\n"))


def names_a_command(text: str) -> bool:
    separator = COMMAND_MAY_FOLLOW.search(text)
    return bool(separator and GIT_OR_GH_WORD.search(text, separator.end()))


def line_without_comment(line: str) -> str:
    if "#" not in line:
        return line
    length = scan_line(line).length_before_comment
    return line if names_a_command(line[length:]) else line[:length]


class Heredoc(NamedTuple):
    end: str
    tabs_may_precede_end: bool

    def ends_at(self, line: str) -> bool:
        return (line.lstrip("\t") if self.tabs_may_precede_end else line) == self.end


class LineScan(NamedTuple):
    length_before_comment: int
    open_quote: str
    heredocs: list[Heredoc]


def scan_line(line: str, quote: str = "") -> LineScan:
    heredocs: list[Heredoc] = []
    at_word_start = True
    characters = iter(enumerate(line))
    for position, character in characters:
        if character == "<" and quote != "'":
            start = HEREDOC_START.match(line, position)
            if start:
                end = HEREDOC_END_QUOTING.sub("", start.group(2))
                heredocs.append(Heredoc(end, bool(start.group(1))))
        if quote:
            if character == quote:
                quote = ""
            elif character == "\\" and quote == '"':
                next(characters, None)
        elif character == "#" and at_word_start:
            return LineScan(position, quote, heredocs)
        elif character == "\\":
            next(characters, None)
        elif character in "'\"":
            quote = character
        at_word_start = not quote and character in COMMENT_MAY_FOLLOW
    return LineScan(len(line), quote, heredocs)


def as_the_shell_reads(command: str) -> str:
    if "#" not in command and "<<" not in command:
        return command
    lines = command.split("\n")
    possible_ends = {line.lstrip("\t") for line in lines}
    kept: list[str] = []
    quote = ""
    open_heredocs: deque[Heredoc] = deque()
    for line in lines:
        if open_heredocs:
            if open_heredocs[0].ends_at(line):
                open_heredocs.popleft()
            continue
        length, quote, heredocs = scan_line(line, quote)
        kept.append(line[:length])
        open_heredocs.extend(heredoc for heredoc in heredocs if heredoc.end in possible_ends)
    return "\n".join(kept)


def command_segments(command: str) -> list[list[str]]:
    return joined_command_segments(join_continuations(command))


class Token(NamedTuple):
    word: str
    quoted: bool
    glued_to_next: bool


class RecordingLexer(shlex.shlex):
    def __init__(self, command: str) -> None:
        self.saw_quoting = False
        super().__init__(command, posix=True, punctuation_chars=PUNCTUATION)
        self.whitespace_split = True
        self.whitespace = " \t\r"
        self.commenters = ""

    @property
    def state(self):
        return self._state

    @state.setter
    def state(self, value):
        if value in QUOTING_STATES:
            self.saw_quoting = True
        self._state = value

    def tokens(self) -> Iterator[Token]:
        while True:
            self.saw_quoting = False
            word = self.read_token()
            if word is None:
                return
            if not self.saw_quoting and all(character in PUNCTUATION for character in word):
                for operator in split_operators(word):
                    yield Token(operator, False, False)
            else:
                yield Token(word, self.saw_quoting, bool(self._pushback_chars))


def split_operators(run: str) -> list[str]:
    operators: list[str] = []
    position = 0
    while position < len(run):
        operator = next(
            candidate for candidate in SHELL_OPERATORS if run.startswith(candidate, position)
        )
        operators.append(operator)
        position += len(operator)
    return operators


def joined_command_segments(command: str) -> list[list[str]]:
    segments: list[list[Token]] = [[]]
    for token in RecordingLexer(command).tokens():
        if is_separator(token):
            segments.append([])
            continue
        if token.word.startswith("`") and segments[-1]:
            segments.append([])
        word = token.word.strip("`")
        if word or token.quoted:
            segments[-1].append(token._replace(word=word))
        if token.word.endswith("`"):
            segments.append([])
    return [without_redirections(segment) for segment in segments]


def is_separator(token: Token) -> bool:
    return not token.quoted and token.word in SEPARATOR_OPERATORS


def is_redirection_operator(token: Token) -> bool:
    return not token.quoted and token.word in REDIRECTION_OPERATORS


def redirection_length(tokens: list[Token], index: int) -> int:
    token = tokens[index]
    if is_redirection_operator(token):
        return 2
    is_descriptor = token.word.isdigit() and not token.quoted and token.glued_to_next
    if is_descriptor and index + 1 < len(tokens) and is_redirection_operator(tokens[index + 1]):
        return 3
    return 0


def without_redirections(tokens: list[Token]) -> list[str]:
    kept: list[str] = []
    index = 0
    while index < len(tokens):
        length = redirection_length(tokens, index)
        if length:
            index += length
        else:
            kept.append(tokens[index].word)
            index += 1
    return kept


def canonical_long_option(wrapper: str, option: str) -> str:
    if not option.startswith("--"):
        return option
    known = WRAPPER_LONG_OPTIONS.get(wrapper, ())
    name, equals, value = option.partition("=")
    matches = [candidate for candidate in known if candidate.startswith(name)]
    if name in known or len(matches) != 1:
        return option
    return matches[0] + equals + value


def classify_option(
    option: str, options_with_value: frozenset, process_selecting: frozenset
) -> str:
    name = option.split("=", 1)[0]
    if name.startswith("--"):
        if name in process_selecting:
            return "process-selecting"
        return "value" if option in options_with_value else "flag"
    for position, letter in enumerate(option[1:], 1):
        flag = "-" + letter
        if flag in process_selecting:
            return "process-selecting"
        if flag in options_with_value:
            return "value" if position == len(option) - 1 else "flag"
    return "flag"


def take_word(pending: deque) -> str:
    return pending.popleft() if pending else ""


def env_split_string(option: str, pending: deque) -> str | None:
    if option == ENV_SPLIT_STRING_OPTION:
        return take_word(pending)
    if option.startswith(ENV_SPLIT_STRING_OPTION + "="):
        return option.split("=", 1)[1]
    if option.startswith("--"):
        return None
    for position, letter in enumerate(option[1:], 1):
        if "-" + letter in WRAPPER_OPTIONS_WITH_VALUE["env"]:
            return None
        if letter == "S":
            return option[position + 1:] or take_word(pending)
    return None


def split_environment_string(value: str) -> list[str]:
    try:
        return shlex.split(value)
    except ValueError:
        return value.split()


def skip_wrapper_options(wrapper: str, pending: deque) -> None:
    options_with_value = WRAPPER_OPTIONS_WITH_VALUE[wrapper]
    process_selecting = PROCESS_SELECTING_OPTIONS.get(wrapper, frozenset())
    lone_dash_is_option = wrapper == "env"
    env_strings = 0
    while pending and pending[0].startswith("-") and (
        pending[0] != "-" or lone_dash_is_option
    ):
        option = pending.popleft()
        if option == "--":
            break
        option = canonical_long_option(wrapper, option)
        if wrapper == "env":
            split = env_split_string(option, pending)
            if split is not None:
                env_strings += 1
                if env_strings > MAX_ENV_STRINGS:
                    raise ValueError("too many nested env strings")
                pending.extendleft(reversed(split_environment_string(split)))
                continue
        kind = classify_option(option, options_with_value, process_selecting)
        if kind == "process-selecting":
            pending.clear()
            return
        if kind == "value":
            take_word(pending)
    for _ in range(WRAPPER_POSITIONALS.get(wrapper, 0)):
        take_word(pending)


def program_words(words: list[str]) -> list[str]:
    pending = deque(words)
    while pending:
        word = pending[0]
        wrapper = os.path.basename(word)
        if word in SEGMENT_START_WORDS or ASSIGNMENT.match(word):
            pending.popleft()
        elif wrapper in WRAPPER_OPTIONS_WITH_VALUE:
            pending.popleft()
            skip_wrapper_options(wrapper, pending)
        else:
            break
    return list(pending)


def git_subcommand_index(arguments: list[str]) -> int | None:
    index = 0
    while index < len(arguments):
        argument = arguments[index]
        if argument in GIT_INFORMATION_OPTIONS:
            return None
        if argument in GIT_OPTIONS_WITH_VALUE:
            index += 2
        elif argument.startswith("-"):
            index += 1
        else:
            return index
    return None


def is_guarded_git(arguments: list[str]) -> bool:
    index = git_subcommand_index(arguments)
    if index is None or arguments[index] not in GUARDED_GIT_SUBCOMMANDS:
        return False
    following = arguments[index + 1] if index + 1 < len(arguments) else None
    return following not in GIT_INFORMATION_OPTIONS


def is_guarded_gh(arguments: list[str]) -> bool:
    words: list[str] = []
    index = 0
    while index < len(arguments) and len(words) < 2:
        argument = arguments[index]
        if argument in GH_OPTIONS_WITH_VALUE:
            index += 2
            continue
        index += 1
        if not argument.startswith("-"):
            words.append(argument)
    following = arguments[index] if index < len(arguments) else None
    return tuple(words) in GUARDED_GH_COMMANDS and following not in GH_HELP_OPTIONS


def is_guarded_segment(words: list[str]) -> bool:
    argv = program_words(words)
    if not argv:
        return False
    program = os.path.basename(argv[0])
    if program == "git":
        return is_guarded_git(argv[1:])
    if program == "gh":
        return is_guarded_gh(argv[1:])
    return False


def mentions_guarded_command(text: str) -> bool:
    return any(contains_words_in_order(text, sequence) for sequence in GUARDED_TEXT_SEQUENCES)


def contains_words_in_order(text: str, patterns: tuple) -> bool:
    position = 0
    for pattern in patterns:
        match = pattern.search(text, position)
        if match is None:
            return False
        position = match.end()
    return True


def is_guarded_command(command: str) -> bool:
    joined = join_continuations(command)
    if not GIT_OR_GH_WORD.search(joined):
        return False
    if len(joined) <= MAX_TOKENISED_COMMAND_CHARACTERS:
        readings = dict.fromkeys((joined, join_continuations(as_the_shell_reads(command))))
        try:
            return any(
                is_guarded_segment(segment)
                for reading in readings
                for segment in joined_command_segments(reading)
            )
        except ValueError:
            pass
    return mentions_guarded_command(join_continuations(without_comments(command)))


def echoable(value: object, pattern: re.Pattern) -> str:
    if isinstance(value, str) and pattern.fullmatch(value):
        return value
    return INVALID


def shown_path(path: Path) -> str:
    text = str(path)
    if len(text) <= MAX_PATH_CHARACTERS:
        return text
    kept = MAX_PATH_CHARACTERS - len(PATH_ELLIPSIS)
    head = kept // 2
    return text[:head] + PATH_ELLIPSIS + text[len(text) - (kept - head):]


def malformed(path: Path, problem: str) -> Blocked:
    return Blocked(
        f"Blocked: {shown_path(path)} is malformed ({problem}), so the commit gate cannot tell "
        f"whether the active ticket's gates are met. Ask the user to fix or remove it. "
        f"{USER_DECISION}"
    )


def read_json_object(path: Path) -> dict | None:
    try:
        with open(path, "rb") as handle:
            raw = handle.read(MAX_FILE_BYTES + 1)
    except FileNotFoundError:
        return None
    except OSError:
        raise malformed(path, "unreadable")
    if len(raw) > MAX_FILE_BYTES:
        raise malformed(path, "larger than 1 MiB")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise malformed(path, "not valid UTF-8")
    if not text.strip():
        raise malformed(path, "empty")
    try:
        data = json.loads(text)
    except RecursionError:
        raise malformed(path, "nested too deeply")
    except ValueError:
        raise malformed(path, "invalid JSON")
    if not isinstance(data, dict):
        raise malformed(path, "top level is not an object")
    return data


def active_ticket_id(pointer: dict, pointer_path: Path) -> str | None:
    ticket = pointer.get("ticket")
    if "ticket" not in pointer or not (ticket is None or (isinstance(ticket, str) and ticket)):
        raise malformed(pointer_path, "'ticket' must be a non-empty string or null")
    return ticket


def validate_required_gates(required_gates: object, ledger_path: Path) -> dict:
    if not isinstance(required_gates, dict):
        raise malformed(ledger_path, "'required_gates' must be an object")
    for name, entry in required_gates.items():
        label = f"required_gates.{echoable(name, GATE_NAME)}"
        if not isinstance(entry, dict):
            raise malformed(ledger_path, f"{label} must be an object")
        if entry.get("refusal") not in REFUSALS:
            raise malformed(ledger_path, f"{label}.refusal must be hard or soft")
        if entry.get("phase") not in PHASES:
            raise malformed(ledger_path, f"{label}.phase must be pre_implementation or pre_done")
    return required_gates


def is_unmet(ticket: dict, gate: str) -> bool:
    gates = ticket.get("gates")
    entry = gates.get(gate) if isinstance(gates, dict) else None
    state = entry.get("state") if isinstance(entry, dict) else None
    return state != "passed"


def unmet_gates_reason(ticket_id: str, ledger_path: Path, pointer_path: Path, lines: list[str]) -> str:
    header = (
        f"Blocked: ticket {ticket_id} has unmet hard pre-implementation gates "
        f"(ledger {shown_path(ledger_path)}):"
    )
    footer = (
        "To clear: run the owner so the gate is recorded as passed, or clear the active "
        f"ticket in {shown_path(pointer_path)}. {USER_DECISION}"
    )
    used = len(header) + len(footer) + 2
    limit = MAX_REASON_CHARACTERS - OMITTED_GATES_RESERVE
    shown: list[str] = []
    for line in lines:
        if used + len(line) + 1 > limit:
            break
        shown.append(line)
        used += len(line) + 1
    if len(shown) < len(lines):
        shown.append(f"- ... and {len(lines) - len(shown)} more")
    return "\n".join([header, *shown, footer])


def check(root: Path) -> str | None:
    pointer_path = root / ACTIVE_TICKET_FILE
    ledger_path = root / LEDGER_FILE
    pointer = read_json_object(pointer_path)
    if pointer is None:
        return None
    ticket_id = active_ticket_id(pointer, pointer_path)
    if ticket_id is None:
        return None
    shown_id = echoable(ticket_id, TICKET_ID)
    ledger = read_json_object(ledger_path)
    if ledger is None:
        raise Blocked(
            f"Blocked: active ticket {shown_id} is set in {shown_path(pointer_path)} but the "
            f"ledger {shown_path(ledger_path)} is missing. Run the workflow-engine to record the ticket, or "
            f"clear the active ticket. {USER_DECISION}"
        )
    if ticket_id not in ledger:
        raise Blocked(
            f"Blocked: active ticket {shown_id} is not in the ledger {shown_path(ledger_path)}. "
            f"Run the workflow-engine to record the ticket, or clear the active ticket in "
            f"{shown_path(pointer_path)}. {USER_DECISION}"
        )
    ticket = ledger[ticket_id]
    if not isinstance(ticket, dict):
        raise malformed(ledger_path, f"ledger entry {shown_id} is not an object")
    if "required_gates" not in ticket:
        return None
    required_gates = validate_required_gates(ticket["required_gates"], ledger_path)
    lines = [
        f"- {echoable(name, GATE_NAME)} required — run {echoable(entry.get('owner'), OWNER)}"
        for name, entry in required_gates.items()
        if entry["refusal"] == "hard" and entry["phase"] == PRE_IMPLEMENTATION
        and is_unmet(ticket, name)
    ]
    if not lines:
        return None
    return unmet_gates_reason(shown_id, ledger_path, pointer_path, lines)


def blocking_reason(root: Path) -> str | None:
    try:
        reason = check(root)
    except Blocked as blocked:
        reason = str(blocked)
    return reason[:MAX_REASON_CHARACTERS] if reason else None


def ledger_root(cwd: str) -> Path:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=cwd, capture_output=True, text=True, timeout=2,
        )
    except (OSError, ValueError, subprocess.SubprocessError):
        return Path(cwd)
    top_level = result.stdout.strip()
    if result.returncode != 0 or not top_level:
        return Path(cwd)
    return Path(top_level)


def parse_payload(raw: bytes) -> tuple[str, str]:
    try:
        payload = json.loads(raw.decode("utf-8", errors="replace"))
    except RecursionError:
        raise UnusablePayload("payload is nested too deeply")
    except ValueError:
        raise UnusablePayload("payload is not valid JSON")
    if not isinstance(payload, dict):
        raise UnusablePayload("payload is not an object")
    if payload.get("tool_name") != "Bash":
        raise UnusablePayload("payload is not a Bash tool call")
    tool_input = payload.get("tool_input")
    command = tool_input.get("command") if isinstance(tool_input, dict) else None
    if not isinstance(command, str):
        raise UnusablePayload("payload has no command string")
    cwd = payload.get("cwd")
    return command, cwd if isinstance(cwd, str) and cwd else os.getcwd()


def deny(reason: str) -> dict:
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }


def run(raw: bytes) -> int:
    command, cwd = parse_payload(raw)
    if not is_guarded_command(command):
        return 0
    reason = blocking_reason(ledger_root(cwd))
    if reason:
        print(json.dumps(deny(reason)))
    return 0


def main() -> int:
    try:
        return run(sys.stdin.buffer.read())
    except UnusablePayload as problem:
        message = str(problem)
    except Exception as failure:
        message = f"unexpected {type(failure).__name__}"
    print(f"commit gate skipped: {message}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
