"""Tests for scripts/space.py, with no server.

    python3 -m pytest scripts

The Runtime API responses are the ones SilverBullet 3.0.1 sends, written
out. The load tests build a small repo of their own, and hand over what the
space reports: `share.status` of the page there, and the sha256s it wrote.
"""

import json

import pytest

from space import (
    CantStart,
    Existing,
    Refused,
    SpaceError,
    Upload,
    check_loaded,
    check_replaceable,
    library_upload,
    outcome,
)


def test_a_pass_value_is_a_pass_showing_it():
    result = outcome(200, '{"result":"Breadcrumbs: 5 expectations pass"}')

    assert result.passed
    assert result.message == "Breadcrumbs: 5 expectations pass"


@pytest.mark.parametrize(
    "error",
    [
        "Assertion failed: a top-level page name gives one prefix: got {}, expected {Inbox}",
        "attempt to index a nil value (local 'wide')",
    ],
    ids=["failed assert", "other Lua error"],
)
def test_a_lua_error_is_a_failure_showing_the_servers_message(error):
    result = outcome(500, json.dumps({"error": error, "code": "script_error"}))

    assert not result.passed
    assert result.message == error


def test_a_runtime_api_error_is_a_failure_showing_the_status_and_the_servers_message():
    result = outcome(503, '{"error":"Runtime API is not enabled"}')

    assert not result.passed
    assert result.message == "HTTP 503: Runtime API is not enabled"


def test_a_refused_token_is_a_failure_showing_the_servers_plain_text_message():
    result = outcome(401, "Unauthorized")

    assert not result.passed
    assert result.message == "HTTP 401: Unauthorized"


def test_a_wrong_space_url_is_a_failure_showing_the_title_of_the_servers_page():
    page = (
        '<!doctype html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n'
        "    <title>No space at this address</title>\n  </head>\n"
        "  <body><h1>No space at this address</h1></body>\n</html>\n"
    )

    result = outcome(404, page)

    assert not result.passed
    assert result.message == "HTTP 404: No space at this address"


def test_an_error_with_an_empty_body_is_a_failure_showing_the_status_phrase():
    result = outcome(502, "")

    assert not result.passed
    assert result.message == "HTTP 502: Bad Gateway"


@pytest.mark.parametrize(
    "status, body, message",
    [
        (200, "{}", "HTTP 200: {}"),
        (200, "null", "HTTP 200: null"),
        (502, '{"message":"no upstream"}', 'HTTP 502: {"message":"no upstream"}'),
        (520, "", "HTTP 520"),
    ],
    ids=["no result", "not an object", "no error", "unknown status, empty body"],
)
def test_a_response_of_no_known_shape_is_a_failure_showing_what_came_back(status, body, message):
    result = outcome(status, body)

    assert not result.passed
    assert result.message == message


def test_a_script_that_returns_no_pass_value_is_a_failure():
    result = outcome(200, '{"result":null}')

    assert not result.passed
    assert result.message == "returned null, not a pass value"


LOADED_PAGE = "Library/crosbyh/Wide Pages"
INSTALL_URI = "github:crosbyh/silverbullet-libraries@main/Library/crosbyh/Wide%20Pages.md"


@pytest.mark.parametrize(
    "existing",
    [
        Existing(exists=False),
        Existing(exists=True, uri=INSTALL_URI, mode="pull", state="unchanged"),
    ],
    ids=["no page there", "unedited install from this repo"],
)
def test_load_may_write_a_new_page_or_replace_an_unedited_install_from_this_repo(existing):
    check_replaceable(LOADED_PAGE, existing)


def test_load_refuses_to_replace_an_install_edited_in_the_space():
    edited = Existing(exists=True, uri=INSTALL_URI, mode="pull", state="localChanged")

    with pytest.raises(Refused) as refusal:
        check_replaceable(LOADED_PAGE, edited)

    assert str(refusal.value) == (
        "Library/crosbyh/Wide Pages was edited in the space after it was installed or "
        "loaded: its share.hash doesn't match its text. Wrote nothing: stop and tell the "
        "maintainer, so those edits aren't lost."
    )


PUSH_URI = "https://github.com/crosbyh/silverbullet-libraries/blob/main/Library/crosbyh/Wide Pages.md"
PINNED_URI = "github:crosbyh/silverbullet-libraries@v1/Library/crosbyh/Wide%20Pages.md"
OTHER_URI = "github:someone/libraries@main/Library/crosbyh/Wide%20Pages.md"


@pytest.mark.parametrize(
    "existing, share",
    [
        (Existing(True, PUSH_URI, "push", "unchecked"), f"share.uri {PUSH_URI}, share.mode push"),
        (Existing(True, PINNED_URI, "pull", "unchanged"), f"share.uri {PINNED_URI}, share.mode pull"),
        (Existing(True, OTHER_URI, "pull", "unchanged"), f"share.uri {OTHER_URI}, share.mode pull"),
        (Existing(True, INSTALL_URI, "pull", "unknown"), f"share.uri {INSTALL_URI}, share.mode pull, no share.hash"),
        (Existing(True), "share.uri none, share.mode none"),
    ],
    ids=[
        "page shared in push mode",
        "install from another ref",
        "another repo's install",
        "no share.hash",
        "no share settings",
    ],
)
def test_load_refuses_to_replace_a_page_that_isnt_an_installed_copy_from_this_repo(existing, share):
    with pytest.raises(Refused) as refusal:
        check_replaceable(LOADED_PAGE, existing)

    assert str(refusal.value) == (
        f"Library/crosbyh/Wide Pages in the space isn't an installed copy from this repo ({share}). "
        "Wrote nothing: stop and tell the maintainer."
    )


FONT_PAGE_TEXT = (
    "---\nname: Library/crosbyh/Fonts/Mono Sans\ntags: meta/library\nfiles:\n"
    "- Mono Sans/MonoSans-Regular.woff2\n- Mono Sans/LICENSE.txt\n---\nA font.\r\n"
)


def font_library(root, text=FONT_PAGE_TEXT, files=("MonoSans-Regular.woff2", "LICENSE.txt")):
    page = root / "Library/crosbyh/Fonts/Mono Sans.md"
    (root / "Library/crosbyh/Fonts/Mono Sans").mkdir(parents=True)
    page.write_bytes(text.encode())
    for name in files:
        (root / "Library/crosbyh/Fonts/Mono Sans" / name).write_bytes(f"bytes of {name}".encode())


def test_load_sends_the_page_and_each_file_it_lists_to_the_same_path_in_the_space(tmp_path):
    font_library(tmp_path)

    upload = library_upload(tmp_path, "Fonts/Mono Sans")

    assert upload == Upload(
        page="Library/crosbyh/Fonts/Mono Sans",
        uri="github:crosbyh/silverbullet-libraries@main/Library/crosbyh/Fonts/Mono%20Sans.md",
        text=FONT_PAGE_TEXT,
        files={
            "Library/crosbyh/Fonts/Mono Sans/MonoSans-Regular.woff2": b"bytes of MonoSans-Regular.woff2",
            "Library/crosbyh/Fonts/Mono Sans/LICENSE.txt": b"bytes of LICENSE.txt",
        },
    )


@pytest.mark.parametrize(
    "name, text, files, message",
    [
        ("Fonts/Mono", FONT_PAGE_TEXT, (), "there's no library page Library/crosbyh/Fonts/Mono.md in the repo"),
        (
            "Fonts/Mono Sans",
            "---\nname: x\nfiles: Mono Sans/LICENSE.txt\n---\n",
            (),
            "Library/crosbyh/Fonts/Mono Sans.md: `files` isn't a list of paths. "
            "Run python3 scripts/libraries.py check",
        ),
        (
            "Fonts/Mono Sans",
            FONT_PAGE_TEXT,
            ("MonoSans-Regular.woff2",),
            "Library/crosbyh/Fonts/Mono Sans.md lists Mono Sans/LICENSE.txt, but the repo has "
            "no Library/crosbyh/Fonts/Mono Sans/LICENSE.txt",
        ),
        (
            "Fonts/Mono Sans",
            "---\nname: x\nfiles:\n- ../Breadcrumbs.md\n---\n",
            (),
            "Library/crosbyh/Fonts/Mono Sans.md lists ../Breadcrumbs.md, which is outside "
            "Library/crosbyh/Fonts/",
        ),
    ],
    ids=["no such page", "files not a list", "listed file missing", "file outside the folder"],
)
def test_load_cant_start_when_the_repo_doesnt_hold_the_library_as_its_page_says(
    tmp_path, name, text, files, message
):
    font_library(tmp_path, text, files)

    with pytest.raises(CantStart) as error:
        library_upload(tmp_path, name)

    assert str(error.value) == message


LOADED = Upload(
    page="Library/crosbyh/Fonts/Mono Sans",
    uri="github:crosbyh/silverbullet-libraries@main/Library/crosbyh/Fonts/Mono%20Sans.md",
    text="A page.\n",
    files={"Library/crosbyh/Fonts/Mono Sans/LICENSE.txt": b"bytes of LICENSE.txt"},
)
PAGE_SHA256 = "111f3632cf9996617cbe45c3df057b07f5b830a14efae2c335a5811e5d70830f"
FILE_SHA256 = "eb595fc3f28308b3a81ee4a34d1a7f6849bfb196489d13739b344dfbdb28f92f"


def test_a_load_whose_sha256s_match_the_repo_reports_what_it_loaded():
    message = check_loaded(LOADED, [PAGE_SHA256, FILE_SHA256])

    assert message == (
        "loaded Library/crosbyh/Fonts/Mono Sans and 1 file: the space has the repo's bytes, by sha256"
    )


def test_a_load_whose_sha256s_dont_match_the_repo_is_an_error_naming_the_file():
    wrong = "0" * 64

    with pytest.raises(SpaceError) as error:
        check_loaded(LOADED, [PAGE_SHA256, wrong])

    assert str(error.value) == (
        f"after loading, the space's Library/crosbyh/Fonts/Mono Sans/LICENSE.txt has sha256 "
        f"{wrong}, but the repo's has {FILE_SHA256}"
    )


def test_a_load_result_without_a_sha256_per_file_is_an_error_naming_what_came_back():
    with pytest.raises(SpaceError) as error:
        check_loaded(LOADED, [PAGE_SHA256])

    assert str(error.value) == (
        f'the space returned ["{PAGE_SHA256}"], not the sha256s of the page and 1 file it wrote'
    )


@pytest.mark.parametrize(
    "result, existing",
    [
        ({"exists": False}, Existing(False)),
        ({"exists": True}, Existing(True)),
        (
            {"exists": True, "uri": INSTALL_URI, "mode": "pull", "state": "unchanged"},
            Existing(True, INSTALL_URI, "pull", "unchanged"),
        ),
    ],
    ids=["no page", "page without share settings", "install"],
)
def test_the_spaces_report_of_its_page_leaves_out_what_the_page_doesnt_have(result, existing):
    assert Existing.from_result(result) == existing


def test_a_report_that_doesnt_say_whether_the_page_exists_is_an_error_naming_what_came_back():
    with pytest.raises(SpaceError) as error:
        Existing.from_result({"uri": INSTALL_URI})

    assert str(error.value) == (
        f'the space returned {{"uri": "{INSTALL_URI}"}}, not what it has at the page'
    )
