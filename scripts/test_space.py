"""Tests for scripts/space.py, with no server.

    python3 -m pytest scripts

The Runtime API responses are the ones SilverBullet 3.0.1 sends, written
out. The publish tests hand over what the space returns for a dev copy:
its `share.mode`, its publish text and that text's sha256.
"""

import json
import os

import pytest

from space import Prepared, Refused, SpaceError, outcome, write_published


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


PAGE = "Library/example/Wide Pages"
PUBLISH_TEXT = (
    "---\nname: Library/example/Wide Pages\ntags: meta/library\n---\n"
    "Gives pages tagged #wide a wider column, café-style.  \n"
)
PUBLISH_SHA256 = "131b508cf2ebd4ad46452e4e89b0a463662650ecd66fb3f3c432364c46444f8a"


def prepared(mode="push", text=PUBLISH_TEXT, sha256=PUBLISH_SHA256):
    return Prepared.from_result({"mode": mode, "outgoing": text, "sha256": sha256})


def test_a_result_without_the_publish_text_is_an_error_naming_what_came_back():
    with pytest.raises(SpaceError) as error:
        Prepared.from_result({"mode": "push", "sha256": PUBLISH_SHA256})

    assert str(error.value) == (
        f'the space returned {{"mode": "push", "sha256": "{PUBLISH_SHA256}"}}, '
        "not a dev copy's mode, publish text and sha256"
    )


def test_a_push_mode_dev_copy_is_written_byte_for_byte_reporting_its_sha256(tmp_path):
    message = write_published(tmp_path, PAGE, prepared())

    assert (tmp_path / "Library/example/Wide Pages.md").read_bytes() == PUBLISH_TEXT.encode()
    assert message == f"wrote Library/example/Wide Pages.md: sha256 {PUBLISH_SHA256} matches the dev copy"


def test_an_unchanged_library_leaves_its_repo_copy_untouched(tmp_path):
    copy = tmp_path / "Library/example/Wide Pages.md"
    copy.parent.mkdir(parents=True)
    copy.write_bytes(PUBLISH_TEXT.encode())
    os.utime(copy, (1_000_000_000, 1_000_000_000))

    message = write_published(tmp_path, PAGE, prepared())

    assert copy.stat().st_mtime == 1_000_000_000
    assert message == (
        f"Library/example/Wide Pages.md is unchanged: sha256 {PUBLISH_SHA256} matches the dev copy"
    )


def test_a_pull_mode_dev_copy_is_refused_writing_nothing(tmp_path):
    copy = tmp_path / "Library/example/Wide Pages.md"
    copy.parent.mkdir(parents=True)
    copy.write_text("The repo copy as it was.\n")

    with pytest.raises(Refused) as refusal:
        write_published(tmp_path, PAGE, prepared(mode="pull", text="The installed page.\n"))

    assert copy.read_text() == "The repo copy as it was.\n"
    assert str(refusal.value) == (
        "Library/example/Wide Pages is in pull mode in the space, so the Library "
        "Manager installed it over the dev copy. Wrote nothing: stop and tell the maintainer."
    )


def test_publish_text_that_doesnt_match_the_spaces_sha256_is_refused_writing_nothing(tmp_path):
    wrong = "0" * 64

    with pytest.raises(Refused) as refusal:
        write_published(tmp_path, PAGE, prepared(sha256=wrong))

    assert not (tmp_path / "Library/example/Wide Pages.md").exists()
    assert str(refusal.value) == (
        f"the publish text's sha256 here is {PUBLISH_SHA256}, but the space's is "
        f"{wrong}. Wrote nothing."
    )
