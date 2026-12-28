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


def test_uninstall_removes_what_the_installer_wrote(checkout: Path, home: Path) -> None:
    assert run(checkout, home, "--scope=user").returncode == 0
    instructions = home / ".claude" / "CLAUDE.md"
    assert instructions.exists()

    result = run(checkout, home, "--scope=user", "--uninstall")

    assert result.returncode == 0, result.stderr
    assert not instructions.exists()
    assert backups(instructions) == []
    assert not any((home / ".claude" / folder).exists() for folder in CONTENT)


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
    (home / ".claude").symlink_to(dotfiles)

    result = run(checkout, home, "--scope=user")

    assert result.returncode == 0, result.stderr
    assert (dotfiles / "skills" / "kept.md").exists()


def test_linked_content_is_unlinked_and_its_source_stays(checkout: Path, home: Path) -> None:
    assert run(checkout, home, "--scope=user", "--link").returncode == 0
    assert (home / ".claude" / "skills").is_symlink()

    assert run(checkout, home, "--scope=user", "--uninstall").returncode == 0

    assert not (home / ".claude" / "skills").exists()
    assert (checkout / "claude" / "skills" / "kept.md").exists()
