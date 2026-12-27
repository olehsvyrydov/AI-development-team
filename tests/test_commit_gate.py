import gc
import io
import json
import subprocess
import sys
import time

import pytest

from conftest import COMMIT_GATE_PATH

GUARDED_COMMANDS = [
    "git commit -m m",
    "cd x && git commit -m m",
    "git -C x commit",
    "git -c user.name=a commit",
    "git --git-dir=x/.git --work-tree=x commit",
    "git --git-dir x/.git commit",
    "git --no-pager commit",
    "git -P commit",
    "GIT_DIR=.git git commit",
    "git commit --amend",
    "git commit -m \"mention git push\"",
    "git push --force origin b",
    "git push --delete origin b",
    "git push",
    "gh pr create --fill",
    "gh pr new",
    "gh -R owner/repo pr create",
    "gh --repo=owner/repo pr create",
    "(git commit -m m)",
    "echo $(git push)",
    "echo `git push`",
    "echo a\ngit commit",
    "git status; git commit",
    "git status && git push || true",
    "git status | git push",
    "sleep 1 & git push",
    "xargs git commit",
    "xargs -I {} git commit {}",
    "time git commit",
    "command git push",
    "/usr/bin/git push",
    "sudo git push",
    "sudo -u deploy git push",
    "env A=1 git commit",
    "env -i -u HOME A=1 git commit",
    "timeout 5 git push",
    "timeout -s KILL 5 git push",
    "nice -n 10 git push",
    "nohup git push",
    "stdbuf -oL git push",
    "exec git push",
    "if true; then git commit; fi",
    "! git push",
    "{ git push; }",
    "while git push; do :; done",
    "git commit -m \"$(cat <<'EOF'\nSubject\n\nBody line\nEOF\n)\"",
    ">/dev/null git commit -m x",
    "2>&1 git push",
    "2>/dev/null git push",
    "&>log git push",
    ">>log git commit",
    "<input git commit",
    "1>out 2>&1 git push",
    "A=1 >/dev/null git push",
    "sudo >/dev/null git push",
    "git --no-advice commit",
    "git --no-lazy-fetch push",
    "git --attr-source HEAD commit",
    "git --attr-source=HEAD commit",
    "git -C x --attr-source HEAD --unknown-flag push",
    "env -S \"git commit\"",
    "env --split-string=\"git push\"",
    "env --split-string \"git push\"",
    "env -S\"git commit\"",
    "env -i -S \"A=1 git commit\"",
    "env -S \"env -S 'git push'\"",
    "doas git commit",
    "doas -u root git commit",
    "doas -C /etc/doas.conf git push",
    "ionice -c3 git commit",
    "ionice -c 3 -n 5 git push",
    "ionice -t git push",
    "chronic git commit",
    "chronic -e git push",
    "chronic -ev git push",
    "cat <<'EOF'\ngit push\nEOF",
    "git -C \"my dir\" commit -m don't",
    "git -C 'my dir' push origin don't",
    "git -c 'user.name=A B' commit -m don't",
    "git --git-dir=\"my dir/.git\" commit -m don't",
    "git --no-advice -C \"my dir\" push don't",
    "gh -R \"owner/repo\" pr create --title don't",
    "git >/dev/null commit",
    "git 2>&1 push",
    "gh 2>/dev/null pr create",
    "git -C x >log commit -m x",
    "git -C x 3<>f push",
    "git --no-advice &>f commit",
    "env -iu X git push",
    "env -iC dir git push",
    "env -iuX git push",
    "env --split 'git push'",
    "env --s 'git push'",
    "env --split-s=\"git push\"",
    "env --unset X git push",
    "env --unset=X git push",
    "env --un X git push",
    "env --chdir d git push",
    "env --ch d git push",
    "sudo -iu root git push",
    "doas -nu root git push",
    "doas -a style git push",
    "doas -su root git push",
    "doas -C conf -u root git push",
    "ionice -c3 -t git push",
    "git commit -m 'a;b'",
    "doas git commit -m don't",
    ">/dev/null git commit -m don't",
    "2>&1 git push don't",
    "ionice -c3 git commit -m don't",
    "chronic git push don't",
    "timeout 5 git push don't",
    "nice -n 5 git push don't",
    "stdbuf -oL git push don't",
    "builtin git push don't",
    "env -S 'git push' don't",
    "env -S\"git push\" don't",
    "git >/dev/null commit -m don't",
    "git 2>&1 push don't",
    "gh 2>/dev/null pr create --title don't",
    "sudo --us root git commit",
    "sudo --user=root git commit",
    "timeout --sig KILL 5 git push",
    "timeout --kill-a 3 5 git push",
    "nice --adj 5 git commit",
    "stdbuf --out L git commit",
    "time --out f git commit",
    "xargs --max-a 1 git push",
    "ionice --classd 5 git push",
    "env --uns X git push",
    "git -C '>' commit",
    "gh -R \"<\" pr create",
    "git -C '2>&1' push",
    "git -C \">\" push origin",
    "timeout 60 >/tmp/log git push",
    "nice -n 10 >/dev/null git commit",
    "sudo -u 1000 >/dev/null git commit",
    "git -C 2 >f commit",
    "git push 2>&1",
    "env - git commit",
    "env -i - git commit",
    "env - -i git push",
    "git -C ';' commit",
    "git -C '&&' push",
    "gh -R '|' pr create",
    "git -C \"||\" push",
    "git -C '(' commit",
    "git -C '&' push",
    "git -C \";\" commit; ls",
    "timeout -- 5 git push",
    "env -- git commit",
    "echo a;>/dev/null git commit -m x",
    "cd x&&>/dev/null git push",
    "(>/dev/null git commit -m x)",
    "true||>/dev/null git push",
    "echo $(>/dev/null git push)",
    "echo x|>o git push",
    "echo x|&>o git push",
    "echo `>/dev/null git push`",
    "echo a;<in git commit",
    "echo a;2>&1 git push",
    "echo a&&2>/dev/null git push",
    "echo a&&(>/dev/null git push)",
    "env -S \"-i git push\"",
    "env -S \"-u X git push\"",
    "env -S\"-C /tmp git commit\"",
    "env -S \"--\" git push",
    "env -S \"-S 'git push'\"",
    "xargs --process-slot-var SLOT git push",
    "git commit -m -h",
    "git commit -m x",
    "git push origin -h",
    "/usr/bin/git commit",
    "FOO+=x git push",
    "a[0]=x git push",
    "a[i+1]+=x git commit -m x",
    "env -S \"git push 'x\"",
]

UNGUARDED_COMMANDS = [
    "",
    "ls",
    "git",
    "git status",
    "git log --grep commit",
    "git commit-graph write",
    "git -C commit status",
    "git diff --stat",
    "gh pr view",
    "gh pr list",
    "gh issue create",
    "echo \"git commit\"",
    "echo \"run git push later\"",
    "echo git push",
    "cat commit.md",
    "git --no-pager log",
    "git -C x diff",
    "git --attr-source HEAD status",
    "git --no-advice status",
    "ls > git",
    "cat file | grep git",
    "echo hi >/dev/null",
    "2>&1 git status",
    ">/dev/null git log --grep commit",
    "env -S \"echo git commit\"",
    "env -S \"git status\"",
    "doas ls",
    "ionice -c3 ls",
    "chronic ls",
    "git -C \"my dir\" status -m don't",
    "echo x > commit",
    "git log --grep commit",
    "git status >/dev/null",
    "git >/dev/null status",
    "git 2>&1 log --grep push",
    "env -iu git push",
    "ionice -c2 -p 1 git push",
    "ionice -P 1 git push",
    "ionice --pid 1 git push",
    "ionice -tp 1 git push",
    "ionice -u 1000 git push",
    "ionice --pi 1 git push",
    "sudo --ch x git push",
    "git -C '>' status",
    "git commit-graph write",
    "git -C '>' log --grep commit",
    "echo 'a; git push'",
    "echo \"x && git commit\"",
    "echo ';' git commit",
    "echo '&&' git push",
    "echo '|' git push",
    "git -C ';' status",
    "git --help commit",
    "git -h commit",
    "git --version",
    "git -C x --help push",
    "git --no-pager --help commit",
    "echo a;>/dev/null git status",
    "echo a&&>/dev/null echo git push",
    "git commit -h",
    "git commit --help",
    "git push --help",
    "git push -h",
    "git -C x commit -h",
    "git --no-pager push --help",
]

DOCUMENTED_LIMITS_NOT_GUARDED = [
    "bash -c 'git commit'",
    "sh -c \"git push\"",
    "eval \"git commit\"",
    "gc -m message",
    "git merge feature",
    "git cherry-pick abc123",
    "git revert abc123",
    "git am change.patch",
    "git rebase main",
    "git commit-tree HEAD^{tree}",
    "gh api -X POST repos/owner/repo/pulls",
    "echo \"$(git push)\"",
    "watch git commit",
    "unknown-wrapper git push",
    "OUT=\"$(git push 2>&1)\"",
    "OUT=`git push`",
    "git -C $(git rev-parse --show-toplevel) commit -m x",
]


@pytest.mark.parametrize("command", GUARDED_COMMANDS)
def test_commit_push_and_pr_creation_are_guarded(commit_gate, command):
    assert commit_gate.is_guarded_command(command)


@pytest.mark.parametrize("command", UNGUARDED_COMMANDS)
def test_other_commands_are_not_guarded(commit_gate, command):
    assert not commit_gate.is_guarded_command(command)


@pytest.mark.parametrize("command", DOCUMENTED_LIMITS_NOT_GUARDED)
def test_documented_bypasses_are_not_guarded(commit_gate, command):
    assert not commit_gate.is_guarded_command(command)


def test_heredoc_body_text_that_looks_like_a_commit_is_guarded(commit_gate):
    assert commit_gate.is_guarded_command("cat <<EOF\ngit commit\nEOF")


def test_quoted_heredoc_body_text_that_looks_like_a_push_is_guarded(commit_gate):
    assert commit_gate.is_guarded_command("cat <<'EOF'\ngit push\nEOF")
    assert commit_gate.is_guarded_command("cat <<\"EOF\"\ngit push\nEOF")
    assert commit_gate.is_guarded_command("cat <<-EOF\n\tgit push\nEOF")


@pytest.mark.parametrize(
    "command, expected",
    [
        ("2>&1 git push", [["git", "push"]]),
        (">/dev/null git commit", [["git", "commit"]]),
        ("git >/dev/null commit", [["git", "commit"]]),
        ("git 2>&1 push", [["git", "push"]]),
        ("git commit 3<>f", [["git", "commit"]]),
        ("git &>f commit", [["git", "commit"]]),
        ("git >> f commit", [["git", "commit"]]),
        ("git <<< word push", [["git", "push"]]),
        ("ls > git", [["ls"]]),
        ("git -C 2 >f commit", [["git", "-C", "2", "commit"]]),
        ("echo 2 > f", [["echo", "2"]]),
        ("echo 2>f", [["echo"]]),
        ("echo \"2\">f", [["echo", "2"]]),
        ("git -C '>' commit", [["git", "-C", ">", "commit"]]),
        ("git -C \"<\" commit", [["git", "-C", "<", "commit"]]),
        ("echo a\\>b", [["echo", "a>b"]]),
        ("echo x > commit", [["echo", "x"]]),
    ],
)
def test_redirections_and_their_targets_are_removed_from_every_segment(
    commit_gate, command, expected
):
    assert commit_gate.command_segments(command) == expected


UNPARSEABLE_GUARDED_COMMANDS = [
    "git commit -m \"unterminated",
    "echo 'unterminated; gh pr create",
    "git push origin \\",
    "cd x && git push \"unterminated",
    "(git commit -m 'unterminated",
    "/usr/bin/git -C x commit -m \"unterminated",
    "GIT_DIR=.git git push \"unterminated",
    "sudo git push \"unterminated",
    "gh -R owner/repo pr create --title \"unterminated",
    "echo a\ngit commit \"unterminated",
    "A=b C=d git push \"unterminated",
    "git -C \"my dir\" commit -m don't",
    "git -C \"a\" -C \"b\" commit -m don't",
    "git -c 'k=v w' push don't",
    "if git commit -F - <<EOF\nit's\nEOF\nthen echo ok; fi",
    "! git push origin main 'x",
    "do git push; done 'x",
    "GIT_AUTHOR_NAME='Jane Doe' git commit -F - <<EOF\nit's done\nEOF",
    "TZ=UTC GIT_X=\"a b\" git commit 'x",
    "git -C a\\ b commit 'x",
    "git -C \"a;b\" commit -m don't",
    "doas git commit -m don't",
    ">/dev/null git commit -m don't",
    "timeout 5 git push don't",
    "env -S 'git push' don't",
    "gh 2>/dev/null pr create --title don't",
    "echo \"git push later\" don't",
    "gh pr create 'x",
    "gh --repo x pr new 'y",
]


def assert_cannot_be_tokenised(commit_gate, command):
    with pytest.raises(ValueError):
        commit_gate.joined_command_segments(commit_gate.join_continuations(command))


def made_unterminated(commit_gate, command):
    for closing in (command[-1], "'", '"'):
        candidate = command[:-1] + closing
        try:
            commit_gate.joined_command_segments(commit_gate.join_continuations(candidate))
        except ValueError:
            return candidate
    pytest.fail("could not make the command untokenisable")


@pytest.mark.parametrize("command", UNPARSEABLE_GUARDED_COMMANDS)
def test_every_unparseable_guarded_command_really_cannot_be_tokenised(commit_gate, command):
    assert_cannot_be_tokenised(commit_gate, command)


@pytest.mark.parametrize("command", UNPARSEABLE_GUARDED_COMMANDS)
def test_a_command_that_cannot_be_tokenised_is_guarded_when_it_mentions_a_guarded_verb(
    commit_gate, command
):
    assert commit_gate.is_guarded_command(command)


@pytest.mark.parametrize(
    "command",
    [
        "git commit-tree HEAD^{tree} \"unterminated",
        "echo \"unterminated git status",
        "echo 'unterminated gh pr view",
        "git log --grep \"unterminated",
        "mygit push \"unterminated",
        "git-commit-lint 'x",
        "gitk --all commit-graph 'x",
        "npm run git-commit-lint 'x",
        "push git commit-graph 'x",
        "commit git 'x",
        "gh pr view 'x",
        "gh create pr 'x",
        "git_push 'x",
    ],
)
def test_the_text_fallback_requires_the_words_in_order_and_not_inside_longer_words(
    commit_gate, command
):
    assert not commit_gate.is_guarded_command(command)


TIMING_FLOOR_SECONDS = 1e-3
TIMING_RUNS = 5


def repeated_commands_within_the_cap(commit_gate, repeated, prefix="", suffix="", shrink=16):
    large_count = (commit_gate.MAX_TOKENISED_COMMAND_CHARACTERS - len(prefix) - len(suffix)) // len(
        repeated
    )
    small_count = large_count // shrink
    return (
        prefix + repeated * small_count + suffix,
        prefix + repeated * large_count + suffix,
    )


def fastest_call_seconds(function, argument):
    best = float("inf")
    gc.disable()
    try:
        for _ in range(TIMING_RUNS):
            start = time.perf_counter()
            function(argument)
            best = min(best, time.perf_counter() - start)
    finally:
        gc.enable()
    return max(best, TIMING_FLOOR_SECONDS)


def fastest_seconds(commit_gate, command):
    return fastest_call_seconds(commit_gate.is_guarded_command, command)


FALLBACK_REPEATED_INPUTS = [
    ">&",
    "git ",
    "gh pr ",
    "git x ",
    "commit-graph ",
    "-C \"a\" ",
    "-C \"a;",
    "--x=\"a;",
    "git -C 'a;",
    "git -C \"a\n",
    "sudo git -C \"a;",
    "sudo >\"a;git ",
    "git >a ",
]


@pytest.mark.parametrize("repeated", FALLBACK_REPEATED_INPUTS)
def test_the_text_fallback_cost_does_not_grow_quadratically_with_repeated_input(
    commit_gate, repeated
):
    small_command, large_command = repeated_commands_within_the_cap(
        commit_gate, repeated, prefix="git ", suffix="'"
    )
    small_command = made_unterminated(commit_gate, small_command)
    large_command = made_unterminated(commit_gate, large_command)
    assert len(large_command) <= commit_gate.MAX_TOKENISED_COMMAND_CHARACTERS

    small = fastest_seconds(commit_gate, small_command)
    large = fastest_seconds(commit_gate, large_command)

    assert large / small < 64


FALLBACK_SEPARATOR_PREFIXES = [";", "A=;", "(", "\n", "a=b ", "x/ "]


@pytest.mark.parametrize("prefix", FALLBACK_SEPARATOR_PREFIXES)
def test_the_text_fallback_cost_does_not_grow_quadratically_with_separators(commit_gate, prefix):
    small_command, large_command = repeated_commands_within_the_cap(
        commit_gate, prefix, suffix="git x '"
    )
    small_command = made_unterminated(commit_gate, small_command)
    large_command = made_unterminated(commit_gate, large_command)
    assert len(large_command) <= commit_gate.MAX_TOKENISED_COMMAND_CHARACTERS

    small = fastest_seconds(commit_gate, small_command)
    large = fastest_seconds(commit_gate, large_command)

    assert large / small < 64


def assert_linear_in_length(commit_gate, small_text, large_text, limit):
    small = fastest_call_seconds(commit_gate.mentions_guarded_command, small_text)
    large = fastest_call_seconds(commit_gate.mentions_guarded_command, large_text)

    assert large / small < limit


SHELL_READING_SHAPES = [
    "<<\\''", "<<\\\"\"", "<<'a' ", "<<a ", "<<-\"a\"", "<<'", "<<\"", "<<  ", "<<\\", "<<\\<\\", "<<a\na\n", "<<a \\\n",
    "# x\n", "a#'", "\\", "\"#\n",
]


@pytest.mark.parametrize("prefix", ["git x ", "git commit -m \""])
@pytest.mark.parametrize("repeated", SHELL_READING_SHAPES)
def test_the_shell_reading_costs_time_linear_in_the_length_of_the_command(
    commit_gate, prefix, repeated
):
    small_text = prefix + repeated * (1_000 // len(repeated))
    large_text = prefix + repeated * (8_000 // len(repeated))

    small = fastest_call_seconds(commit_gate.as_the_shell_reads, small_text)
    large = fastest_call_seconds(commit_gate.as_the_shell_reads, large_text)

    assert large / small < 20


MANY_MATCH_SHAPES = {
    "git ": ("git ", "git "),
    "git x ": ("git ", "git x "),
    "gh pr ": ("git ", "gh pr "),
    "git -C 'a;": ("git ", "git -C 'a;"),
    "sudo git -C \"a;": ("git ", "sudo git -C \"a;"),
    "sudo >\"a;git ": ("git ", "sudo >\"a;git "),
    "git >a ": ("git ", "git >a "),
    "commit without git": ("", "commit "),
    "push without git": ("", "push "),
    "create after gh without pr": ("gh ", "create "),
    "new after gh without pr": ("gh ", "new "),
    "pr new without gh": ("git ", "pr new "),
}


@pytest.mark.parametrize("shape", sorted(MANY_MATCH_SHAPES))
def test_the_word_order_rule_alone_costs_time_linear_in_the_length_of_many_match_input(
    commit_gate, shape
):
    prefix, repeated = MANY_MATCH_SHAPES[shape]
    small_text = prefix + repeated * (50_000 // len(repeated)) + "'"
    large_text = prefix + repeated * (400_000 // len(repeated)) + "'"

    assert_linear_in_length(commit_gate, small_text, large_text, 20)


COMMENTS_THAT_MENTION_A_GUARDED_VERB = [
    "git status # don't commit",
    "git log --oneline # what's in the last commit",
    "# what's changed\ngit status\n# last commit\ngit log -1",
    "git status;# don't push",
    "gh pr view 12 # don't create a new one",
    "git log --grep \\\" # don't commit",
    "git status # then (maybe) commit, don't",
]


@pytest.mark.parametrize("command", COMMENTS_THAT_MENTION_A_GUARDED_VERB)
def test_a_comment_does_not_count_in_a_command_that_cannot_be_tokenised(commit_gate, command):
    with pytest.raises(ValueError):
        commit_gate.command_segments(command)
    assert not commit_gate.is_guarded_command(command)


GUARDED_COMMANDS_BESIDE_A_HASH = [
    "echo \"step #1\" && git commit -m x # don't",
    "echo \"step #1\" && git commit -F - <<'EOF'\nWe don't wait\nEOF",
    "cat > notes.md <<'EOF'\nWe don't wait\nEOF\ngit commit -m 'Close #12'",
    "echo don't # git push",
    "git log a#b don't && git push",
    "git -C a#b commit -m don't",
    "echo \\# don't && git push",
    "echo \"a \\\" # b\" && git push # don't",
    "# don't stop here \\\ngit push",
    "gh issue comment 5 --body \"Done.\nRefs #12\" && git push  # don't forget the tag",
    "echo ${l%% #*} && git push # don't",
    "echo $'it\\'s #5' && git push",
]


@pytest.mark.parametrize("command", GUARDED_COMMANDS_BESIDE_A_HASH)
def test_a_hash_that_starts_no_comment_does_not_hide_a_guarded_command(commit_gate, command):
    assert commit_gate.is_guarded_command(command)


GUARDED_COMMANDS_BETWEEN_TWO_APOSTROPHES_THE_SHELL_DOES_NOT_QUOTE_WITH = [
    "# Don't include the lockfile\ngit add src && git commit -m \"feat: x\"\n# That's all",
    "git add -A   # everything, don't skip\ngit commit -m \"wip\"   # we'll squash later",
    "# Don't push yet\ngit commit -F - <<'EOF'\nfix: it's done\nEOF",
    "# Don't forget the reviewers\ngh pr create --fill\n# that's the last step",
    "echo start # say \"hi\ngit push\necho end # \"done",
    "git status # note \\\ngit push",
    "cat > a.md <<'EOF'\nDon't forget the tests.\nEOF\ngit add a.md && git commit -m notes\n"
    "cat > b.md <<'EOF'\nIt's done.\nEOF",
    "cat > a.md <<EOF\nDon't\nEOF\ngit push\ncat > b.md <<EOF\nIt's\nEOF",
    "cat > a.md <<\\EOF\nDon't\nEOF\ngit push\ncat > b.md <<\"EOF\"\nIt's\nEOF",
    "cat <<-EOF\n\tDon't\n\tEOF\ngit push\ncat <<-EOF\n\tIt's\n\tEOF",
    "cat <<A <<B\nDon't\nA\nstill\nB\ngit push\ncat <<A\nIt's\nA",
    "gh issue create --body \"$(cat <<'EOF'\nsay \"hi\nEOF\n)\"\ngit push\n"
    "gh issue create --body \"$(cat <<'EOF'\nsay \"bye\nEOF\n)\"",
    "# Don't wait\ngit commit -m \"Fix it\n\nCloses #12\"\n# that's it",
    "# Don't wait\necho $((1<<2))\ngit push\n# that's it",
    "# Don't\ncat <<'EOF' | \\\n  gh pr create --body-file -\nit's done\nEOF\nls",
    "# Don't skip the docs\ncat > notes.md <<'EOF' \\\n  && git add notes.md && git commit -m notes\nIt's done.\nEOF\necho done",
]


@pytest.mark.parametrize(
    "command", GUARDED_COMMANDS_BETWEEN_TWO_APOSTROPHES_THE_SHELL_DOES_NOT_QUOTE_WITH
)
def test_an_apostrophe_in_a_comment_or_a_heredoc_does_not_hide_a_guarded_command(
    commit_gate, command
):
    assert commit_gate.is_guarded_command(command)


@pytest.mark.parametrize(
    "command",
    [
        "echo \"a\n# b\"\ngit push\necho \"c\n# d\"",
        "echo a\\\n#b && git push",
        "echo 'a\\'\n# it's\ngit push\necho 'a\\'",
        "bash <<'EOF'\ngit push\nEOF",
    ],
)
def test_the_text_as_it_stands_is_read_as_well(commit_gate, command):
    assert commit_gate.is_guarded_command(command)


@pytest.mark.parametrize(
    "command",
    [
        "gh pr comment 80 --body \"A new test.\nCloses #12\"",
        "# Don't commit here\ngit status\n# that's all, no push",
        "cat > a.md <<'EOF'\nDon't commit.\nEOF\ngit status\ncat > b.md <<'EOF'\nIt's a push.\nEOF",
    ],
)
def test_reading_without_comments_and_heredocs_blocks_no_harmless_command(commit_gate, command):
    assert not commit_gate.is_guarded_command(command)


@pytest.mark.parametrize(
    "command, expected",
    [
        ("git status # note\nls", "git status \nls"),
        ("echo a#b '# c' \"# d\" \\# e", "echo a#b '# c' \"# d\" \\# e"),
        ("echo \"a\n# b\" # c", "echo \"a\n# b\" "),
        ("cat <<'EOF' # c\nbody\nEOF\nls", "cat <<'EOF' \nls"),
        ("cat <<-EOF\n\tbody\n\tEOF\nls", "cat <<-EOF\nls"),
        ("cat <<EOF\nbody\n EOF\n\tEOF\nEOF\nls", "cat <<EOF\nls"),
        ("echo \"$(cat <<'EOF'\nsay \"hi\nEOF\n)\"\nls", "echo \"$(cat <<'EOF'\n)\"\nls"),
        ("cat <<\"END OF\"\nbody\nEND OF\nls", "cat <<\"END OF\"\nls"),
        ("cat <<A; cat <<B\na\nA\nb\nB\nls", "cat <<A; cat <<B\nls"),
        ("cat <<EOF | \\\n  tr a b\nbody\nEOF\nls", "cat <<EOF | \\\n  tr a b\nls"),
        ("cat <<EOF \"x\\\ny\"\nbody\nEOF\nls", "cat <<EOF \"x\\\ny\"\nls"),
        ("cat <<EOF x\\\\\nbody\nEOF\nls", "cat <<EOF x\\\\\nls"),
        ("cat <<EOF # c \\\nbody\nEOF\nls", "cat <<EOF \nls"),
        ("cat <<EOF\nno end\nls", "cat <<EOF\nno end\nls"),
        ("cat <<< word\nword\nls", "cat <<< word\nword\nls"),
        ("echo 'a <<EOF'\nls\nEOF", "echo 'a <<EOF'\nls\nEOF"),
        ("echo $((1<<2))\nls", "echo $((1<<2))\nls"),
    ],
)
def test_the_shell_reading_leaves_out_comments_and_heredoc_bodies(commit_gate, command, expected):
    assert commit_gate.as_the_shell_reads(command) == expected


def test_comments_are_left_out_of_a_command_too_long_to_tokenise(commit_gate, monkeypatch):
    monkeypatch.setattr(commit_gate, "MAX_TOKENISED_COMMAND_CHARACTERS", 10)
    assert not commit_gate.is_guarded_command("git status # then commit")
    assert commit_gate.is_guarded_command("git commit # then status")


def test_a_python_whose_shlex_lacks_what_the_lexer_uses_leaves_the_word_order_rule_in_force(
    commit_gate, monkeypatch
):
    def renamed(_lexer):
        raise AttributeError("'RecordingLexer' object has no attribute '_pushback_chars'")

    monkeypatch.setattr(commit_gate.RecordingLexer, "tokens", renamed)
    assert commit_gate.is_guarded_command("git commit -m x")
    assert commit_gate.is_guarded_command("gh pr create --fill")
    assert not commit_gate.is_guarded_command("git status")


def test_env_strings_nested_beyond_the_limit_are_checked_by_word_order(commit_gate, monkeypatch):
    nested = "env -" + "S-" * 3000 + "S git"
    split = commit_gate.split_environment_string
    calls = []
    monkeypatch.setattr(
        commit_gate, "split_environment_string", lambda value: calls.append(1) or split(value)
    )
    assert commit_gate.is_guarded_command(nested + " push")
    assert not commit_gate.is_guarded_command(nested + " status")
    assert len(calls) <= 2 * commit_gate.MAX_ENV_STRINGS


@pytest.mark.parametrize("command", ["gh pr create --help", "gh pr create -h", "gh -R o/r pr new --help"])
def test_asking_for_help_on_pr_creation_is_not_guarded(commit_gate, command):
    assert not commit_gate.is_guarded_command(command)


@pytest.mark.parametrize("command", ["sudo -p '' git push", 'env -u "" git commit -m x'])
def test_an_empty_option_value_does_not_hide_a_guarded_command(commit_gate, command):
    assert commit_gate.is_guarded_command(command)


def test_help_as_a_later_argument_does_not_hide_pr_creation(commit_gate):
    assert commit_gate.is_guarded_command("gh pr create --title --help")


def test_the_size_cap_counts_the_command_after_continuations_are_joined(commit_gate, monkeypatch):
    prefix = "echo 'git commit' "
    filler = "x" * (commit_gate.MAX_TOKENISED_COMMAND_CHARACTERS - len(prefix))
    chunks = [filler[start:start + 10] for start in range(0, len(filler), 10)]
    command = prefix + "\\\n".join(chunks)
    assert len(command) > commit_gate.MAX_TOKENISED_COMMAND_CHARACTERS
    assert len(commit_gate.join_continuations(command)) == commit_gate.MAX_TOKENISED_COMMAND_CHARACTERS
    tokenised = []
    real = commit_gate.joined_command_segments

    def spy(text):
        tokenised.append(text)
        return real(text)

    monkeypatch.setattr(commit_gate, "joined_command_segments", spy)

    assert not commit_gate.is_guarded_command(command)
    assert len(tokenised) == 1


@pytest.mark.parametrize(
    "command",
    [
        "git \\\ncommit -m x",
        "git \\\n  push",
        "gh pr \\\ncreate --fill",
        "git commit \\\n  -m x",
        "git \\\ncommit -m \"unterminated",
        "gi\\\nt commit -m \"unterminated",
    ],
)
def test_a_backslash_newline_continuation_does_not_hide_a_guarded_command(commit_gate, command):
    assert commit_gate.is_guarded_command(command)


def test_continuations_are_joined_everywhere_as_a_documented_approximation(commit_gate):
    assert commit_gate.command_segments("echo ab\\\ncd") == [["echo", "abcd"]]
    assert commit_gate.command_segments("echo 'one\\\ntwo'") == [["echo", "onetwo"]]


@pytest.mark.parametrize(
    "command",
    [
        "if false; then :; elif git push; then :; fi",
        "diff <(git push) other",
        "echo a#b; git push",
        "echo done # note\ngit commit -m x",
    ],
)
def test_elif_process_substitution_and_hash_inside_words_do_not_hide_a_guarded_command(
    commit_gate, command
):
    assert commit_gate.is_guarded_command(command)


@pytest.mark.parametrize(
    "command",
    [
        "ls -la",
        "cat notes.txt",
        "pwd",
        "python3 -m pytest",
        "cat > notes.md <<'EOF'\nright high though\nEOF",
        "echo github gh_x git-x x-gh",
    ],
)
def test_a_command_naming_neither_git_nor_gh_is_decided_without_tokenising(
    commit_gate, monkeypatch, command
):
    def forbidden(*_args, **_kwargs):
        raise AssertionError("must not run")

    monkeypatch.setattr(commit_gate, "command_segments", forbidden)
    monkeypatch.setattr(commit_gate, "joined_command_segments", forbidden)

    assert not commit_gate.is_guarded_command(command)


def test_a_continuation_inside_the_word_git_does_not_defeat_the_early_exit(commit_gate):
    assert commit_gate.is_guarded_command("g\\\nit push")


def test_the_hook_does_not_look_for_the_repository_for_a_command_naming_neither_git_nor_gh(
    commit_gate, monkeypatch, tmp_path
):
    def forbidden(*_args, **_kwargs):
        raise AssertionError("must not run")

    monkeypatch.setattr(commit_gate.subprocess, "run", forbidden)
    payload = json.dumps(bash_payload("ls", tmp_path)).encode()

    assert commit_gate.run(payload) == 0


@pytest.mark.parametrize(
    "command",
    ["echo \"unterminated git status", "echo 'unterminated gh pr view"],
)
def test_unparseable_commands_without_a_guarded_verb_are_not_guarded(commit_gate, command):
    assert not commit_gate.is_guarded_command(command)


def required(refusal="hard", owner="/secops", phase="pre_implementation"):
    return {"refusal": refusal, "owner": owner, "phase": phase}


def ticket_with(required_gates, gate_states=None, **extra):
    gates = {
        name: {"state": state, "by": None, "at": None}
        for name, state in (gate_states or {}).items()
    }
    return {"title": "t", "track": "standard", "stage": "dev", "gates": gates,
            "required_gates": required_gates, **extra}


def serialise(content):
    return content if isinstance(content, bytes) else json.dumps(content).encode()


class Project:
    def __init__(self, root):
        self.root = root
        self.ledger_path = root / ".workflow-state.json"
        self.pointer_path = root / ".aidevteam" / "state" / "active-ticket.json"

    def set_ledger(self, content):
        self.ledger_path.write_bytes(serialise(content))

    def set_pointer(self, content):
        self.pointer_path.parent.mkdir(parents=True, exist_ok=True)
        self.pointer_path.write_bytes(serialise(content))

    def activate(self, ticket_id, ticket):
        self.set_ledger({ticket_id: ticket})
        self.set_pointer({"ticket": ticket_id})


@pytest.fixture
def project(tmp_path):
    return Project(tmp_path)


@pytest.fixture
def blocked_project(project):
    project.activate("TCK-001", ticket_with(
        {"SECOPS_APPROVED": required()}, {"SECOPS_APPROVED": "pending"}))
    return project


def test_an_unmet_hard_pre_implementation_gate_blocks(commit_gate, blocked_project):
    reason = commit_gate.blocking_reason(blocked_project.root)

    assert "SECOPS_APPROVED" in reason
    assert "run /secops" in reason
    assert "TCK-001" in reason


def test_the_reason_names_the_ledger_path_and_how_to_clear(commit_gate, blocked_project):
    reason = commit_gate.blocking_reason(blocked_project.root)

    assert str(blocked_project.ledger_path) in reason
    assert str(blocked_project.pointer_path) in reason
    assert "Clearing the active ticket or marking a gate passed is the user's decision" in reason
    assert "ask before editing the ledger" in reason


def test_every_unmet_hard_pre_implementation_gate_is_listed(commit_gate, project):
    project.activate("TCK-001", ticket_with(
        {
            "ARCH_APPROVED": required(owner="/arch"),
            "SECOPS_APPROVED": required(),
            "APPROVAL_GATE": required(owner="/verify"),
        },
        {"ARCH_APPROVED": "passed"},
    ))

    reason = commit_gate.blocking_reason(project.root)

    assert "SECOPS_APPROVED required — run /secops" in reason
    assert "APPROVAL_GATE required — run /verify" in reason
    assert "ARCH_APPROVED" not in reason


@pytest.mark.parametrize("state", ["pending", "rejected", "skipped", "unknown-state", None])
def test_a_gate_that_is_not_passed_is_unmet(commit_gate, project, state):
    ticket = ticket_with({"SECOPS_APPROVED": required()}, {"SECOPS_APPROVED": state})
    project.activate("TCK-001", ticket)

    assert "SECOPS_APPROVED" in commit_gate.blocking_reason(project.root)


def test_a_required_gate_missing_from_the_ledger_gates_is_unmet(commit_gate, project):
    project.activate("TCK-001", ticket_with({"SECOPS_APPROVED": required()}))

    assert "SECOPS_APPROVED" in commit_gate.blocking_reason(project.root)


def test_a_ticket_without_a_gates_object_treats_required_gates_as_unmet(commit_gate, project):
    ticket = ticket_with({"SECOPS_APPROVED": required()})
    del ticket["gates"]
    project.activate("TCK-001", ticket)

    assert "SECOPS_APPROVED" in commit_gate.blocking_reason(project.root)


def test_a_passed_gate_allows(commit_gate, project):
    project.activate("TCK-001", ticket_with(
        {"SECOPS_APPROVED": required()}, {"SECOPS_APPROVED": "passed"}))

    assert commit_gate.blocking_reason(project.root) is None


@pytest.mark.parametrize("name", ["CONTEXT_APPROVED", "CONTAINERS_APPROVED", "SPEC_APPROVED"])
def test_a_roadmap_gate_set_back_to_pending_after_its_approval_blocks_again(
    commit_gate, project, name
):
    ticket = ticket_with({name: required(owner="/arch")}, {name: "passed"})
    ticket["gates"][name]["note"] = "billing 1.0.0"
    project.activate("TCK-001", ticket)
    assert commit_gate.blocking_reason(project.root) is None

    ticket["gates"][name] = {
        "state": "pending", "by": None, "at": None, "note": "billing 1.1.0; 1.0.0 was approved"}
    project.activate("TCK-001", ticket)

    assert f"{name} required — run /arch" in commit_gate.blocking_reason(project.root)


def test_a_skip_never_clears_a_hard_gate(commit_gate, project):
    ticket = ticket_with(
        {"SECOPS_APPROVED": required()},
        {"SECOPS_APPROVED": "pending"},
        skips=[{"gate": "SECOPS_APPROVED", "reason": "small change", "by": "/be", "at": "t"}],
    )
    project.activate("TCK-001", ticket)

    assert "SECOPS_APPROVED" in commit_gate.blocking_reason(project.root)


def test_an_unmet_soft_pre_implementation_gate_allows(commit_gate, project):
    project.activate("TCK-001", ticket_with(
        {"DESIGN_APPROVED": required("soft", "/ui")}, {"DESIGN_APPROVED": "pending"}))

    assert commit_gate.blocking_reason(project.root) is None


@pytest.mark.parametrize("refusal", ["hard", "soft"])
def test_an_unmet_pre_done_gate_allows(commit_gate, project, refusal):
    project.activate("TCK-001", ticket_with(
        {"CODE_REVIEWED": required(refusal, "/rev", "pre_done")},
        {"CODE_REVIEWED": "pending"}))

    assert commit_gate.blocking_reason(project.root) is None


def test_a_ticket_without_required_gates_allows(commit_gate, project):
    ticket = ticket_with({})
    del ticket["required_gates"]
    project.activate("TCK-001", ticket)

    assert commit_gate.blocking_reason(project.root) is None


def test_no_active_ticket_file_allows_even_when_the_ledger_would_block(commit_gate, blocked_project):
    blocked_project.pointer_path.unlink()

    assert commit_gate.blocking_reason(blocked_project.root) is None


def test_a_null_active_ticket_allows(commit_gate, blocked_project):
    blocked_project.set_pointer({"ticket": None})

    assert commit_gate.blocking_reason(blocked_project.root) is None


def test_a_null_active_ticket_allows_without_a_ledger(commit_gate, project):
    project.set_pointer({"ticket": None})

    assert commit_gate.blocking_reason(project.root) is None


def test_no_ledger_and_no_active_ticket_allows(commit_gate, project):
    assert commit_gate.blocking_reason(project.root) is None


def test_an_aidevteam_that_is_a_file_blocks_naming_the_unreachable_pointer(commit_gate, project):
    (project.root / ".aidevteam").write_text("not a directory")

    reason = commit_gate.blocking_reason(project.root)

    assert str(project.pointer_path) in reason
    assert "unreadable" in reason


def test_a_state_directory_that_is_a_file_blocks_naming_the_unreachable_pointer(
    commit_gate, project
):
    (project.root / ".aidevteam").mkdir()
    (project.root / ".aidevteam" / "state").write_text("not a directory")

    reason = commit_gate.blocking_reason(project.root)

    assert str(project.pointer_path) in reason
    assert "unreadable" in reason


def test_a_ledger_path_below_a_file_blocks_naming_the_unreachable_ledger(
    commit_gate, tmp_path
):
    (tmp_path / "blocker").write_text("not a directory")
    unreachable = tmp_path / "blocker" / ".workflow-state.json"

    with pytest.raises(commit_gate.Blocked) as blocked:
        commit_gate.read_json_object(unreachable)

    assert str(unreachable) in str(blocked.value)
    assert "unreadable" in str(blocked.value)


def test_a_missing_file_alone_is_treated_as_absent(commit_gate, tmp_path):
    assert commit_gate.read_json_object(tmp_path / "absent.json") is None
    assert commit_gate.read_json_object(tmp_path / "no-such-dir" / "absent.json") is None


def test_the_active_ticket_selects_which_ticket_is_checked(commit_gate, project):
    project.set_ledger({
        "TCK-001": ticket_with({"SECOPS_APPROVED": required()}, {"SECOPS_APPROVED": "pending"}),
        "TCK-002": ticket_with({"SECOPS_APPROVED": required()}, {"SECOPS_APPROVED": "passed"}),
    })

    project.set_pointer({"ticket": "TCK-002"})
    assert commit_gate.blocking_reason(project.root) is None

    project.set_pointer({"ticket": "TCK-001"})
    assert "SECOPS_APPROVED" in commit_gate.blocking_reason(project.root)


def test_an_active_ticket_with_no_ledger_blocks(commit_gate, project):
    project.set_pointer({"ticket": "TCK-001"})

    reason = commit_gate.blocking_reason(project.root)

    assert "TCK-001" in reason
    assert str(project.ledger_path) in reason
    assert "missing" in reason


def test_an_active_ticket_absent_from_the_ledger_blocks(commit_gate, project):
    project.set_ledger({"TCK-002": ticket_with({})})
    project.set_pointer({"ticket": "TCK-001"})

    reason = commit_gate.blocking_reason(project.root)

    assert "TCK-001" in reason
    assert "not in the ledger" in reason


MALFORMED_FILES = [
    ("unreadable", None),
    ("not valid UTF-8", b"\xff\xfe{\"a\": 1}"),
    ("empty", b""),
    ("empty", b"  \n"),
    ("invalid JSON", b"{not json"),
    ("larger than 1 MiB", b"{\"pad\": \"" + b"a" * (1024 * 1024) + b"\"}"),
    ("not an object", b"[1, 2]"),
    ("not an object", b"\"text\""),
    ("not an object", b"null"),
]


@pytest.mark.parametrize("problem,content", MALFORMED_FILES)
def test_a_malformed_ledger_blocks_naming_the_file_and_the_problem(
    commit_gate, project, problem, content
):
    project.set_pointer({"ticket": "TCK-001"})
    if content is None:
        project.ledger_path.mkdir()
    else:
        project.ledger_path.write_bytes(content)

    reason = commit_gate.blocking_reason(project.root)

    assert str(project.ledger_path) in reason
    assert problem in reason


@pytest.mark.parametrize("problem,content", MALFORMED_FILES)
def test_a_malformed_active_ticket_file_blocks_naming_the_file_and_the_problem(
    commit_gate, project, problem, content
):
    project.set_ledger({})
    if content is None:
        project.pointer_path.mkdir(parents=True)
    else:
        project.set_pointer(content)

    reason = commit_gate.blocking_reason(project.root)

    assert str(project.pointer_path) in reason
    assert problem in reason


DEEPLY_NESTED = b"[" * 100000 + b"]" * 100000


def raise_recursion_error(*_args, **_kwargs):
    raise RecursionError


def test_a_deeply_nested_ledger_blocks_whatever_the_interpreter_makes_of_it(commit_gate, project):
    project.set_pointer({"ticket": "TCK-001"})
    project.ledger_path.write_bytes(DEEPLY_NESTED)

    reason = commit_gate.blocking_reason(project.root)

    assert str(project.ledger_path) in reason
    assert "Blocked" in reason


def test_a_deeply_nested_active_ticket_file_blocks_whatever_the_interpreter_makes_of_it(
    commit_gate, project
):
    project.set_ledger({})
    project.set_pointer(DEEPLY_NESTED)

    reason = commit_gate.blocking_reason(project.root)

    assert str(project.pointer_path) in reason
    assert "Blocked" in reason


def test_a_ledger_the_json_parser_cannot_nest_deeply_enough_for_blocks(
    commit_gate, project, monkeypatch
):
    project.activate("TCK-001", ticket_with({}))
    parse = commit_gate.json.loads

    def fail_for_the_ledger_only(text, *args, **kwargs):
        if "required_gates" in text:
            raise RecursionError
        return parse(text, *args, **kwargs)

    monkeypatch.setattr(commit_gate.json, "loads", fail_for_the_ledger_only)

    reason = commit_gate.blocking_reason(project.root)

    assert str(project.ledger_path) in reason
    assert "nested too deeply" in reason


def test_an_active_ticket_file_the_json_parser_cannot_nest_deeply_enough_for_blocks(
    commit_gate, project, monkeypatch
):
    project.set_pointer({"ticket": None})
    monkeypatch.setattr(commit_gate.json, "loads", raise_recursion_error)

    reason = commit_gate.blocking_reason(project.root)

    assert str(project.pointer_path) in reason
    assert "nested too deeply" in reason


def test_a_payload_the_json_parser_cannot_nest_deeply_enough_for_is_unusable(
    commit_gate, monkeypatch
):
    monkeypatch.setattr(commit_gate.json, "loads", raise_recursion_error)

    with pytest.raises(commit_gate.UnusablePayload, match="nested too deeply"):
        commit_gate.parse_payload(b"{}")


@pytest.mark.parametrize("ticket", [1, True, ["TCK-001"], {"id": "TCK-001"}, ""])
def test_an_active_ticket_that_is_neither_a_non_empty_string_nor_null_blocks(commit_gate, project, ticket):
    project.set_ledger({})
    project.set_pointer({"ticket": ticket})

    reason = commit_gate.blocking_reason(project.root)

    assert str(project.pointer_path) in reason
    assert "'ticket' must be a non-empty string or null" in reason


def test_an_active_ticket_file_without_a_ticket_field_blocks(commit_gate, project):
    project.set_ledger({})
    project.set_pointer({"tiket": "TCK-001"})

    reason = commit_gate.blocking_reason(project.root)

    assert str(project.pointer_path) in reason
    assert "'ticket' must be a non-empty string or null" in reason


def test_a_ledger_ticket_entry_that_is_not_an_object_blocks(commit_gate, project):
    project.set_ledger({"TCK-001": "done"})
    project.set_pointer({"ticket": "TCK-001"})

    reason = commit_gate.blocking_reason(project.root)

    assert str(project.ledger_path) in reason
    assert "TCK-001 is not an object" in reason


@pytest.mark.parametrize("required_gates", [[], "SECOPS_APPROVED", 3, None])
def test_required_gates_that_is_not_an_object_blocks(commit_gate, project, required_gates):
    project.activate("TCK-001", ticket_with(required_gates))

    reason = commit_gate.blocking_reason(project.root)

    assert str(project.ledger_path) in reason
    assert "'required_gates' must be an object" in reason


@pytest.mark.parametrize("entry", ["hard", None, ["hard"], 1])
def test_a_required_gate_entry_that_is_not_an_object_blocks(commit_gate, project, entry):
    project.activate("TCK-001", ticket_with({"SECOPS_APPROVED": entry}))

    reason = commit_gate.blocking_reason(project.root)

    assert "required_gates.SECOPS_APPROVED must be an object" in reason


@pytest.mark.parametrize("refusal", ["firm", "HARD", None, 1, ""])
def test_a_required_gate_with_an_unknown_refusal_blocks(commit_gate, project, refusal):
    project.activate("TCK-001", ticket_with({"SECOPS_APPROVED": required(refusal=refusal)}))

    reason = commit_gate.blocking_reason(project.root)

    assert "required_gates.SECOPS_APPROVED.refusal must be hard or soft" in reason


@pytest.mark.parametrize("phase", ["pre_review", "PRE_DONE", None, 1, ""])
def test_a_required_gate_with_an_unknown_phase_blocks(commit_gate, project, phase):
    project.activate("TCK-001", ticket_with({"SECOPS_APPROVED": required(phase=phase)}))

    reason = commit_gate.blocking_reason(project.root)

    assert "required_gates.SECOPS_APPROVED.phase must be pre_implementation or pre_done" in reason


def test_a_malformed_soft_gate_entry_still_blocks(commit_gate, project):
    project.activate("TCK-001", ticket_with({
        "DESIGN_APPROVED": required("soft", "/ui", "pre_done"),
        "PERF_OK": required("soft", "/perf", "whenever"),
    }))

    assert "PERF_OK.phase" in commit_gate.blocking_reason(project.root)


def test_a_malformed_ledger_never_echoes_its_content(commit_gate, project):
    project.set_pointer({"ticket": "TCK-001"})
    project.ledger_path.write_bytes(b"{secret-value-in-a-broken-file")

    assert "secret-value" not in commit_gate.blocking_reason(project.root)


def test_the_reason_never_echoes_titles_notes_or_skip_reasons(commit_gate, project):
    ticket = ticket_with(
        {"SECOPS_APPROVED": required()},
        {"SECOPS_APPROVED": "pending"},
        skips=[{"gate": "SECOPS_APPROVED", "reason": "skip-reason-text", "by": "by-text"}],
    )
    ticket["title"] = "title-text"
    ticket["gates"]["SECOPS_APPROVED"]["note"] = "note-text"
    project.activate("TCK-001", ticket)

    reason = commit_gate.blocking_reason(project.root)

    for leaked in ("title-text", "note-text", "skip-reason-text", "by-text"):
        assert leaked not in reason


@pytest.mark.parametrize("ticket_id", ["TCK 001", "x" * 65, "TCK/001", "TCK\n001", "tck;rm"])
def test_an_invalid_ticket_id_is_not_echoed(commit_gate, project, ticket_id):
    project.activate(ticket_id, ticket_with(
        {"SECOPS_APPROVED": required()}, {"SECOPS_APPROVED": "pending"}))

    reason = commit_gate.blocking_reason(project.root)

    assert "<invalid>" in reason
    assert ticket_id.strip() == "" or ticket_id not in reason


@pytest.mark.parametrize("ticket_id", ["TCK-001", "ADT_130", "a.b-c_9", "x" * 64])
def test_a_valid_ticket_id_is_echoed(commit_gate, project, ticket_id):
    project.activate(ticket_id, ticket_with(
        {"SECOPS_APPROVED": required()}, {"SECOPS_APPROVED": "pending"}))

    assert ticket_id in commit_gate.blocking_reason(project.root)


@pytest.mark.parametrize("gate", ["lower_case_gate", "SECOPS APPROVED", "1GATE", "G" * 65, "GATE\nX"])
def test_an_invalid_gate_name_is_not_echoed(commit_gate, project, gate):
    project.activate("TCK-001", ticket_with({gate: required()}, {gate: "pending"}))

    reason = commit_gate.blocking_reason(project.root)

    assert "<invalid> required" in reason
    assert gate not in reason


@pytest.mark.parametrize("owner", ["secops", "/SecOps", "/a b", "/" + "a" * 33, "/x\ny", ""])
def test_an_invalid_owner_is_not_echoed(commit_gate, project, owner):
    project.activate("TCK-001", ticket_with(
        {"SECOPS_APPROVED": required(owner=owner)}, {"SECOPS_APPROVED": "pending"}))

    reason = commit_gate.blocking_reason(project.root)

    assert "run <invalid>" in reason
    assert owner == "" or owner not in reason


def test_an_invalid_gate_name_is_not_echoed_in_a_malformed_reason(commit_gate, project):
    project.activate("TCK-001", ticket_with({"bad name": required(refusal="firm")}))

    reason = commit_gate.blocking_reason(project.root)

    assert "required_gates.<invalid>.refusal" in reason
    assert "bad name" not in reason


def test_the_reason_is_capped_and_keeps_the_instruction_to_ask_the_user(commit_gate, project):
    gates = {f"GATE_{index}": required() for index in range(500)}
    project.activate("TCK-001", ticket_with(gates, {name: "pending" for name in gates}))

    reason = commit_gate.blocking_reason(project.root)

    assert len(reason) <= 2000
    assert "ask before editing the ledger" in reason
    assert "more" in reason


def test_a_malformed_file_reason_is_capped_even_under_a_very_long_path(commit_gate, tmp_path):
    deep = tmp_path.joinpath(*["d" * 200] * 10)
    deep.mkdir(parents=True)
    Project(deep).set_pointer(b"{broken")

    reason = commit_gate.blocking_reason(deep)

    assert 0 < len(reason) <= 2000


def test_the_user_decision_footer_survives_a_very_long_path_in_a_malformed_file_reason(
    commit_gate, tmp_path
):
    deep = tmp_path.joinpath(*["d" * 200] * 10)
    deep.mkdir(parents=True)
    Project(deep).set_pointer(b"{broken")

    reason = commit_gate.blocking_reason(deep)

    assert len(reason) <= commit_gate.MAX_REASON_CHARACTERS
    assert reason.endswith(commit_gate.USER_DECISION)
    assert reason.startswith("Blocked:")
    assert "invalid JSON" in reason
    assert "..." in reason


def test_the_gate_list_and_clear_instruction_survive_a_very_long_root_path(
    commit_gate, tmp_path
):
    deep = tmp_path.joinpath(*["d" * 200] * 10)
    deep.mkdir(parents=True)
    Project(deep).activate("TCK-001", ticket_with(
        {"SECOPS_APPROVED": required()}, {"SECOPS_APPROVED": "pending"}))

    reason = commit_gate.blocking_reason(deep)

    assert len(reason) <= commit_gate.MAX_REASON_CHARACTERS
    assert "SECOPS_APPROVED required — run /secops" in reason
    assert "To clear:" in reason
    assert "TCK-001" in reason
    assert reason.endswith(commit_gate.USER_DECISION)


@pytest.mark.parametrize("missing", ["ledger", "ticket"])
def test_missing_ledger_and_missing_ticket_reasons_fit_under_a_very_long_root_path(
    commit_gate, tmp_path, missing
):
    deep = tmp_path.joinpath(*["d" * 200] * 10)
    deep.mkdir(parents=True)
    project = Project(deep)
    project.set_pointer({"ticket": "TCK-001"})
    if missing == "ticket":
        project.set_ledger({})

    reason = commit_gate.blocking_reason(deep)

    assert len(reason) <= commit_gate.MAX_REASON_CHARACTERS
    assert reason.endswith(commit_gate.USER_DECISION)


def test_a_reason_within_the_cap_is_returned_unchanged(commit_gate, blocked_project):
    untruncated = commit_gate.check(blocked_project.root)

    assert commit_gate.blocking_reason(blocked_project.root) == untruncated
    assert str(blocked_project.ledger_path) in untruncated
    assert str(blocked_project.pointer_path) in untruncated


def test_the_ledger_root_is_the_git_top_level_of_the_session_directory(
    commit_gate, tmp_path
):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    nested = tmp_path / "a" / "b"
    nested.mkdir(parents=True)

    assert commit_gate.ledger_root(str(nested)).resolve() == tmp_path.resolve()


def test_the_ledger_root_falls_back_to_the_directory_outside_a_repository(
    commit_gate, tmp_path
):
    assert commit_gate.ledger_root(str(tmp_path)) == tmp_path


def test_the_ledger_root_falls_back_to_the_directory_when_it_does_not_exist(
    commit_gate, tmp_path
):
    missing = tmp_path / "gone"

    assert commit_gate.ledger_root(str(missing)) == missing


def test_the_repository_lookup_is_bounded_by_a_timeout(commit_gate, monkeypatch, tmp_path):
    seen = {}

    def fake_run(arguments, **kwargs):
        seen.update(kwargs)
        return subprocess.CompletedProcess(arguments, 0, stdout=str(tmp_path) + "\n")

    monkeypatch.setattr(commit_gate.subprocess, "run", fake_run)

    commit_gate.ledger_root(str(tmp_path))

    assert seen["timeout"] == 2
    assert seen["cwd"] == str(tmp_path)


def test_a_repository_lookup_that_times_out_falls_back_to_the_directory(
    commit_gate, monkeypatch, tmp_path
):
    def time_out(arguments, **kwargs):
        raise subprocess.TimeoutExpired(arguments, kwargs["timeout"])

    monkeypatch.setattr(commit_gate.subprocess, "run", time_out)

    assert commit_gate.ledger_root(str(tmp_path)) == tmp_path


def run_hook(payload, cwd=None, raw=None):
    stdin = raw if raw is not None else json.dumps(payload).encode()
    return subprocess.run(
        [sys.executable, str(COMMIT_GATE_PATH)],
        input=stdin, capture_output=True, cwd=cwd, timeout=20,
    )


def bash_payload(command, cwd):
    return {
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": command},
        "cwd": str(cwd),
    }


@pytest.fixture
def blocked_repository(blocked_project):
    subprocess.run(["git", "init", "-q", str(blocked_project.root)], check=True)
    return blocked_project


def test_the_hook_prints_a_deny_decision_for_a_guarded_command_on_a_blocked_ticket(
    blocked_repository
):
    result = run_hook(bash_payload("git commit -m test", blocked_repository.root))

    decision = json.loads(result.stdout)["hookSpecificOutput"]
    assert result.returncode == 0
    assert decision["hookEventName"] == "PreToolUse"
    assert decision["permissionDecision"] == "deny"
    assert "SECOPS_APPROVED required — run /secops" in decision["permissionDecisionReason"]
    assert result.stderr == b""


def test_the_hook_locates_the_ledger_from_a_subdirectory_of_the_session(blocked_repository):
    nested = blocked_repository.root / "src" / "deep"
    nested.mkdir(parents=True)

    result = run_hook(bash_payload("git push", nested))

    assert json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_the_hook_ignores_where_the_command_says_it_is_running(blocked_repository, tmp_path_factory):
    elsewhere = tmp_path_factory.mktemp("elsewhere")

    result = run_hook(bash_payload(f"git -C {elsewhere} commit -m x", blocked_repository.root))

    assert json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_the_hook_is_silent_once_the_gate_is_passed(blocked_repository):
    ledger = json.loads(blocked_repository.ledger_path.read_text())
    ledger["TCK-001"]["gates"]["SECOPS_APPROVED"]["state"] = "passed"
    blocked_repository.set_ledger(ledger)

    result = run_hook(bash_payload("git commit -m test", blocked_repository.root))

    assert (result.returncode, result.stdout, result.stderr) == (0, b"", b"")


def test_the_hook_is_silent_for_an_unguarded_command_even_with_a_malformed_ledger(
    blocked_repository
):
    blocked_repository.ledger_path.write_bytes(b"{broken")

    result = run_hook(bash_payload("git status", blocked_repository.root))

    assert (result.returncode, result.stdout, result.stderr) == (0, b"", b"")


def test_the_hook_denies_a_guarded_command_when_the_ledger_is_malformed(blocked_repository):
    blocked_repository.ledger_path.write_bytes(b"{broken")

    result = run_hook(bash_payload("gh pr create --fill", blocked_repository.root))

    decision = json.loads(result.stdout)["hookSpecificOutput"]
    assert decision["permissionDecision"] == "deny"
    assert str(blocked_repository.ledger_path) in decision["permissionDecisionReason"]


def test_the_hook_never_returns_allow(blocked_repository):
    ledger = json.loads(blocked_repository.ledger_path.read_text())
    ledger["TCK-001"]["gates"]["SECOPS_APPROVED"]["state"] = "passed"
    blocked_repository.set_ledger(ledger)

    result = run_hook(bash_payload("git commit -m test", blocked_repository.root))

    assert b"allow" not in result.stdout


def test_the_hook_decodes_invalid_utf8_in_the_payload_without_failing(blocked_repository):
    payload = json.dumps(bash_payload("git commit -m x", blocked_repository.root)).encode()
    payload = payload.replace(b"-m x", b"-m \xff")

    result = run_hook(None, raw=payload)

    assert json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"


@pytest.mark.parametrize(
    "raw",
    [
        b"",
        b"not json",
        b"[]",
        b"\"text\"",
        b"[" * 100000,
        json.dumps({"tool_name": "Write", "tool_input": {"command": "git commit"}}).encode(),
        json.dumps({"tool_name": "Bash", "tool_input": {}}).encode(),
        json.dumps({"tool_name": "Bash", "tool_input": {"command": 5}}).encode(),
        json.dumps({"tool_name": "Bash", "tool_input": "git commit"}).encode(),
        json.dumps({"tool_name": "Bash"}).encode(),
    ],
)
def test_an_unusable_payload_prints_one_stderr_line_and_exits_non_blocking(raw, tmp_path):
    result = run_hook(None, cwd=tmp_path, raw=raw)

    assert result.returncode == 1
    assert result.stdout == b""
    assert len(result.stderr.decode().strip().splitlines()) == 1


def test_an_unexpected_exception_prints_one_stderr_line_and_exits_non_blocking(
    commit_gate, monkeypatch, capsys
):
    def explode(command):
        raise RuntimeError("boom")

    monkeypatch.setattr(commit_gate, "is_guarded_command", explode)
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": "git commit"}}).encode()
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(payload)))

    status = commit_gate.main()

    captured = capsys.readouterr()
    assert status == 1
    assert captured.out == ""
    assert len(captured.err.strip().splitlines()) == 1


@pytest.fixture
def demo_project(project):
    demo_ledger = COMMIT_GATE_PATH.parents[2] / "examples" / "demo" / ".workflow-state.json"
    project.ledger_path.write_bytes(demo_ledger.read_bytes())
    return project


def test_the_demo_ticket_with_security_review_pending_blocks(commit_gate, demo_project):
    demo_project.set_pointer({"ticket": "ADT-130"})

    reason = commit_gate.blocking_reason(demo_project.root)

    assert "SECOPS_APPROVED required — run /secops" in reason
    assert "ARCH_APPROVED" not in reason


def test_every_demo_ticket_requires_the_gates_its_preset_always_requires():
    import yaml

    demo = COMMIT_GATE_PATH.parents[2] / "examples" / "demo"
    workflow = yaml.safe_load((demo / ".aidevteam" / "workflow.yaml").read_text(encoding="utf-8"))
    always_required = set(workflow["presets"][workflow["preset"]]["always_required"])
    ledger = json.loads((demo / ".workflow-state.json").read_text(encoding="utf-8"))

    for ticket_id, ticket in ledger.items():
        assert always_required <= set(ticket["required_gates"]), ticket_id


@pytest.mark.parametrize("ticket", ["ADT-118", "ADT-124"])
def test_the_demo_tickets_past_their_pre_implementation_gates_allow(
    commit_gate, demo_project, ticket
):
    demo_project.set_pointer({"ticket": ticket})

    assert commit_gate.blocking_reason(demo_project.root) is None


def test_the_hook_falls_back_to_the_process_directory_when_the_payload_has_no_cwd(
    blocked_repository
):
    payload = bash_payload("git commit -m x", blocked_repository.root)
    del payload["cwd"]

    result = run_hook(payload, cwd=blocked_repository.root)

    assert json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"


@pytest.mark.parametrize(
    "command, expected",
    [
        ("git -C ';' commit", [["git", "-C", ";", "commit"]]),
        ("echo '&&' x || ls", [["echo", "&&", "x"], ["ls"]]),
        ("echo \"|\" x | ls", [["echo", "|", "x"], ["ls"]]),
        ("echo a; echo b", [["echo", "a"], ["echo", "b"]]),
        ("echo a\\;b", [["echo", "a;b"]]),
    ],
)
def test_a_quoted_or_escaped_separator_is_an_argument_and_an_unquoted_one_splits(
    commit_gate, command, expected
):
    assert commit_gate.command_segments(command) == expected


@pytest.mark.parametrize(
    "command, expected",
    [
        ("echo a;>/dev/null git commit", [["echo", "a"], ["git", "commit"]]),
        ("cd x&&>/dev/null git push", [["cd", "x"], ["git", "push"]]),
        ("(>/dev/null git commit)", [[], ["git", "commit"], []]),
        ("true||>/dev/null git push", [["true"], ["git", "push"]]),
        ("echo x|>o git push", [["echo", "x"], ["git", "push"]]),
        ("echo x|&>o git push", [["echo", "x"], ["git", "push"]]),
        ("echo a;;>f ls", [["echo", "a"], [], ["ls"]]),
        ("ls 2>&1|git push", [["ls"], ["git", "push"]]),
        ("echo a&&2>&1 git push", [["echo", "a"], ["git", "push"]]),
    ],
)
def test_a_separator_written_against_a_redirection_is_split_into_both_operators(
    commit_gate, command, expected
):
    segments = commit_gate.command_segments(command)

    assert [segment for segment in segments if segment] == [e for e in expected if e]


WRAPPER_PREFIX_WORDS = {
    "env -S ''": ["env", "-S", ""],
    "sudo": ["sudo"],
    "env -S 'sudo '": ["env", "-S", "sudo "],
    "nice -n 1": ["nice", "-n", "1"],
    "timeout 1": ["timeout", "1"],
}


@pytest.mark.parametrize("prefix", sorted(WRAPPER_PREFIX_WORDS))
def test_program_words_cost_does_not_grow_quadratically_with_repeated_wrapper_prefixes(
    commit_gate, prefix
):
    unit = WRAPPER_PREFIX_WORDS[prefix]
    large_count = 20_000
    small_command = unit * (large_count // 32) + ["git", "push"]
    large_command = unit * large_count + ["git", "push"]
    best = {}
    for name, words in (("small", small_command), ("large", large_command)):
        gc.disable()
        try:
            runs = []
            for _ in range(TIMING_RUNS):
                start = time.perf_counter()
                commit_gate.program_words(words)
                runs.append(time.perf_counter() - start)
        finally:
            gc.enable()
        best[name] = max(min(runs), TIMING_FLOOR_SECONDS)

    assert best["large"] / best["small"] < 80


@pytest.mark.parametrize(
    "repeated", [">x ", "2>&1 ", "sudo ", "nice -n 1 ", "timeout 1 ", "env -S 'sudo ' "]
)
def test_the_whole_hook_cost_below_the_cap_does_not_grow_quadratically_with_repeated_prefixes(
    commit_gate, repeated
):
    small_command, large_command = repeated_commands_within_the_cap(
        commit_gate, repeated, suffix="git push"
    )
    assert len(large_command) <= commit_gate.MAX_TOKENISED_COMMAND_CHARACTERS

    small = fastest_seconds(commit_gate, small_command)
    large = fastest_seconds(commit_gate, large_command)

    assert large / small < 40


def long_value_options(wrapper, commit_gate):
    options = commit_gate.WRAPPER_OPTIONS_WITH_VALUE[wrapper]
    return sorted(option for option in options if option.startswith("--"))


def test_every_long_value_option_of_a_wrapper_is_known_to_the_prefix_table(commit_gate):
    for wrapper in commit_gate.WRAPPER_OPTIONS_WITH_VALUE:
        for option in long_value_options(wrapper, commit_gate):
            assert option in commit_gate.WRAPPER_LONG_OPTIONS[wrapper], (wrapper, option)


def test_every_long_value_option_can_be_abbreviated_to_its_shortest_unique_prefix(commit_gate):
    for wrapper, known in commit_gate.WRAPPER_LONG_OPTIONS.items():
        for option in long_value_options(wrapper, commit_gate):
            unique_prefix = next(
                option[:length]
                for length in range(3, len(option) + 1)
                if sum(candidate.startswith(option[:length]) for candidate in known) == 1
                or option[:length] == option
            )
            assert commit_gate.canonical_long_option(wrapper, unique_prefix) == option, (
                wrapper, option, unique_prefix)


def test_a_command_above_the_size_cap_is_not_tokenised_and_is_checked_by_word_order(
    commit_gate, monkeypatch
):
    def forbidden(*_args, **_kwargs):
        raise AssertionError("must not run")

    monkeypatch.setattr(commit_gate, "command_segments", forbidden)
    monkeypatch.setattr(commit_gate, "joined_command_segments", forbidden)
    padding = "a " * commit_gate.MAX_TOKENISED_COMMAND_CHARACTERS

    assert commit_gate.is_guarded_command("echo " + padding + "git commit")
    assert commit_gate.is_guarded_command("echo 'git push' " + padding)
    assert not commit_gate.is_guarded_command("echo " + padding + "git status")
    assert not commit_gate.is_guarded_command("echo " + padding + "commit git")


def test_a_command_at_the_size_cap_is_still_tokenised(commit_gate):
    prefix = "echo 'git commit' "
    filler = "x" * (commit_gate.MAX_TOKENISED_COMMAND_CHARACTERS - len(prefix))

    assert not commit_gate.is_guarded_command(prefix + filler)
    assert commit_gate.is_guarded_command(prefix + filler + "x")


LONG_TOKEN_BUILDERS = {
    "unterminated": lambda characters: "git push '🚀" + "a " * (characters // 2),
    "balanced": lambda characters: "git commit -m \"🚀" + "a" * characters + "\"",
}


@pytest.mark.parametrize("shape", sorted(LONG_TOKEN_BUILDERS))
def test_the_worst_single_token_just_under_the_cap_costs_a_bounded_multiple_of_a_many_token_command(
    commit_gate, shape
):
    cap = commit_gate.MAX_TOKENISED_COMMAND_CHARACTERS
    long_token = LONG_TOKEN_BUILDERS[shape](cap - 20)
    many_tokens = "echo " + "a " * ((cap - 20) // 2) + "git status"
    assert len(long_token) <= cap and len(many_tokens) <= cap
    commit_gate.joined_command_segments(many_tokens)
    if shape == "unterminated":
        assert_cannot_be_tokenised(commit_gate, long_token)
    else:
        commit_gate.joined_command_segments(long_token)

    ratio = fastest_seconds(commit_gate, long_token) / fastest_seconds(commit_gate, many_tokens)

    assert ratio < 2.5


ABOVE_CAP_SHAPES = {
    "unterminated long token": lambda characters: "echo '" + "git a " * (characters // 6),
    "balanced long token": lambda characters: 'echo "' + "git a " * (characters // 6) + '"',
    "repeated git": lambda characters: "git a " * (characters // 6) + "'",
    "repeated gh": lambda characters: "gh pr x " * (characters // 8) + "'",
}


@pytest.mark.parametrize("shape", sorted(ABOVE_CAP_SHAPES))
def test_the_word_order_rule_costs_time_linear_in_the_length_of_a_command_above_the_cap(
    commit_gate, monkeypatch, shape
):
    def forbidden(*_args, **_kwargs):
        raise AssertionError("must not run")

    monkeypatch.setattr(commit_gate, "joined_command_segments", forbidden)
    build = ABOVE_CAP_SHAPES[shape]
    small_command = build(1_000_000)
    large_command = build(8_000_000)
    assert len(small_command) > commit_gate.MAX_TOKENISED_COMMAND_CHARACTERS
    assert not commit_gate.is_guarded_command(small_command)

    small = fastest_seconds(commit_gate, small_command)
    large = fastest_seconds(commit_gate, large_command)

    assert large / small < 20
