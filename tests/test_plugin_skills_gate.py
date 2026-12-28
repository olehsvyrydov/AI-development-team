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
    assert not any("workflow" in failure for failure in report.failures)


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


def test_a_command_with_the_name_of_a_skill_has_to_name_its_file(validator, report, plugin):
    path = "${CLAUDE_PLUGIN_ROOT}/skills/quality/verify/SKILL.md"
    root = plugin(["./skills/quality"], "quality/verify", "quality/kai", verify=f"Read `{path}`.", kai="Invoke the kai skill.")

    validator.gate_plugin_skills(report, root=root)

    assert len(report.failures) == 1
    assert "claude/commands/kai.md" in report.failures[0]


def test_a_manifest_that_does_not_parse_fails_without_stopping_the_run(validator, report, plant, tmp_path):
    plant(MANIFEST, "{")

    validator.gate_plugin_skills(report, root=tmp_path)

    assert len(report.failures) == 1


def test_the_plugin_of_this_repository_loads_every_skill(validator, report):
    validator.gate_plugin_skills(report)

    assert report.failures == []
    assert validator.gate_plugin_skills in validator.STANDALONE_GATES
    count = len(list((REPO_ROOT / "claude" / "skills").rglob("SKILL.md")))
    assert report.notes == [f"G11 plugin-skills: the plugin loads {count} skill(s)"]
