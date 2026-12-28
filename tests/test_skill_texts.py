"""Statements in the skills that were wrong once and must not come back."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "claude" / "skills"
COMMANDS = ROOT / "claude" / "commands"
JAVA = SKILLS / "development" / "languages" / "java"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def on_one_line(path: Path) -> str:
    return " ".join(read(path).split())


@pytest.mark.parametrize(
    "file",
    [SKILLS / "operations/secops/secops-engineer/SKILL.md", COMMANDS / "secops.md", COMMANDS / "soren.md"],
    ids=lambda path: path.name + " of " + path.parent.name,
)
def test_a_security_review_is_required_by_its_triggers(file: Path) -> None:
    text = on_one_line(file)
    assert not re.search(r"mandatory\W+(?:approval gate\W+)?for all features", text, re.I)
    assert "however small the change, and always in the `regulated` preset" in text


@pytest.mark.parametrize("skill", ["frontend/react/frontend-developer", "backend/java/backend-developer"])
def test_a_developer_hands_over_to_the_reviewer_where_the_track_asks_for_it(skill: str) -> None:
    assert ("then hand to `/rev` where `CODE_REVIEWED` is required, and review the change yourself on the tracks that end "
            "there (`floor_min`, `floor`).") in on_one_line(SKILLS / "development" / skill / "SKILL.md")


@pytest.mark.parametrize("skill", ["quality/review/reviewer", "quality/testing/e2e-tester"])
def test_a_role_stops_at_a_required_gate_that_is_not_passed(skill: str) -> None:
    gate_check = on_one_line(SKILLS / skill / "SKILL.md").split("## Gate Check (workflow)")[1].split(" ## ")[0]
    assert "STOP, name the gate and hand to its owner" in gate_check


def test_a_test_plan_has_a_home_without_a_wiki() -> None:
    section = read(SKILLS / "quality/testing/tester/SKILL.md").split("### Writing Test Plans")[1].split("###")[0]
    assert "In files" in section.split("```")[0]


def test_an_audit_report_carries_the_ticket_in_its_name() -> None:
    text = read(SKILLS / "quality/verify/SKILL.md")
    assert "audit-report-YYYY-MM-DD-[ticket]-[checkpoint].md" in text
    assert "audit-report-2026-03-25-TCK-001-proposal.md" in text


def test_the_outcome_of_qa_has_a_place_in_every_ledger() -> None:
    text = on_one_line(SKILLS / "workflow-engine/references/ledger.md")
    assert "`qa: {outcome} by {by} at {at}: {evidence}`" in text


def test_searches_use_character_classes_every_grep_knows() -> None:
    text = read(SKILLS / "quality/verify/references/checkpoint-3-implementation.md")
    assert [line for line in text.splitlines() if line.startswith("grep") and r"\s" in line] == []


def test_the_private_range_of_ipv6_is_denied_whole() -> None:
    text = read(JAVA / "SKILL.md")
    assert "`fc00::/7`" in text
    assert "fd00::/8" not in text


def test_a_version_stands_in_the_catalog_or_the_properties_only() -> None:
    text = read(JAVA / "references" / "build-and-quality-gates.md")
    assert re.findall(r"<version>\d[^<]*</version>", text) == []
    libraries = text.split("[libraries]")[1].split("[plugins]")[0]
    assert re.findall(r'version = "\d[^"]*"', libraries) == []
    used = set(re.findall(r"\$\{([a-z0-9.-]+\.version)\}", text))
    assert {name for name in used if f"<{name}>" not in text} == set()


def test_the_architecture_reference_is_routed_by_what_it_holds() -> None:
    architect = SKILLS / "architecture" / "solution-architect"
    router = next(line for line in read(architect / "SKILL.md").splitlines() if "`references/data-and-storage.md`" in line)
    title = read(architect / "references" / "data-and-storage.md").splitlines()[0]
    for topic in ["AI/ML", "cloud", "templates", "checklists"]:
        assert topic.lower() in router.lower()
        assert topic.lower() in title.lower()


def test_a_dockerfile_is_not_shown_as_a_shell_script() -> None:
    text = read(SKILLS / "operations/secops/secops-engineer/references/supply-chain-and-scanning.md")
    shell_blocks = re.findall(r"```bash\n(.*?)```", text, re.S)
    assert [block for block in shell_blocks if re.search(r"^FROM ", block, re.M)] == []


def test_a_third_party_action_is_pinned_to_a_commit() -> None:
    text = read(SKILLS / "operations/secops/secops-engineer/references/supply-chain-and-scanning.md")
    actions = [action for action in re.findall(r"uses: (\S+)", text) if not action.startswith(("actions/", "github/"))]
    assert len(actions) == 7
    assert [action for action in actions if not re.search(r"@[0-9a-f]{40}$", action)] == []


@pytest.mark.parametrize("file", ["claude/workflow/workflow.yaml", "examples/demo/.aidevteam/workflow.yaml"])
def test_the_heading_of_the_backends_names_all_four(file: str) -> None:
    text = read(ROOT / file)
    heading = text[: text.index("\ntickets:")].splitlines()[-1].lower()
    assert all(word in heading for word in ["tickets", "knowledge base", "memory", "design"])


def test_the_comparison_table_names_its_first_column() -> None:
    assert "\n| Aspect | One mega-prompt | **AI Dev Team** |\n" in read(ROOT / "README.md")
