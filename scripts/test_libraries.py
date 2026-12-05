"""Tests for the repo check, run against small repos the tests build.

    python3 -m pytest scripts

Each test copies libraries.py into a temporary repo, adds library pages
there, and runs `libraries.py check` on it, so the repo's own libraries
never affect a result.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).with_name("libraries.py")
CONFIG = {
    "github": "example/libraries",
    "branch": "main",
    "namespace": "example",
    "author": "An Author",
    "repositoryPage": "Library/Repository/example",
    "repositoryDescription": "Example libraries.",
}


class Repo:
    def __init__(self, root):
        self.root = root
        self.library_count = 0

    def add_library(self, name, frontmatter):
        """Add Library/example/<name>.md with `frontmatter` below its name and tags."""
        page = self.root / "Library" / "example" / f"{name}.md"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(
            f"---\nname: Library/example/{name}\ntags: meta/library\n{frontmatter}\n---\n"
            "Body.\n",
            encoding="utf-8",
        )
        self.library_count += 1

    def run(self, command):
        return subprocess.run(
            [sys.executable, "scripts/libraries.py", command],
            cwd=self.root,
            capture_output=True,
            text=True,
        )

    def check(self):
        """Warnings from `check`, after `build` so generated files are current.

        Fails the test unless the check counted every library and found no
        errors, so an empty result means the pages were read and passed.
        """
        assert self.run("build").returncode == 0
        result = self.run("check")
        lines = result.stdout.splitlines()
        assert result.returncode == 0, result.stdout + result.stderr
        assert lines[-1] == f"{self.library_count} libraries, 0 errors, {len(lines) - 1} warnings"
        return [line.removeprefix("warning: ") for line in lines[:-1]]


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "scripts").mkdir()
    shutil.copy(SCRIPT, tmp_path / "scripts")
    (tmp_path / "repository.json").write_text(json.dumps(CONFIG))
    (tmp_path / "README.md").write_text("<!-- libraries:start -->\n<!-- libraries:end -->\n")
    return Repo(tmp_path)


@pytest.mark.parametrize(
    "frontmatter, key",
    [
        ("description: Gives pages tagged #wide a wider column.", "description"),
        (
            "description: Shows a thing.\nrequires:\n"
            "  - github:someone/icons@main/Library/someone/Icons.md #for the icons",
            "requires",
        ),
        ("description: Shows a thing.\nsettings:\n  width: 1400px #wide pages", "settings.width"),
    ],
    ids=["top-level value", "item in a list", "value in a nested mapping"],
)
def test_unquoted_value_cut_at_space_hash_warns_naming_page_and_key(repo, frontmatter, key):
    repo.add_library("Wide Pages", frontmatter)

    [warning] = repo.check()

    assert warning.startswith("Library/example/Wide Pages.md: ")
    assert f"`{key}`" in warning
    assert "quote the value" in warning


@pytest.mark.parametrize(
    "frontmatter",
    [
        'description: "Gives pages tagged #wide a wider column."',
        "description: Adds C# and F# code snippets.",
        "# One sentence, saying what the library does.\ndescription: Shows a thing.",
    ],
    ids=["quoted value", "hash not after a space", "comment on its own line"],
)
def test_value_yaml_reads_whole_does_not_warn(repo, frontmatter):
    repo.add_library("Example", frontmatter)

    assert repo.check() == []
