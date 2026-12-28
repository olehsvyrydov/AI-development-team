"""The plugin loads every skill: a folder below a category is found only when plugin.json names the category."""

import json

import pytest

from conftest import REPO_ROOT

MANIFEST = "claude/.claude-plugin/plugin.json"


@pytest.fixture
def plugin(plant, tmp_path):
    def build(skills, *skill_folders, **commands):
        plant(MANIFEST, json.dumps({"name": "x", "description": "x", **({} if skills is None else {"skills": skills})}))
        for folder in skill_folders:
            plant(f"claude/skills/{folder}/SKILL.md", f"---\nname: {folder.split('/')[-1]}\ndescription: x\n---\n")
        for name, text in commands.items():
            plant(f"claude/commands/{name}.md", text)
        return tmp_path

    return build


def pointer(folder, without_the_plugin=None):
    return (
        f"@${{CLAUDE_PLUGIN_ROOT}}/skills/{folder}/SKILL.md\n\n"
        f"Installed without the plugin: read `.claude/skills/{without_the_plugin or folder}/SKILL.md`.\n"
    )


def test_a_skill_below_a_named_category_and_one_at_the_top_are_found(validator, report, plugin):
    root = plugin(["./skills/languages"], "workflow", "languages/rust")

    validator.gate_plugin_skills(report, root=root)

    assert report.failures == []
    assert report.notes == ["G11 plugin-skills: the plugin loads 2 skill(s)"]


@pytest.mark.parametrize("skills", [None, [], ["./skills/other"]])
def test_a_skill_in_a_category_the_manifest_does_not_name_fails(validator, report, plugin, skills):
    root = plugin(skills, "workflow", "languages/rust", "other/one")

    validator.gate_plugin_skills(report, root=root)

    assert any("claude/skills/languages/rust/SKILL.md" in failure for failure in report.failures)
    assert any("add './skills/languages'" in failure for failure in report.failures)
    assert not any("workflow" in failure for failure in report.failures)
    assert report.notes == []


@pytest.mark.parametrize(
    ("skills", "holder", "below"),
    [(["./skills/cat"], "cat", "cat/one"), (None, "cat", "cat/one"), (None, "", "a")],
    ids=["a named folder", "a folder at the top", "the skills folder"],
)
def test_a_folder_with_a_skill_file_of_its_own_hides_the_skills_below_it(
    validator, report, plugin, plant, skills, holder, below
):
    root = plugin(skills, below)
    plant(f"claude/skills/{holder}/SKILL.md", f"---\nname: {holder or 'skills'}\ndescription: x\n---\n")

    validator.gate_plugin_skills(report, root=root)

    assert len(report.failures) == 1
    assert f"claude/skills/{below}/SKILL.md is never loaded: add './skills/{below}'" in report.failures[0]


def test_a_path_may_name_the_folder_of_one_skill(validator, report, plugin):
    validator.gate_plugin_skills(report, root=plugin(["./skills/cat", "./skills/cat/one"], "cat", "cat/one"))

    assert report.failures == []
    assert report.notes == ["G11 plugin-skills: the plugin loads 2 skill(s)"]


@pytest.mark.parametrize("path", ["skills/languages", "./skills/gone", "./skills/../skills/languages", 7])
def test_a_path_the_plugin_would_not_accept_fails(validator, report, plugin, path):
    root = plugin(["./skills/languages", path], "languages/rust")

    validator.gate_plugin_skills(report, root=root)

    assert [failure for failure in report.failures if repr(path) in failure]


def test_a_single_path_is_accepted_like_a_list(validator, report, plugin):
    validator.gate_plugin_skills(report, root=plugin("./skills/languages", "languages/rust"))

    assert report.failures == []


def test_two_skills_of_one_name_fail(validator, report, plugin):
    validator.gate_plugin_skills(report, root=plugin(["./skills/a", "./skills/b"], "a/same", "b/same"))

    assert len(report.failures) == 1
    assert "'same'" in report.failures[0]


@pytest.mark.parametrize("declared", ["improver", '"improver"', "kaizen two"])
def test_a_skill_that_declares_another_name_than_its_folder_fails(validator, report, plugin, plant, declared):
    root = plugin(["./skills/management"], kaizen="Invoke the kaizen skill.")
    plant("claude/skills/management/kaizen/SKILL.md", f"---\nname: {declared}\ndescription: x\n---\n")

    validator.gate_plugin_skills(report, root=root)

    assert any("declares the name" in failure and "'kaizen'" in failure for failure in report.failures)
    assert any("claude/commands/kaizen.md hides" in failure for failure in report.failures)


@pytest.mark.parametrize("line", ["name: kaizen\n", 'name: "kaizen"\n', "name: 'kaizen'  \n", ""])
def test_a_skill_that_declares_the_name_of_its_folder_or_none_passes(validator, report, plugin, plant, line):
    root = plugin(None)
    plant("claude/skills/kaizen/SKILL.md", f"---\n{line}description: x\n---\n\nname: something else\n")

    validator.gate_plugin_skills(report, root=root)

    assert report.failures == []


def test_a_command_with_the_name_of_a_skill_that_includes_its_file_passes(validator, report, plugin):
    validator.gate_plugin_skills(report, root=plugin(["./skills/quality"], "quality/verify", verify=pointer("quality/verify")))

    assert report.failures == []


@pytest.mark.parametrize(
    "text",
    [
        "Invoke the verify skill.",
        pointer("quality/other"),
        pointer("quality/verify").replace("@", "Read "),
        pointer("quality/verify", without_the_plugin="verify"),
    ],
    ids=["no file", "the file of another skill", "a file to read, which needs a permission", "a stale path without the plugin"],
)
def test_a_command_with_the_name_of_a_skill_has_to_include_its_file(validator, report, plugin, text):
    root = plugin(["./skills/quality"], "quality/verify", "quality/other", verify=text)

    validator.gate_plugin_skills(report, root=root)

    assert len(report.failures) == 1
    assert "claude/commands/verify.md" in report.failures[0]
    assert "skills/quality/verify/SKILL.md" in report.failures[0]


@pytest.mark.parametrize("text", ["*Invoke the marketing skill for more.*", "Invoke `marketing` skill", "Invoke the **marketing** skill"])
def test_a_command_that_invokes_a_skill_that_does_not_exist_fails(validator, report, plugin, text):
    root = plugin(None, "apex", mkt=text, go="Invoke the **apex** skill.", so="Invoke the skill. Then invoke a skill.")

    validator.gate_plugin_skills(report, root=root)

    assert len(report.failures) == 1
    assert "claude/commands/mkt.md" in report.failures[0]
    assert "'marketing'" in report.failures[0]


def test_a_skill_name_with_a_digit_is_read_in_full(validator, report, plugin):
    root = plugin(None, "e2e-tester", adam="Invoke the e2e-tester skill.", e2e="Invoke the e2e-automation skill.")

    validator.gate_plugin_skills(report, root=root)

    assert len(report.failures) == 1
    assert "claude/commands/e2e.md invokes the skill 'e2e-automation'" in report.failures[0]


@pytest.mark.parametrize("content", ["{", "[]", None], ids=["not JSON", "a list", "missing"])
def test_a_manifest_that_cannot_be_read_fails_without_stopping_the_run(validator, report, plant, tmp_path, content):
    if content is not None:
        plant(MANIFEST, content)

    validator.gate_plugin_skills(report, root=tmp_path)

    assert len(report.failures) == 1
    assert "cannot read it" in report.failures[0]


def test_the_plugin_of_this_repository_loads_every_skill(validator, report):
    validator.gate_plugin_skills(report)

    assert report.failures == []
    assert validator.gate_plugin_skills in validator.STANDALONE_GATES
    count = len(list((REPO_ROOT / "claude" / "skills").rglob("SKILL.md")))
    assert report.notes == [f"G11 plugin-skills: the plugin loads {count} skill(s)"]
