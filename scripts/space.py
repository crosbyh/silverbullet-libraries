#!/usr/bin/env python3
"""Run things against the maintainer's SilverBullet space.

    python3 scripts/space.py test                 # run every test script
    python3 scripts/space.py test "Wide Pages"    # run the named ones
    python3 scripts/space.py load "Wide Pages"    # load a library into the space

Each test script, tests/<Name>.lua, is sent unchanged to the space's Runtime
API, after the shared helpers in tests/helpers.lua, and runs there. <Name> is
the library's page name below Library/<namespace>/, such as Fonts/IosevkaTerm.
It prints each pass value or failure, and exits 1 if any test script fails, 2
if it can't start.

`load` installs Library/<namespace>/<Name>.md from this checkout, with the
files it lists, into the space, as the Library Manager installs a library.
Then it reboots the space's runtime client, so the library's Lua and styles
are live, and checks the sha256s of what the space wrote against the repo's.
It refuses, writing nothing, when the page in the space isn't an installed
copy from this repo, or was edited there after it was installed or loaded. It
exits 1 when it refuses or the space reports an error.

The space comes from the environment: SB_URL is its URL, path included (such
as https://notes.example.com/myspace), and SB_TOKEN an API token for it.
Without SB_TOKEN, the token is the password for SB_URL's host in ~/.netrc.
"""

import base64
import hashlib
import html
import http.client
import json
import netrc
import os
import posixpath
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from http import HTTPStatus
from pathlib import Path
from typing import NamedTuple

import yaml

from libraries import CONFIG, FRONTMATTER, outside_folder, uri_for

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
HELPERS = TESTS / "helpers.lua"
NAMESPACE = CONFIG["namespace"]
# Lua that reports what the space has at the page `name`
STATUS = """
local name = {name}
if not space.pageExists(name) then
  return {{exists = false}}
end
local ok, status = pcall(share.status, name)
if not ok then
  return {{exists = true}}
end
return {{exists = true, uri = status.uri, mode = status.mode, state = status.state}}
"""
# Lua that writes one of a library's files
WRITE_FILE = """
space.writeFile({path}, encoding.base64Decode("{data}"))
return true
"""
# Lua that installs a library's page as the Library Manager does, makes it
# live, and returns the sha256s of the page and its files as the space has them
WRITE_PAGE = """
local name = {name}
share.installInfo({{page = name, uri = {uri}, text = share.cleanFrontmatter({text})}})
system.reboot()
local written = {{crypto.sha256(share.cleanFrontmatter(space.readPage(name)))}}
for _, path in ipairs({{{paths}}}) do
  table.insert(written, crypto.sha256(space.readFile(path)))
end
return written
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


class Existing(NamedTuple):
    """What the space has at the page `load` would write, as `share.status` reports it."""

    exists: bool
    uri: str | None = None
    mode: str | None = None
    state: str | None = None

    @classmethod
    def from_result(cls, result):
        """The Existing in a Runtime API result, else SpaceError naming what came back."""
        if isinstance(result, dict) and isinstance(result.get("exists"), bool):
            return cls(result["exists"], result.get("uri"), result.get("mode"), result.get("state"))
        raise SpaceError(f"the space returned {json.dumps(result)[:300]}, not what it has at the page")


class Upload(NamedTuple):
    """What `load` sends for one library, read from the repo."""

    page: str  # the page name, such as Library/crosbyh/Fonts/IosevkaTerm
    uri: str  # the URI the Library Manager installs it from
    text: str
    files: dict  # {space path: bytes} of the files it lists


class CantStart(Exception):
    pass


class Refused(Exception):
    """A load that would overwrite what it shouldn't, so nothing was written."""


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


def run_lua(space, code):
    """The result of running `code`, a str of Lua, in the space, else SpaceError."""
    return lua_result(*post_lua(space, code.encode("utf-8")))


def run_script(space, code):
    """The Outcome of running `code`, the helpers and a test script as bytes, in the space."""
    try:
        return outcome(*post_lua(space, code))
    except SpaceError as e:
        return Outcome(False, str(e))


def check_replaceable(page, existing):
    """Raises Refused unless `load` may write `page` over what the space has there."""
    if not existing.exists:
        return
    # An install from the repository page or the README table has exactly this URI
    installed = existing.uri == uri_for(f"{page}.md") and existing.mode == "pull"
    if not installed or existing.state == "unknown":
        settings = f"share.uri {existing.uri or 'none'}, share.mode {existing.mode or 'none'}"
        if existing.state == "unknown":
            settings += ", no share.hash"
        raise Refused(
            f"{page} in the space isn't an installed copy from this repo ({settings}). "
            "Wrote nothing: stop and tell the maintainer."
        )
    if existing.state != "unchanged":
        raise Refused(
            f"{page} was edited in the space after it was installed or loaded: its "
            "share.hash doesn't match its text. Wrote nothing: stop and tell the "
            "maintainer, so those edits aren't lost."
        )


def library_upload(root, name):
    """The Upload of the library `name`, from the repo at `root`."""
    path = f"Library/{NAMESPACE}/{name}.md"
    if not (root / path).is_file():
        raise CantStart(f"there's no library page {path} in the repo")
    text = (root / path).read_bytes().decode("utf-8")
    # Like an install, the files go next to the page: relative to its folder
    folder = posixpath.dirname(path)
    files = {}
    for entry in listed_files(path, text):
        if outside_folder(entry):
            raise CantStart(f"{path} lists {entry}, which is outside {folder}/")
        target = posixpath.join(folder, entry)
        if not (root / target).is_file():
            raise CantStart(f"{path} lists {entry}, but the repo has no {target}")
        files[target] = (root / target).read_bytes()
    return Upload(path.removesuffix(".md"), uri_for(path), text, files)


def listed_files(path, text):
    """The paths under `files` in the frontmatter of `text`, the page at `path`."""
    match = FRONTMATTER.match(text)
    try:
        frontmatter = yaml.safe_load(match.group(1)) if match else {}
    except yaml.YAMLError:
        frontmatter = None
    files = frontmatter.get("files", []) if isinstance(frontmatter, dict) else None
    if not isinstance(files, list) or not all(isinstance(f, str) for f in files):
        raise CantStart(
            f"{path}: `files` isn't a list of paths. Run python3 scripts/libraries.py check"
        )
    return files


def check_loaded(upload, result):
    """What `load` wrote, given the sha256s the space reports for the page and
    then each file, in the Upload's order. Raises SpaceError when they don't
    match the repo's."""
    paths = [f"{upload.page}.md", *upload.files]
    in_repo = [
        hashlib.sha256(data).hexdigest()
        for data in [upload.text.encode("utf-8"), *upload.files.values()]
    ]
    files = f"{len(upload.files)} file{'' if len(upload.files) == 1 else 's'}"
    if not isinstance(result, list) or len(result) != len(paths):
        raise SpaceError(
            f"the space returned {json.dumps(result)[:300]}, "
            f"not the sha256s of the page and {files} it wrote"
        )
    for path, repo_sha256, space_sha256 in zip(paths, in_repo, result):
        if repo_sha256 != space_sha256:
            raise SpaceError(
                f"after loading, the space's {path} has sha256 {space_sha256}, "
                f"but the repo's has {repo_sha256}"
            )
    loaded = f" and {files}" if upload.files else ""
    return f"loaded {upload.page}{loaded}: the space has the repo's bytes, by sha256"


def lua_string(text):
    """`text` as a Lua string literal."""
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    return '"' + escaped.replace("\n", "\\n").replace("\r", "\\r") + '"'


def load(names):
    if len(names) != 1:
        raise CantStart('name one library to load, such as "Wide Pages"')
    name = names[0]
    if name.startswith("Library/") or name.endswith(".md") or ".." in name.split("/"):
        raise CantStart(
            f"give the library's page name below Library/{NAMESPACE}/, without .md, "
            'such as "Wide Pages" or Fonts/IosevkaTerm'
        )
    upload = library_upload(ROOT, name)
    space = space_from_environment()
    try:
        existing = run_lua(space, STATUS.format(name=lua_string(upload.page)))
        check_replaceable(upload.page, Existing.from_result(existing))
        for path, data in upload.files.items():
            data = base64.b64encode(data).decode("ascii")
            run_lua(space, WRITE_FILE.format(path=lua_string(path), data=data))
        written = run_lua(space, WRITE_PAGE.format(
            name=lua_string(upload.page),
            uri=lua_string(upload.uri),
            text=lua_string(upload.text),
            paths=", ".join(lua_string(path) for path in upload.files),
        ))
        print(check_loaded(upload, written))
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
    commands = {"test": run_tests, "load": load}
    if len(sys.argv) < 2 or sys.argv[1] not in commands:
        print(__doc__.strip())
        sys.exit(2)
    try:
        sys.exit(commands[sys.argv[1]](sys.argv[2:]))
    except CantStart as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(2)
