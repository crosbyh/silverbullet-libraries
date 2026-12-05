#!/usr/bin/env python3
"""Run things against the maintainer's SilverBullet space.

    python3 scripts/space.py test                 # run every test script
    python3 scripts/space.py test "Wide Pages"    # run the named ones
    python3 scripts/space.py publish "Wide Pages" # publish a library's dev copy

Each test script, tests/<Name>.lua, is sent unchanged to the space's Runtime
API, after the shared helpers in tests/helpers.lua, and runs there. <Name> is
the library's page name below Library/<namespace>/, such as Fonts/IosevkaTerm.
It prints each pass value or failure, and exits 1 if any test script fails, 2
if it can't start.

`publish` writes Library/<namespace>/<Name>.md from the dev copy's publish
text, what a publish of it from the space sends, byte for byte, and checks its
sha256 against the space's. It exits 1 when it writes nothing because of the
space: the dev copy isn't in push mode, isn't there, or the sha256s differ.

The space comes from the environment: SB_URL is its URL, path included (such
as https://notes.example.com/myspace), and SB_TOKEN an API token for it.
Without SB_TOKEN, the token is the password for SB_URL's host in ~/.netrc.
"""

import hashlib
import html
import http.client
import json
import netrc
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from http import HTTPStatus
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
HELPERS = TESTS / "helpers.lua"
NAMESPACE = json.loads((ROOT / "repository.json").read_text())["namespace"]
# Lua that returns what a publish of the dev copy `name` would send
PREPARE = """
local name = {name}
if not space.pageExists(name) then
  error("there's no page " .. name .. " in the space")
end
local text = space.readPage(name)
local settings = index.extractFrontmatter(text).frontmatter.share
if type(settings) ~= "table" or not settings.uri then
  error(name .. " has no share.uri, so it isn't a dev copy. Stop and tell the maintainer.")
end
local prepared = share.prepare(name, text)
return {{mode = prepared.mode, outgoing = prepared.outgoing,
  sha256 = crypto.sha256(prepared.outgoing)}}
"""
HTML_TITLE = re.compile(r"<title>(.*?)</title>", re.I | re.S)
# Seconds to wait for a response. The server gives a script 30 by default,
# after waiting up to 5 for its index to catch up.
TIMEOUT = 60


class Outcome(NamedTuple):
    passed: bool
    message: str


class Space(NamedTuple):
    url: str
    token: str


class Prepared(NamedTuple):
    """What a publish of a dev copy sends, as the space returned it."""

    mode: str
    outgoing: str
    sha256: str

    @classmethod
    def from_result(cls, result):
        """The Prepared in a Runtime API result, else SpaceError naming what came back."""
        if isinstance(result, dict) and all(isinstance(result.get(f), str) for f in cls._fields):
            return cls(**{f: result[f] for f in cls._fields})
        raise SpaceError(
            f"the space returned {json.dumps(result)[:300]}, "
            "not a dev copy's mode, publish text and sha256"
        )


class CantStart(Exception):
    pass


class Refused(Exception):
    """A publish that would be wrong, so nothing was written."""


class SpaceError(Exception):
    """The space gave no result: the server's message, or why there was no response."""


class NoRedirects(urllib.request.HTTPRedirectHandler):
    """Fail on a redirect: following one would send the token on to wherever it points."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OPENER = urllib.request.build_opener(NoRedirects)


def outcome(status, body):
    """The Outcome of a test script, from the Runtime API's response to it."""
    try:
        result = lua_result(status, body)
    except SpaceError as e:
        return Outcome(False, str(e))
    if isinstance(result, str):
        return Outcome(True, result)
    return Outcome(False, f"returned {json.dumps(result)}, not a pass value")


def lua_result(status, body):
    """The `result` of a Runtime API response, else SpaceError with the server's message."""
    response = json_object(body)
    if status == 200 and "result" in response:
        return response["result"]
    error = response.get("error")
    if not isinstance(error, str) or not error:
        error = server_message(status, body)
    elif response.get("code") == "script_error":
        # The Lua threw: a failed assert, or any other Lua error
        raise SpaceError(error)
    raise SpaceError(f"HTTP {status}: {error}" if error else f"HTTP {status}")


def json_object(body):
    """`body` read as a JSON object, or {} when it's anything else."""
    try:
        value = json.loads(body)
    except ValueError:
        return {}
    return value if isinstance(value, dict) else {}


def server_message(status, body):
    """What a response says, read as text: an HTML page's title, else the body."""
    title = HTML_TITLE.search(body)
    text = html.unescape(title.group(1)).strip() if title else body.strip()
    if text:
        return text
    try:
        return HTTPStatus(status).phrase
    except ValueError:
        return ""


def space_from_environment():
    """The Space that SB_URL and SB_TOKEN, or ~/.netrc, name."""
    url = os.environ.get("SB_URL", "").rstrip("/")
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise CantStart(
            "set SB_URL to the space's URL, path included, such as "
            "https://notes.example.com/myspace"
        )
    token = os.environ.get("SB_TOKEN")
    if token:
        return Space(url, token)
    host = parts.hostname
    try:
        entry = netrc.netrc().authenticators(host)
    except FileNotFoundError:
        entry = None
    except netrc.NetrcParseError as e:
        raise CantStart(f"can't read ~/.netrc: {e}")
    if not entry or not entry[2]:
        raise CantStart(
            f"no token for {host}: set SB_TOKEN, or put the token in ~/.netrc "
            f"as the password for machine {host}"
        )
    return Space(url, entry[2])


def post_lua(space, code):
    """(status, body) of the Runtime API's response to running `code`, bytes of Lua."""
    request = urllib.request.Request(
        f"{space.url}/.runtime/lua_script",
        data=code,
        method="POST",
        headers={
            "Authorization": f"Bearer {space.token}",
            "Content-Type": "text/plain; charset=utf-8",
            # Run against the space as it is after a recent write, like the lua tool
            "X-Await-Index": "1",
        },
    )
    try:
        with OPENER.open(request, timeout=TIMEOUT) as response:
            status, body = response.status, response.read()
    except urllib.error.HTTPError as e:
        if 300 <= e.code < 400:
            raise SpaceError(f"HTTP {e.code}: redirected to {e.headers.get('Location')}")
        status, body = e.code, e.read()
    except (OSError, http.client.HTTPException) as e:
        raise SpaceError(f"no response from {space.url}: {getattr(e, 'reason', e)}")
    return status, body.decode("utf-8", "replace")


def run_script(space, code):
    """The Outcome of running `code`, the helpers and a test script as bytes, in the space."""
    try:
        return outcome(*post_lua(space, code))
    except SpaceError as e:
        return Outcome(False, str(e))


def write_published(root, page, prepared):
    """What publishing `page` did: wrote its repo copy, under `root`, from the
    Prepared publish text, or left it unchanged. Raises Refused, writing
    nothing, when the dev copy isn't in push mode or the sha256s differ."""
    if prepared.mode != "push":
        raise Refused(
            f"{page} is in {prepared.mode} mode in the space, so the Library Manager "
            "installed it over the dev copy. Wrote nothing: stop and tell the maintainer."
        )
    data = prepared.outgoing.encode("utf-8")
    sha256 = hashlib.sha256(data).hexdigest()
    if sha256 != prepared.sha256:
        raise Refused(
            f"the publish text's sha256 here is {sha256}, but the space's is "
            f"{prepared.sha256}. Wrote nothing."
        )
    repo_path = f"{page}.md"
    file = root / repo_path
    if file.is_file() and file.read_bytes() == data:
        return f"{repo_path} is unchanged: sha256 {sha256} matches the dev copy"
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(data)
    return f"wrote {repo_path}: sha256 {sha256} matches the dev copy"


def lua_string(text):
    """`text` as a Lua string literal."""
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    return '"' + escaped.replace("\n", "\\n").replace("\r", "\\r") + '"'


def publish(names):
    if len(names) != 1:
        raise CantStart('name one library to publish, such as "Wide Pages"')
    name = names[0]
    if name.startswith("Library/") or name.endswith(".md") or ".." in name.split("/"):
        raise CantStart(
            f"give the library's page name below Library/{NAMESPACE}/, without .md, "
            'such as "Wide Pages" or Fonts/IosevkaTerm'
        )
    page = f"Library/{NAMESPACE}/{name}"
    space = space_from_environment()
    try:
        code = PREPARE.format(name=lua_string(page)).encode("utf-8")
        prepared = Prepared.from_result(lua_result(*post_lua(space, code)))
        print(write_published(ROOT, page, prepared))
    except (SpaceError, Refused) as e:
        print(f"error: {e}")
        return 1
    return 0


def find_test_scripts(names):
    """{name: path} of the named test scripts, or of all of them."""
    available = {
        path.relative_to(TESTS).with_suffix("").as_posix(): path
        for path in sorted(TESTS.rglob("*.lua"))
        if path != HELPERS
    }
    if not available:
        raise CantStart(f"no test scripts in {TESTS.relative_to(ROOT)}/")
    missing = [name for name in names if name not in available]
    if missing:
        raise CantStart(
            f"no test script named {', '.join(missing)}. "
            f"There are: {', '.join(available)}"
        )
    return {name: available[name] for name in names} if names else available


def run_tests(names):
    scripts = find_test_scripts(names)
    space = space_from_environment()
    helpers = HELPERS.read_bytes()
    failed = 0
    for name, path in scripts.items():
        ran = run_script(space, helpers + b"\n" + path.read_bytes())
        if ran.passed:
            print(f"ok    {ran.message}")
        else:
            failed += 1
            print(f"FAIL  {name}: {ran.message}")
    print(f"{len(scripts)} test script{'' if len(scripts) == 1 else 's'}, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    commands = {"test": run_tests, "publish": publish}
    if len(sys.argv) < 2 or sys.argv[1] not in commands:
        print(__doc__.strip())
        sys.exit(2)
    try:
        sys.exit(commands[sys.argv[1]](sys.argv[2:]))
    except CantStart as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(2)
