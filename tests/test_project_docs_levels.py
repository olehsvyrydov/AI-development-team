"""Contract of the project-docs skill for a system described from context to code."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "claude" / "skills" / "project-docs"
REFERENCES = SKILL_DIR / "references"
LEVELS = ["Context", "Containers", "Components", "Code"]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def on_one_line(path: Path) -> str:
    return " ".join(read(path).split())


def section(text: str, heading: str) -> str:
    level = heading.split(" ", 1)[0]
    body = text.split(f"\n{heading}\n", 1)[1]
    return re.split(rf"^#{{1,{len(level)}}} ", body, maxsplit=1, flags=re.M)[0]


def cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def table_header(text: str) -> list[str]:
    return cells(next(line for line in text.splitlines() if line.startswith("|")))


def first_column(text: str) -> list[str]:
    return [cells(line)[0] for line in text.splitlines() if line.startswith("|")]


@pytest.mark.parametrize("file", [SKILL_DIR / "SKILL.md", REFERENCES / "context-to-code.md"])
def test_the_four_levels_stand_in_order(file: Path) -> None:
    levels = re.findall(r"^\| (\d)\. (\w+) \|", read(file), re.M)
    assert levels == [(str(number), name) for number, name in enumerate(LEVELS, 1)]


def test_the_levels_have_the_names_of_the_roadmap() -> None:
    roadmap = read(ROOT / "claude" / "skills" / "product-roadmap" / "SKILL.md")
    assert re.findall(r"^\| \d\. (\w+) \|", roadmap, re.M) == LEVELS


@pytest.mark.parametrize(
    ("template", "heading", "columns"),
    [
        ("system.md", "### People", ["Goals", "What they never see"]),
        ("system.md", "### Outside systems", ["Goals", "Comes in", "Goes out", "When it is silent", "Runs since"]),
        ("system.md", "### Containers", ["No.", "Must never", "What prevents it", "Runs since"]),
        ("system.md", "### Parts", ["No.", "Question it answers", "Goals", "Runs in", "Runs since"]),
        ("system.md", "### Exchanges", ["No.", "From → to", "When it fails", "Runs since"]),
        ("system.md", "### Who owns which data", ["Owner"]),
        ("system.md", "### The main path, end to end", ["When it fails, and who sees it", "Undone by"]),
        ("system.md", "### Where a stranger is stopped", ["What is trusted", "What stops an attack"]),
        ("system.md", "### Sizes it is built for", ["Number", "Source, or \"assumed\""]),
        ("system.md", "## What it must never do", ["Never", "What prevents it: name in the code, test"]),
        ("system.md", "## Planned", ["What is built", "What proves it"]),
        ("system.md", "## Exchanges", ["No.", "When the other side fails"]),
        ("system.md", "## The way there", ["Both run until", "Way back, and until when", "Done when", "Done on"]),
        ("design.md", "### Exchanges", ["Fails", "Undone by"]),
        ("product.md", "## Goals", ["No.", "Measure"]),
        ("domain.md", "## Contexts", ["Owns", "Words that mean something else next door", "Becomes part"]),
        ("domain.md", "## How the contexts meet", ["From → to", "Who follows whom", "Who translates"]),
        ("domain.md", "## Things and how they belong together", ["Known by", "Belongs to, has", "Personal data"]),
    ],
)
def test_a_template_asks_for_the_columns_that_find_gaps(template: str, heading: str, columns: list[str]) -> None:
    header = table_header(section(read(REFERENCES / "templates" / template), heading))
    assert [column for column in columns if column not in header] == []


def fenced_block(text: str, title: str) -> str:
    return text.split(f"\n{title}\n", 1)[1].split("\n```", 1)[0]


def test_each_level_carries_its_own_approval() -> None:
    template = read(REFERENCES / "templates" / "system.md")
    for level in ("## Level 1: who uses it and what it meets", "## Level 2: what runs and what passes"):
        first_line = section(template, level).strip().splitlines()[0]
        assert re.search(r"State: .*version.*by title.*date", first_line), level


def test_the_example_marks_returns_as_planned_wherever_it_names_them() -> None:
    overview = fenced_block(read(REFERENCES / "templates" / "system.md"), "# System overview")
    rows = [line for line in overview.splitlines() if re.search(r"^\|.*(?:returns?\b|goods back|money goes back)", line, re.I)]
    assert len(rows) >= 6
    assert [row for row in rows if "planned" not in row] == []


def test_the_target_waits_for_the_approver() -> None:
    target = fenced_block(read(REFERENCES / "templates" / "system.md"), "# Target: {what will be different}")
    states = re.findall(r"^\| ([12])\. \w+ \| .*version.* \| .*by title.*date.* \|$", target, re.M)
    assert states == ["1", "2"]
    assert "**We stop or turn back when:**" in target


def test_the_page_of_a_part_says_at_a_glance_what_it_is_for() -> None:
    rows = first_column(section(read(REFERENCES / "templates" / "system.md"), "## At a glance"))
    expected = ["Question it answers", "Goals", "Runs in", "Needs", "Is needed by", "What proves that it works"]
    assert [row for row in expected if row not in rows] == []


def test_both_halves_of_the_system_overview_are_marked_with_their_level() -> None:
    template = read(REFERENCES / "templates" / "system.md")
    assert template.index("\n## Level 1: ") < template.index("\n## Level 2: ")


def test_a_page_may_come_before_the_thing_it_describes() -> None:
    skill = read(SKILL_DIR / "SKILL.md")
    living = next(line for line in skill.splitlines() if line.startswith("| Living page | Draft"))
    assert "Proposed, then Approved" in living
    assert re.search(r"^\| Target of a rebuild \| Proposed, Approved, Reached", skill, re.M)
    assert re.search(r"^\| Design, specification of a part \| Draft, In review, Approved", skill, re.M)


SENTENCES = [
    ("SKILL.md", "A level starts when the one above it is approved"),
    ("SKILL.md", "a change to an approved level is made and approved there first"),
    ("SKILL.md", "`Current` from the day its first step runs"),
    ("SKILL.md", "sources of drawings, interface descriptions"),
    ("references/context-to-code.md", "The level above is approved first."),
    ("references/context-to-code.md", "one application, no roadmap): levels 1 and 2 are approved together"),
    ("references/context-to-code.md", "With a roadmap: stop at the first gate and ask."),
    ("references/context-to-code.md", "ask in order from the top. Code waits for the yes to level 3."),
    ("references/templates/system.md", "Goals it serves: {numbers and names, with a link to 1. Product}"),
    ("references/templates/system.md", "goes back to `Proposed` with a higher version until the row is approved"),
    ("references/context-to-code.md", "changes in the same commit as what it shows"),
    ("references/context-to-code.md", "A separate program needs a stated reason"),
    ("references/context-to-code.md", "written before the two sides are built"),
    ("references/context-to-code.md", "every refusal with its code"),
    ("references/context-to-code.md", "Personal data is marked on the field"),
    ("references/context-to-code.md", "today and target never share a page."),
    ("references/context-to-code.md", "A step that cannot be undone goes last"),
    ("references/space-tree.md", "The rule about who may set them stays the same."),
    ("references/templates/system.md", "An exchange stands on the page of each part it joins"),
    ("references/templates/system.md", "Retired numbers:"),
    ("references/templates/team.md", "**Question and pass mark, written before the first run:**"),
    ("references/templates/team.md", "a second source that does not copy the first"),
    ("references/context-to-code.md", "levels 1 and 2 as `Proposed`, level 3 as `In review`"),
    ("references/context-to-code.md", "an added row is \"planned\" on the overview; a row that gains something names it with \"(planned)\" in its cell"),
    ("references/context-to-code.md", "the mark goes when it runs, and the words go with the mark when it is dropped;"),
    ("references/context-to-code.md", "a row in which something is replaced or taken away stands there twice under the same number, the new form \"planned\", until the old one goes"),
    ("references/context-to-code.md", "live in `designs/fid-014/` and stay there with the record"),
    ("references/context-to-code.md", "the short pages of the parts, and with a roadmap its map"),
    ("references/templates/system.md", "The arrow starts at the side that begins the exchange"),
    ("references/confluence.md", "and link to that file"),
    ("references/templates/design.md", "going live on the page of its release"),
    ("references/context-to-code.md", "a change on level 1 or 2 is drawn there as planned at once"),
    ("references/scenarios.md", "Described and approved already: check that it still holds, and go on with step 2."),
    ("references/scenarios.md", "Moved data is compared on both sides before the old side is switched off, and the way back has been tried."),
    ("references/scenarios.md", "Work that rests on it waits."),
    ("references/scenarios.md", "its state goes back to `Proposed`, with a roadmap its gate to pending"),
    ("references/scenarios.md", "that level goes back to `Proposed`, with a roadmap its gate to pending"),
    ("references/context-to-code.md", "A no to the upper level sends the lower one back as well."),
    ("references/context-to-code.md", "Decisions (ADR) are asked for one by one"),
    ("references/context-to-code.md", "and a field nobody needs is left out"),
    ("references/templates/system.md", "an approval or a gate names the version of the level"),
    ("references/templates/system.md", "{result, written before the first step}"),
    ("references/page-catalogue.md", "points, \"Where a stranger is stopped\", security"),
    ("references/page-catalogue.md", "such an event counts in every size: the first personal data brings the data protection page"),
    ("references/space-tree.md", "so that nobody takes it for the approval"),
    ("references/templates/product.md", "A goal that is reached or dropped keeps its row, with the date and the reason: its number is not handed out again."),
    ("references/templates/design.md", "and what undoes it when data in several parts changes"),
    ("../quality/verify/references/project-docs-design.md", "Its gate is `SPEC_APPROVED`, set after the approver's yes."),
    ("../quality/verify/references/project-docs-design.md", "and, when data in several parts changes, what undoes it"),
]


@pytest.mark.parametrize(("file", "sentence"), SENTENCES)
def test_a_rule_about_levels_keeps_its_sentence(file: str, sentence: str) -> None:
    assert sentence in on_one_line(SKILL_DIR / file)


@pytest.mark.parametrize(
    ("file", "sentence"),
    [
        ("project-docs/SKILL.md", "the one on the docs card, for levels, designs, decisions and releases alike; without a card it is the "
         "user in the session."),
        ("project-docs/SKILL.md", "You work with somebody else: ask them to get the approver's yes, and wait."),
        ("project-docs/references/scenarios.md", "waits for the answer: the approver's where something is approved, the user's otherwise."),
        ("project-docs/references/templates/product.md", "Approves levels, designs, decisions and releases"),
        ("product-roadmap/SKILL.md", "The first three are approved by the approver on the project's docs card (`project-docs`), and "
         "where there is no card by the user."),
        ("product-roadmap/SKILL.md", "You work with somebody else: ask them to get the approver's yes, and wait."),
        ("product-roadmap/SKILL.md", "say what waits for the approver's yes."),
        ("workflow-engine/references/gate-check.md", "recorded after the approver's yes, with the part, the version and the date"),
        ("workflow-engine/references/gate-check.md", "passing it again needs the approver's yes."),
    ],
)
def test_one_person_approves_the_levels_wherever_they_are_named(file: str, sentence: str) -> None:
    assert sentence in on_one_line(ROOT / "claude" / "skills" / file)


@pytest.mark.parametrize("file", ["claude/workflow/workflow.yaml", "examples/demo/.aidevteam/workflow.yaml"])
def test_the_gates_of_the_levels_are_set_after_the_yes_of_the_approver(file: str) -> None:
    gates = re.findall(r"^  (?:CONTEXT|CONTAINERS|SPEC)_APPROVED: .*$", read(ROOT / file), re.M)
    assert len(gates) == 3
    assert [gate for gate in gates if "after the approver's yes to " not in gate] == []


def test_a_drawing_is_checked_with_four_questions() -> None:
    questions = first_column(section(read(REFERENCES / "context-to-code.md"), "## Four questions before a drawing is shown"))
    assert questions[2:] == ["Complete", "Narrow", "Safe", "Growing"]


def scenario(title: str) -> list[str]:
    text = section(read(REFERENCES / "scenarios.md"), f"### {title}")
    return [" ".join(step.split()) for step in re.findall(r"^\d+\. .+(?:\n   .+)*", text, re.M)]


def step_with(title: str, words: str) -> str:
    return next(step for step in scenario(title) if words in step)


def test_each_level_waits_for_an_answer_before_the_next_one() -> None:
    steps = scenario("System, level by level")
    assert [f"Level {number}" in step and "**Ask**" in step for number, step in enumerate(steps[:3], 1)] == [True] * 3
    assert "wait for the answer" in steps[0]
    assert "In the smallest projects go on to step 2 first, and ask once for both." in steps[0]


def test_a_changed_level_is_approved_again() -> None:
    step = step_with("System, level by level", "turns out wrong")
    assert "`Proposed`" in step
    assert re.search(r"\*\*ask\*\* again", step, re.I)


def test_the_levels_below_a_changed_level_are_approved_again_too() -> None:
    assert "the levels below, for the parts the change touches" in step_with("System, level by level", "turns out wrong")


def level_change_rule() -> str:
    template = on_one_line(REFERENCES / "templates" / "system.md")
    return template.split("- **A level changes.** ", 1)[1].split(" - **", 1)[0]


@pytest.mark.parametrize(
    "rule",
    [
        "With a new or changed row the level goes back to `Proposed` with a higher version until the row is approved, and with a "
        "roadmap its gate goes to pending with that version.",
        "The same holds for a row that was built differently from what was approved, and for a correction that changes what a row "
        "means.",
        "A row whose part or design was dropped leaves the page and the drawing, and the level gets a higher version.",
        "The approver's yes to dropping it approves that version, unless another row still waits for its yes: then the level stays "
        "`Proposed`.",
        "With a roadmap its gate follows: recorded again with the new version and that yes, or left pending with the new version.",
        "A planned row that starts to run as it was approved, and a correction that leaves the meaning as it was, keep the version "
        "and the approval.",
    ],
)
def test_every_way_of_changing_a_level_says_what_becomes_of_its_approval(rule: str) -> None:
    assert rule in level_change_rule()


@pytest.mark.parametrize(
    "rule",
    [
        "It can be changed and asked again with a higher version: until the yes the level stays `Proposed`.",
        "It leaves the page and the drawing, the domain page and the pages of the parts it joins, and a changed row goes back to its "
        "approved form.",
        "Rows of the level below that rest on it leave with it. With a roadmap the gate is `rejected` in a ticket that still builds "
        "it, and a yes to the rest of the level leaves it so. 2. ",
        "A row that says what runs, because it was built differently, corrected or described for the first time, stays as it is: the level stays `Proposed` until "
        "the system matches what was approved or the approver says yes.",
        "The level says again what its last approved version said: it takes back that version with its approval, and with a roadmap "
        "its gate takes back the entry it had.",
        "What was sent back only because of that row takes back its approval in the same way.",
        "The level says something else, because another row waits or has its yes already, one was dropped in the meantime, or no "
        "version was approved yet: it gets a higher version, stays `Proposed`, and you **ask**.",
        "The design or the page of the part, or where neither exists a decision with the status `Rejected`, keeps the no with the "
        "refused version, its date and reason.",
        "The number of that version is not used again.",
    ],
)
def test_a_no_to_a_row_never_counts_as_an_approval_of_the_rest(rule: str) -> None:
    template = on_one_line(REFERENCES / "templates" / "system.md")
    assert rule in template.split("- **The approver says no to a row.** ", 1)[1].split(" - **", 1)[0]


USER_APPROVES = re.compile(
    r"(?<!without a card the )\buser (?:approves|must approve|has to approve|signs off)\b"
    r"|\bapproved by the user\b|\buser's approval\b",
    re.I,
)


@pytest.mark.parametrize(
    ("sentence", "is_found"),
    [
        ("The user approves the design.", True),
        ("The design is approved by the user.", True),
        ("The user must approve every design and every release.", True),
        ("Wait for the user's approval of the design.", True),
        ("The user signs off the Feature Vision.", True),
        ("The approver on the docs card approves the design; without a card the user approves it.", False),
    ],
)
def test_the_search_for_a_user_who_approves_knows_its_wordings(sentence: str, is_found: bool) -> None:
    assert bool(USER_APPROVES.search(sentence)) is is_found


def test_no_file_lets_the_user_approve_where_a_docs_card_names_somebody() -> None:
    files = sorted((ROOT / "claude").rglob("*.md"))
    assert [str(file) for file in files if USER_APPROVES.search(on_one_line(file))] == []


def test_every_ask_of_the_scenarios_leads_to_the_rule_for_a_no() -> None:
    introduction = on_one_line(REFERENCES / "scenarios.md").split("| Starting and taking over |")[0]
    assert ("The answer is no to something on level 1 or 2: \"The approver says no to a row\" in "
            "[templates/system.md](templates/system.md).") in introduction


def test_a_refusal_gives_a_gate_back_its_entry_and_closes_it_for_what_was_refused() -> None:
    rules = on_one_line(ROOT / "claude" / "skills" / "workflow-engine" / "references" / "gate-check.md")
    assert ("The one exception: the approver refused the change, and the level says again what was approved. Then the gate takes "
            "back the entry it had, with the date of that yes (`project-docs`, \"The approver says no to a row\").") in rules
    assert ("In a ticket that still builds what was refused the gate is `rejected`, and a yes to the rest of the level leaves it "
            "so.") in rules


@pytest.mark.parametrize(
    ("file", "sentence"),
    [
        ("TEAM_WORKFLOW.md", "The approver on the docs card, without a card the user, approves it before architecture starts"),
        ("TEAM_WORKFLOW.md", "**The approver on the docs card, without a card the user, approves the Feature Vision** before proceeding to refinement."),
        ("TEAM_WORKFLOW.md", "→ THE APPROVER (docs card; without a card the user) APPROVES the Feature Vision before proceeding"),
        ("skills/management/product-owner/SKILL.md", "Approved by the approver on the docs card, without a card by the user, before proceeding."),
        ("skills/management/product-owner/references/templates.md", "The approver on the docs card, without a card the user, approves or asks for changes"),
    ],
)
def test_the_first_half_of_a_design_has_the_approver_of_the_whole(file: str, sentence: str) -> None:
    assert sentence in on_one_line(ROOT / "claude" / file)


@pytest.mark.parametrize(
    ("title", "words", "rule"),
    [
        ("New part", "Update the system overview", "A refused part keeps its number: its row in the roadmap is `dropped (date, "
         "reason)`, its page `Outdated: refused on {date}, {reason}`."),
        ("New feature", "Status `In review`", "After a no: change it and **ask** again, or **ask** whether it is dropped, see step 6."),
        ("Part dropped", "Remove it from the system overview", "An outside system or a person that only this part served leaves level 1 "
         "in the same way, when the question named it; otherwise **ask**."),
        ("Withdrawn release", "status `Withdrawn`", "**Ask** the approver, then status `Withdrawn`"),
        ("Rebuild a system that runs", "After each step", "With a roadmap the gates stay passed: their notes name the version of the "
         "target, and that version has not changed."),
        ("System, level by level", "Level 4", "A row that runs as it was approved leaves the version and the approval of its level alone."),
        ("New feature", "The design changes after its approval", "The design is dropped: **ask** the approver, and after the yes set `Dropped`, with the date and "
         "the reason, and take its \"planned\" rows off the system overview, see \"A level changes\" in [templates/system.md](templates/system.md)."),
        ("Part dropped", "Remove it from the system overview", "Level 2 gets a higher version, approved with the approver's yes to "
         "dropping the part, unless another row still waits for its yes; without such a yes, **ask**."),
        ("Part dropped", "Remove it from the system overview", "With a roadmap its gate follows, see \"A level changes\" in "
         "[templates/system.md](templates/system.md)."),
        ("Feature shipped", "what was built differently", "What was built differently on level 1 or 2 is a change of that level: "
         "\"System, level by level\", step 5."),
        ("A page is wrong", "A living page", "The correction changes what an approved level or the approved page of a part says: "
         "\"System, level by level\", step 5."),
    ],
)
def test_a_scenario_that_changes_a_level_says_what_becomes_of_its_approval(title: str, words: str, rule: str) -> None:
    assert rule in step_with(title, words)


def test_a_feature_that_changes_an_approved_level_asks_before_it_goes_deeper() -> None:
    step = step_with("New feature", "level 1 or 2")
    assert "is made on the system overview first" in step
    assert "`Proposed`" in step
    assert "**Ask** for approval before the design goes deeper" in step


def test_a_new_project_goes_down_the_levels() -> None:
    step = step_with("New project", "system overview")
    assert '"System, level by level"' in step
    assert '"Rebuild a system that runs"' in step


def test_a_dropped_part_changes_level_2_with_approval() -> None:
    step = step_with("Part dropped", "Remove it from the system overview")
    assert "Level 2 gets a higher version" in step
    assert "**ask**" in step


def test_a_specification_has_a_place_for_its_approval_and_its_steps() -> None:
    row = next(line for line in read(REFERENCES / "page-catalogue.md").splitlines() if line.startswith("| Part specification |"))
    assert "Sections 3 to 9, 11 and 12" in row
    text = read(REFERENCES / "templates" / "design.md").split("\n## Specification of a part\n")[1].split("\n## Short form\n")[0]
    assert "sections 3 to 9, 11 and 12" in text.lower()
    assert table_header(text) == ["Step", "What is built", "What proves it"]


def test_a_specification_is_audited_with_the_list_for_designs() -> None:
    verify = ROOT / "claude" / "skills" / "quality" / "verify"
    assert "A specification of a part has no \"Why\"" in on_one_line(verify / "SKILL.md")
    audit = on_one_line(verify / "references" / "project-docs-design.md")
    assert "Specification of a part: Why, What stays out and Going live do not apply" in audit
    assert "`SPEC_APPROVED`" in audit


def test_the_audit_asks_for_the_approval_of_a_changed_level() -> None:
    audit = on_one_line(ROOT / "claude" / "skills" / "quality" / "verify" / "references" / "project-docs-design.md")
    assert "a change on level 1 or 2 is approved on the system overview" in audit


def test_the_short_form_asks_what_happens_when_an_exchange_fails() -> None:
    label = next(line for line in read(REFERENCES / "templates" / "design.md").splitlines() if line.startswith("**How it is built:**"))
    assert "for each exchange: what happens when it fails or comes twice" in label


def test_a_part_in_use_is_switched_off_only_after_an_answer() -> None:
    step = step_with("Part dropped", "last day")
    assert step.lower().index("**ask**") < step.index("last day")
    assert step.index("After the yes") < step.index("tell them")
    assert "**Ask** again before data is deleted" in step


def test_a_new_part_is_approved_before_it_is_built() -> None:
    assert "**Ask**" in step_with("New part", "its state goes back to `Proposed`")


def test_a_rebuilt_system_is_described_as_it_is_before_the_target() -> None:
    steps = scenario("Rebuild a system that runs")
    assert "what runs today" in steps[0]
    assert "`Current`" in steps[0]
    assert "a page for each part" in steps[0]
    assert "`Approved`, version 1.0" in steps[0]
    assert "Nothing is to be rebuilt: stop here" in steps[0]
    target = step_with("Rebuild a system that runs", "target")
    assert "**Ask**" in target
    assert "Until then nothing is built" in target


def test_a_rebuilt_part_is_specified_before_it_is_built() -> None:
    assert "is approved first" in step_with("Rebuild a system that runs", "One step at a time")


@pytest.mark.parametrize("fault", ["Half an exchange", "A drawing nobody can change"])
def test_the_audit_looks_for_faults_between_levels(fault: str) -> None:
    assert f"| **{fault}** |" in read(REFERENCES / "audit.md")


@pytest.mark.parametrize("page", ["Domain and contexts", "Interface or API", "Target of a rebuilt system"])
def test_the_catalogue_knows_the_pages_of_the_levels(page: str) -> None:
    assert f"\n| {page} |" in read(REFERENCES / "page-catalogue.md")


def test_no_file_calls_two_levels_enough() -> None:
    texts = [*SKILL_DIR.rglob("*.md"), *(ROOT / "claude" / "skills" / "architecture").rglob("*.md")]
    enough = re.compile(r"levels 1 and 2 [^.|]*\benough\b|only needs? levels 1 and 2", re.I)
    assert [path.name for path in texts if enough.search(on_one_line(path))] == []


@pytest.mark.parametrize(
    "file",
    [
        "architecture/solution-architect/references/diagrams.md",
        "architecture/solution-architect/references/data-and-storage.md",
        "specialized/technical-writer/SKILL.md",
    ],
)
def test_the_example_drawings_say_what_passes(file: str) -> None:
    drawings = read(ROOT / "claude" / "skills" / file)
    assert re.search(r"^\s*Rel\(", drawings, re.M)
    assert re.findall(r'^\s*Rel\(\w+, \w+, "(?:Uses|Calls|Manages|Routes to|Triggers|Sends to|Reads/Writes|[^"]* (?:via|with))".*$', drawings, re.M) == []


def test_every_template_of_the_levels_is_linked_from_the_catalogue() -> None:
    linked = re.findall(r"\]\((templates/[\w-]+\.md)\)", read(REFERENCES / "page-catalogue.md"))
    assert [link for link in linked if not (REFERENCES / link).is_file()] == []
    assert {"templates/domain.md", "templates/system.md"} <= set(linked)
