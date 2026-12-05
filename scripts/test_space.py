"""Tests for turning Runtime API responses into test-script passes and failures.

    python3 -m pytest scripts

The responses are the ones SilverBullet 3.0.1 sends, written out, so no
server is needed.
"""

import json

import pytest

from space import outcome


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
