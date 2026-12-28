"""install.sh keeps what a person wrote and never deletes through a link into a checkout."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HEADER = "# AI Dev Team — agent & workflow instructions\n"
CONTENT = ["skills", "commands", "templates", "workflow"]


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    copy = tmp_path / "checkout"
    copy.mkdir()
    shutil.copy2(ROOT / "install.sh", copy / "install.sh")
    for folder in CONTENT:
        (copy / "claude" / folder).mkdir(parents=True)
        (copy / "claude" / folder / "kept.md").write_text("content\n", encoding="utf-8")
    (copy / "claude" / "workflow" / "workflow.yaml").write_text("preset: solo  # active\n", encoding="utf-8")
    return copy


@pytest.fixture
def home(tmp_path: Path) -> Path:
    folder = tmp_path / "home"
    folder.mkdir()
    return folder


def run(checkout: Path, home: Path, *arguments: str) -> subprocess.CompletedProcess:
    project = home / "project"
    project.mkdir(exist_ok=True)
    return subprocess.run(
        ["bash", str(checkout / "install.sh"), "--yes", *arguments],
        cwd=project,
        env={**os.environ, "HOME": str(home)},
        capture_output=True,
        text=True,
    )


def backups(path: Path) -> list[str]:
    return [backup.read_text(encoding="utf-8") for backup in sorted(path.parent.glob(path.name + ".bak-*"))]


def files_below(folder: Path) -> list[str]:
    return sorted(str(path.relative_to(folder)) for path in folder.rglob("*") if path.is_file() or path.is_symlink())


def anywhere_below(folder: Path, text: str) -> bool:
    return any(text in path.read_text(encoding="utf-8") for path in folder.rglob("*") if path.is_file())


@pytest.mark.parametrize("scope", ["user", "project"])
@pytest.mark.parametrize("preset", ["solo", "regulated"])
def test_uninstall_removes_what_the_installer_wrote(checkout: Path, home: Path, scope: str, preset: str) -> None:
    assert run(checkout, home, f"--scope={scope}", "--editors=all", f"--preset={preset}").returncode == 0
    assert (home / (".claude" if scope == "user" else "project") / "CLAUDE.md").exists()

    result = run(checkout, home, f"--scope={scope}", "--uninstall")

    assert result.returncode == 0, result.stderr
    assert files_below(home) == []


@pytest.mark.parametrize("scope", ["user", "project"])
def test_installing_a_newer_version_leaves_no_copy_of_the_older_one(checkout: Path, home: Path, scope: str) -> None:
    assert run(checkout, home, f"--scope={scope}", "--editors=all").returncode == 0
    (checkout / "claude" / "skills" / "kept.md").write_text("newer\n", encoding="utf-8")
    (checkout / "claude" / "commands" / "kept.md").rename(checkout / "claude" / "commands" / "renamed.md")
    (checkout / "claude" / "workflow" / "workflow.yaml").write_text("preset: solo  # newer\n", encoding="utf-8")

    result = run(checkout, home, f"--scope={scope}", "--editors=all", "--preset=small-team")

    assert result.returncode == 0, result.stderr
    assert not any(".bak-" in name for name in files_below(home))
    content = home / ("" if scope == "user" else "project") / ".claude"
    assert (content / "skills" / "kept.md").read_text(encoding="utf-8") == "newer\n"
    assert files_below(content / "commands") == ["renamed.md"]


@pytest.mark.parametrize("last_step", [["--uninstall"], ["--editors=all"], ["--editors=all", "--link"]])
def test_skills_and_commands_of_ones_own_survive(checkout: Path, home: Path, tmp_path: Path, last_step: list[str]) -> None:
    content = home / ".claude"
    shared = tmp_path / "shared"
    shared.mkdir()
    (shared / "SKILL.md").write_text("shared skill\n", encoding="utf-8")
    (content / "skills" / "my-skill").mkdir(parents=True)
    (content / "skills" / "my-skill" / "SKILL.md").write_text("my own skill\n", encoding="utf-8")
    (content / "skills" / "linked").symlink_to(shared)
    (content / "commands").mkdir()
    (content / "commands" / "my.md").write_text("my own command\n", encoding="utf-8")

    assert run(checkout, home, "--scope=user").returncode == 0
    assert (content / "skills" / "my-skill" / "SKILL.md").exists()
    assert (content / "skills" / "linked").is_symlink()
    result = run(checkout, home, "--scope=user", *last_step)

    assert result.returncode == 0, result.stderr
    assert anywhere_below(home, "my own skill")
    assert anywhere_below(home, "my own command")
    assert files_below(shared) == ["SKILL.md"]
    if "--link" not in last_step:
        assert (content / "commands" / "my.md").exists()
        assert not any(".bak-" in name for name in files_below(home))


@pytest.mark.parametrize("last_step", [["--uninstall"], ["--editors=all"]])
def test_a_file_a_person_changed_is_copied_before_it_goes(checkout: Path, home: Path, last_step: list[str]) -> None:
    assert run(checkout, home, "--scope=project", "--editors=all").returncode == 0
    project = home / "project"
    changed = [
        ".claude/skills/kept.md",
        ".aidevteam/workflow.yaml",
        ".cursor/rules/ai-dev-team.mdc",
        ".kiro/steering/ai-dev-team.md",
        ".github/copilot-instructions.md",
        ".mcp.json.example",
        "AGENTS.md",
        "CLAUDE.md",
    ]
    for name in changed:
        with (project / name).open("a", encoding="utf-8") as file:
            file.write(f"changed in {name}\n")

    result = run(checkout, home, "--scope=project", *last_step)

    assert result.returncode == 0, result.stderr
    assert [name for name in changed if not anywhere_below(project, f"changed in {name}\n")] == []
    assert [name for name in changed if (project / name).exists() and "changed in" in (project / name).read_text(encoding="utf-8")] == []


def test_a_copy_never_lands_where_a_skill_would_be_loaded_from(checkout: Path, home: Path) -> None:
    assert run(checkout, home, "--scope=user").returncode == 0
    (home / ".claude" / "skills" / "kept.md").write_text("changed\n", encoding="utf-8")

    assert run(checkout, home, "--scope=user").returncode == 0

    assert files_below(home / ".claude" / "skills") == ["kept.md"]
    assert anywhere_below(home, "changed\n")


def test_a_link_with_the_name_of_a_framework_file_is_not_written_through(checkout: Path, home: Path, tmp_path: Path) -> None:
    notes = tmp_path / "notes.md"
    notes.write_text("my notes\n", encoding="utf-8")
    link = home / ".claude" / "skills" / "kept.md"
    link.parent.mkdir(parents=True)
    link.symlink_to(notes)

    result = run(checkout, home, "--scope=user")

    assert result.returncode == 0, result.stderr
    assert notes.read_text(encoding="utf-8") == "my notes\n"
    assert link.read_text(encoding="utf-8") == "content\n"
    assert [path.name for path in home.rglob("ai-dev-team.bak-*/skills/*") if path.is_symlink()] == ["kept.md"]


@pytest.mark.parametrize("target_exists", [True, False])
def test_a_content_folder_linked_to_ones_own_stays_linked_or_is_kept(checkout: Path, home: Path, tmp_path: Path, target_exists: bool) -> None:
    own = tmp_path / "dotfiles" / "skills"
    if target_exists:
        (own / "mine").mkdir(parents=True)
        (own / "mine" / "SKILL.md").write_text("mine\n", encoding="utf-8")
    link = home / ".claude" / "skills"
    link.parent.mkdir()
    link.symlink_to(own)

    assert run(checkout, home, "--scope=user", "--uninstall").returncode == 0
    assert link.is_symlink() and link.readlink() == own

    assert run(checkout, home, "--scope=user").returncode == 0
    assert (link / "kept.md").exists() and not link.is_symlink()
    assert [path.readlink() for path in link.parent.glob("skills.bak-*")] == [own]
    assert not (own / "kept.md").exists()


def test_a_link_made_by_the_installer_goes_when_its_checkout_is_gone(checkout: Path, home: Path, tmp_path: Path) -> None:
    other = tmp_path / "other"
    shutil.copytree(checkout, other)
    assert run(other, home, "--scope=user", "--link").returncode == 0
    shutil.rmtree(other)

    assert run(checkout, home, "--scope=user", "--uninstall").returncode == 0

    assert files_below(home) == []


def test_a_link_into_a_checkout_without_a_record_goes_without_a_copy(checkout: Path, home: Path) -> None:
    (home / ".claude").mkdir()
    for folder in CONTENT:
        (home / ".claude" / folder).symlink_to(checkout / "claude" / folder)

    assert run(checkout, home, "--scope=user", "--uninstall").returncode == 0

    assert files_below(home) == []
    assert (checkout / "claude" / "skills" / "kept.md").exists()


def test_linking_keeps_ones_own_files_where_it_says(checkout: Path, home: Path, tmp_path: Path) -> None:
    shared = home / "shared"
    shared.mkdir()
    (shared / "SKILL.md").write_text("shared skill\n", encoding="utf-8")
    skills = home / ".claude" / "skills"
    skills.mkdir(parents=True)
    (skills / "relative").symlink_to("../../shared")
    assert run(checkout, home, "--scope=user").returncode == 0
    (skills / "kept.md").write_text("changed\n", encoding="utf-8")

    result = run(checkout, home, "--scope=user", "--link")

    assert result.returncode == 0, result.stderr
    assert skills.is_symlink() and skills.resolve() == checkout / "claude" / "skills"
    (moved,) = skills.parent.glob("skills.bak-*")
    assert str(moved) in result.stdout
    assert (moved / "relative" / "SKILL.md").read_text(encoding="utf-8") == "shared skill\n"
    assert not (checkout / "claude" / "skills" / "skills").exists()
    assert anywhere_below(home, "changed\n")


@pytest.mark.parametrize("scope", ["user", "project"])
def test_uninstall_leaves_an_example_of_the_project_alone(checkout: Path, home: Path, scope: str) -> None:
    example = home / "project" / ".mcp.json.example"
    example.parent.mkdir()
    example.write_text('{"mcpServers": {}}\n', encoding="utf-8")

    assert run(checkout, home, f"--scope={scope}", "--uninstall").returncode == 0

    assert files_below(home) == ["project/.mcp.json.example"]
    assert example.read_text(encoding="utf-8") == '{"mcpServers": {}}\n'


def test_uninstall_for_the_user_leaves_what_a_project_installed(checkout: Path, home: Path) -> None:
    assert run(checkout, home, "--scope=project", "--editors=all").returncode == 0
    before = files_below(home / "project")
    assert run(checkout, home, "--scope=user").returncode == 0

    assert run(checkout, home, "--scope=user", "--uninstall").returncode == 0

    assert files_below(home) == [f"project/{name}" for name in before]


def test_a_changed_file_is_copied_however_long_the_record_has_grown(checkout: Path, home: Path) -> None:
    assert run(checkout, home, "--scope=user").returncode == 0
    with (home / ".claude" / ".ai-dev-team-written").open("a", encoding="utf-8") as record:
        record.writelines(f"{number} 1 skills/{'x' * 60}/{number}.md\n" for number in range(4000))
    (home / ".claude" / "skills" / "kept.md").write_text("changed\n", encoding="utf-8")

    result = run(checkout, home, "--scope=user")

    assert result.returncode == 0, result.stderr
    assert anywhere_below(home, "changed\n")


def test_the_record_of_written_files_names_no_place_on_the_machine(checkout: Path, home: Path) -> None:
    assert run(checkout, home, "--scope=project", "--editors=all").returncode == 0

    record = (home / "project" / ".claude" / ".ai-dev-team-written").read_text(encoding="utf-8")

    assert "skills/kept.md" in record
    assert str(home) not in record


def test_uninstall_from_a_project_leaves_the_instructions_of_the_user(checkout: Path, home: Path) -> None:
    assert run(checkout, home, "--scope=user").returncode == 0

    assert run(checkout, home, "--scope=project", "--uninstall").returncode == 0

    assert (home / ".claude" / "CLAUDE.md").exists()


def test_a_dry_run_changes_nothing_and_does_not_claim_a_copy(checkout: Path, home: Path) -> None:
    assert run(checkout, home, "--scope=user").returncode == 0
    instructions = home / ".claude" / "CLAUDE.md"
    instructions.write_text(HEADER + "\nMy own rule.\n", encoding="utf-8")
    skill = home / ".claude" / "skills" / "kept.md"
    skill.write_text("changed\n", encoding="utf-8")
    before = files_below(home)

    for arguments in [[], ["--uninstall"]]:
        result = run(checkout, home, "--scope=user", "--dry-run", *arguments)
        assert result.returncode == 0, result.stderr
        assert "a copy is in" not in result.stdout
        assert "a copy would be kept in" in result.stdout

    assert files_below(home) == before
    assert skill.read_text(encoding="utf-8") == "changed\n"
    assert instructions.read_text(encoding="utf-8") == HEADER + "\nMy own rule.\n"


def test_linked_instructions_are_replaced_and_what_they_point_to_stays(checkout: Path, home: Path, tmp_path: Path) -> None:
    notes = tmp_path / "notes.md"
    notes.write_text("my notes\n", encoding="utf-8")
    instructions = home / ".claude" / "CLAUDE.md"
    instructions.parent.mkdir()
    instructions.symlink_to(notes)

    assert run(checkout, home, "--scope=user").returncode == 0

    assert notes.read_text(encoding="utf-8") == "my notes\n"
    assert not instructions.is_symlink()
    assert instructions.read_text(encoding="utf-8").startswith(HEADER)


def test_a_content_folder_that_is_a_broken_link_is_named(checkout: Path, home: Path, tmp_path: Path) -> None:
    (home / ".claude").symlink_to(tmp_path / "gone")

    result = run(checkout, home, "--scope=user")

    assert result.returncode != 0
    assert "is a link to a folder that does not exist" in result.stderr


def test_uninstall_leaves_instructions_that_are_not_ours(checkout: Path, home: Path) -> None:
    instructions = home / ".claude" / "CLAUDE.md"
    instructions.parent.mkdir()
    instructions.write_text("# My own rules\n", encoding="utf-8")

    result = run(checkout, home, "--scope=user", "--uninstall")

    assert result.returncode == 0, result.stderr
    assert instructions.read_text(encoding="utf-8") == "# My own rules\n"


@pytest.mark.parametrize("scope", ["user", "project"])
def test_uninstall_keeps_a_copy_of_instructions_that_a_person_extended(checkout: Path, home: Path, scope: str) -> None:
    instructions = home / (".claude" if scope == "user" else "project") / "CLAUDE.md"
    instructions.parent.mkdir()
    instructions.write_text(HEADER + "\nMy own rule.\n", encoding="utf-8")

    result = run(checkout, home, f"--scope={scope}", "--uninstall")

    assert result.returncode == 0, result.stderr
    assert not instructions.exists()
    assert backups(instructions) == [HEADER + "\nMy own rule.\n"]


@pytest.mark.parametrize("text", [HEADER + "\nMy own rule.\n", "# My own rules\n"])
def test_install_keeps_a_copy_of_the_instructions_it_replaces(checkout: Path, home: Path, text: str) -> None:
    instructions = home / ".claude" / "CLAUDE.md"
    instructions.parent.mkdir()
    instructions.write_text(text, encoding="utf-8")

    assert run(checkout, home, "--scope=user").returncode == 0
    assert run(checkout, home, "--scope=user").returncode == 0

    assert instructions.read_text(encoding="utf-8").startswith(HEADER)
    assert backups(instructions) == [text]


@pytest.mark.parametrize("arguments", [[], ["--uninstall"], ["--link"]])
def test_a_link_into_a_checkout_is_refused_before_anything_is_deleted(checkout: Path, home: Path, arguments: list[str]) -> None:
    (home / ".claude").symlink_to(checkout / "claude")

    result = run(checkout, home, "--scope=user", *arguments)

    assert result.returncode != 0
    assert "is a link to a checkout of the framework" in result.stderr + result.stdout
    assert all((checkout / "claude" / folder / "kept.md").exists() for folder in CONTENT)


def test_a_link_into_another_checkout_is_refused_too(checkout: Path, home: Path, tmp_path: Path) -> None:
    other = tmp_path / "other"
    shutil.copytree(checkout, other)
    (home / ".claude").symlink_to(other / "claude")

    assert run(checkout, home, "--scope=user").returncode != 0
    assert all((other / "claude" / folder / "kept.md").exists() for folder in CONTENT)


def test_a_link_to_a_folder_of_ones_own_is_installed_into(checkout: Path, home: Path, tmp_path: Path) -> None:
    dotfiles = tmp_path / "dotfiles" / "claude"
    dotfiles.mkdir(parents=True)
    (tmp_path / "dotfiles" / "install.sh").write_text("#!/bin/sh\n# My dotfiles; also runs the AI Dev Team installer\n", encoding="utf-8")
    (home / ".claude").symlink_to(dotfiles)

    result = run(checkout, home, "--scope=user")

    assert result.returncode == 0, result.stderr
    assert (dotfiles / "skills" / "kept.md").exists()
    assert run(checkout, home, "--scope=user").returncode == 0


def test_linked_content_is_unlinked_and_its_source_stays(checkout: Path, home: Path) -> None:
    assert run(checkout, home, "--scope=user", "--link").returncode == 0
    assert (home / ".claude" / "skills").is_symlink()

    assert run(checkout, home, "--scope=user", "--uninstall").returncode == 0

    assert not (home / ".claude" / "skills").exists()
    assert (checkout / "claude" / "skills" / "kept.md").exists()
