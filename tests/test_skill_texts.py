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
    assert re.search(r"(?:\*\*Required by a trigger\*\*|[Aa] trigger requires (?:it|the security review)) \(auth, secrets, PII", text)
    assert "however small the change, and always in the `regulated` preset" in text


GATE = r"/arch\b|/jorge\b|/secops\b|/soren\b|/rev\b|architecture (?:approval|review)|approve architecture|security review|code review"
FOR_EVERYTHING = (
    r"\ball features\b|every feature (?:needs|requires|must)|all feature implementations|always required(?! in the `regulated`)|"
    r"\balways\b(?=[^|.;]*\bbefore\b|\W*\|)|every implementation|no exceptions|[(*]mandatory|"
    r"mandatory (?:code|security|architecture|approval|for all)|(?:every|all|any) (?:change|feature)s? (?:must|needs?|requires?)|"
    r"required (?:for|of) (?:every|all)"
)
RIGHT_AS_THEY_ARE = {"claude/workflow/README.md": "**small-team**", "claude/skills/workflow-engine/SKILL.md": "description: "}


def test_no_text_requires_a_gate_with_triggers_from_every_change() -> None:
    files = [*(ROOT / "claude").rglob("*.md"), ROOT / "docs" / "TEAM_WORKFLOW.md", ROOT / "README.md"]
    found = [
        f"{file.relative_to(ROOT)}:{number}: {line.strip()[:120]}"
        for file in files
        for number, line in enumerate(read(file).splitlines(), 1)
        if re.search(GATE, line, re.I) and re.search(FOR_EVERYTHING, line, re.I)
        and not line.lstrip("|- ").startswith(RIGHT_AS_THEY_ARE.get(str(file.relative_to(ROOT)), "\0"))
    ]
    assert found == []


@pytest.mark.parametrize(
    "line",
    [
        "- **Enforce approval gates** — /arch ALWAYS before implementation",
        "| Review code quality | /rev | Always |",
        "| Architecture | /arch | **ALWAYS** — all features need architectural review |",
        "Every change must be reviewed by /secops.",
        "All changes require a security review.",
        "A security review is required for every feature.",
        "- [ ] `/arch` has approved architecture (MANDATORY — no exceptions)",
    ],
)
def test_the_search_for_such_texts_finds_them(line: str) -> None:
    assert re.search(GATE, line, re.I) and re.search(FOR_EVERYTHING, line, re.I)


def test_the_security_review_is_not_denied_to_a_change_without_a_trigger() -> None:
    gate = on_one_line(SKILLS / "operations/secops/secops-engineer/SKILL.md").split("### Security Approval Gate")[1].split("**When**")[0]
    assert "In the other presets a change without a trigger does not need this gate." in gate
    assert gate.count("does not need") == 1


def test_every_rule_pack_named_exists() -> None:
    text = read(SKILLS / "operations/secops/secops-engineer/references/supply-chain-and-scanning.md")
    known = {"p/owasp-top-ten", "p/java", "p/typescript", "p/secrets", "p/supply-chain"}  # answered by semgrep.dev/c/
    assert set(re.findall(r"\bp/[a-z][a-z-]+", text)) <= known


@pytest.mark.parametrize("file", ["claude/workflow/workflow.yaml", "examples/demo/.aidevteam/workflow.yaml"])
def test_a_step_with_a_gate_runs_when_the_gate_is_required(file: str) -> None:
    text = read(ROOT / file)
    comment = " ".join(text[: text.index("\ntracks:")].split("\n\n")[-1].replace("#", " ").split())
    assert "A step that has a gate runs when that gate is required, by its trigger or by the preset." in comment


@pytest.mark.parametrize("skill", ["frontend/react/frontend-developer", "backend/java/backend-developer", "mobile/native/native-mobile-developer"])
def test_a_developer_hands_over_to_the_reviewer_where_the_track_asks_for_it(skill: str) -> None:
    text = on_one_line(SKILLS / "development" / skill / "SKILL.md")
    assert "green, then review the change yourself, and hand to `/rev` where `CODE_REVIEWED` is required." in text


@pytest.mark.parametrize("skill", ["quality/review/reviewer", "quality/testing/e2e-tester"])
def test_a_role_stops_at_a_required_gate_that_is_not_passed(skill: str) -> None:
    gate_check = on_one_line(SKILLS / skill / "SKILL.md").split("## Gate Check (workflow)")[1].split(" ## ")[0]
    assert "STOP, name the gate and hand to its owner" in gate_check


def test_formal_testing_waits_for_the_review_where_a_review_is_required() -> None:
    assert "where `CODE_REVIEWED` is required, refuse to start formal testing until it is set" in on_one_line(SKILLS / "quality/testing/tester/SKILL.md")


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
    used = [line for line in re.findall(r"uses: (.+)", text) if not line.startswith(("actions/", "github/"))]
    assert len(used) == 6
    assert [line for line in used if not re.search(r"@[0-9a-f]{40}  # v\d+\.\d+\.\d+$", line)] == []
    assert re.search(r"image: semgrep/semgrep@sha256:[0-9a-f]{64}  # \d+\.\d+\.\d+\n", text)
    rule = " ".join(text.split("### GitHub Actions Security Workflow Template")[1].split("```yaml")[0].split())
    assert "Pin a third-party action to a commit id and write its release beside it." in rule
    assert "GHSA-69fq-xp46-6x23" in rule
    assert "the commit id does not fix the image" in rule


def test_the_report_of_a_failed_image_scan_is_uploaded() -> None:
    text = read(SKILLS / "operations/secops/secops-engineer/references/supply-chain-and-scanning.md")
    scan, upload = text.split("- name: Scan with Trivy")[1].split("- name: Upload SARIF")
    assert "limit-severities-for-sarif: true" in scan
    assert "if: always()" in upload.split("with:")[0]


@pytest.mark.parametrize("file", ["claude/workflow/workflow.yaml", "examples/demo/.aidevteam/workflow.yaml"])
def test_the_heading_of_the_backends_names_all_four(file: str) -> None:
    text = read(ROOT / file)
    heading = text[: text.index("\ntickets:")].splitlines()[-1].lower()
    assert all(word in heading for word in ["tickets", "knowledge base", "memory", "design"])


def test_the_comparison_table_names_its_first_column() -> None:
    assert "\n| Aspect | One mega-prompt | **AI Dev Team** |\n" in read(ROOT / "README.md")


@pytest.mark.parametrize("language", ["java", "rust", "sql", "typescript"])
def test_a_language_skill_names_its_file_signals_before_the_list_is_cut(language: str) -> None:
    text = read(SKILLS / "development" / "languages" / language / "SKILL.md")
    signal = {"java": ".java", "rust": ".rs", "sql": ".sql", "typescript": ".ts"}[language]
    description = re.search(r'^description: "(.*)"$', text, re.M)
    assert description
    assert re.search(rf"(?<!\w){re.escape(signal)}\b", description.group(1)[:80])


ABOVE = "unless it is `claude/skills` itself"


@pytest.mark.parametrize("file", ["CLAUDE.md", "CONTRIBUTING.md", "README.md", "docs/skill-extension-guide.md"])
def test_every_recipe_for_a_new_skill_names_its_folder_in_the_manifest(file: str) -> None:
    text = on_one_line(ROOT / file)
    assert re.search(r"under `skills` in `claude/\.claude-plugin/plugin\.json`, " + re.escape(ABOVE), text)


def test_the_extension_guide_works_on_files_that_exist_and_its_skills_have_frontmatter() -> None:
    guide = read(ROOT / "docs" / "skill-extension-guide.md")
    named = re.findall(r"`(?:claude/)?(skills/[\w/-]+\.md)`", guide)
    assert named
    assert [path for path in named if not (ROOT / "claude" / path).is_file()] == []
    for heading in ("**Template for New Agent:**", "### Example 2: Creating a Data Engineer Agent"):
        block = guide.split(heading, 1)[1].split("```markdown\n", 1)[1]
        assert re.match(r"---\nname: \S+\ndescription: \S.*\n---\n", block), heading


JAVA_DEVELOPER = SKILLS / "development/backend/java/backend-developer/SKILL.md"
WEB_DEVELOPER = SKILLS / "development/frontend/react/frontend-developer/SKILL.md"
WEB_PATTERNS = WEB_DEVELOPER.parent / "references/patterns.md"
REVIEWER = SKILLS / "quality/review/reviewer"


@pytest.mark.parametrize(
    ("file", "rule"),
    [
        (JAVA_DEVELOPER, "Every public type, method and field of production code has Javadoc"),
        (WEB_DEVELOPER, "Every exported type, function, hook and component of production code has a doc comment"),
        (WEB_PATTERNS, "every exported type, function, hook and component, and every prop"),
        (REVIEWER / "SKILL.md", "A public type, method or field of production code without Javadoc"),
        (REVIEWER / "references/backend-review.md", "public type, method or field of production code without Javadoc"),
        (REVIEWER / "references/process-and-style.md", "on the whole public API"),
    ],
    ids=lambda value: value.name if isinstance(value, Path) else "",
)
def test_the_whole_public_api_is_documented_for_the_author_and_the_reviewer(file: Path, rule: str) -> None:
    text = on_one_line(file)
    assert rule in text
    assert not re.search(r"non-trivial public API|JSDoc for complex props|Javadoc for API\*\*|JSDoc for public APIs\*\* ", text)


@pytest.mark.parametrize("file", [REVIEWER / "SKILL.md", REVIEWER / "references/backend-review.md"], ids=lambda path: path.name)
def test_a_narrating_comment_blocks_a_review_as_it_does_for_the_author(file: Path) -> None:
    assert "They are enforced at review and are BLOCKING when violated" in read(JAVA_DEVELOPER)
    assert re.search(r"Narration comments — BLOCKING", read(file))


def test_a_qualified_class_name_has_one_exception() -> None:
    text = on_one_line(JAVA_DEVELOPER)
    assert "The one exception is two classes of the same simple name in one file" in text
    assert "Do not split a file to avoid it" in text
