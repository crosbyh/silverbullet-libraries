# AGENTS.md

This repo distributes SilverBullet 3 libraries. `README.md` covers the human workflow, the frontmatter keys and installing. Read it before you change a library.

## Sources of truth

- **Library pages:** the source is the copy in the maintainer's SilverBullet space, at `Library/crosbyh/<Name>`. That copy carries `share.uri` and `share.mode: push`. The repo copy is a publish of it, byte-for-byte what `share.prepare` returns. Change libraries in the space, then republish. The next `Share: Page` overwrites any change made only in the repo.
- **Generated files:** `python3 scripts/libraries.py build` generates `Library/Repository/crosbyh.md` and the README table between the `libraries:` markers. To change them, change the library frontmatter or `repository.json`, then build.
- **Everything else** lives only in git: README prose, scripts, test scripts, CI, and files listed under `files`.

## Changing or adding a library

You need a SilverBullet 3 runtime: the SilverBullet MCP server's `lua`, `write`, `edit`, `read` and `screenshot` tools. Space Lua can't be tested anywhere else, so without that runtime, report it and stop.

1. Load the space's `Space Lua` skill with the `help` tool. Before using any API, look it up with `spacelua.describe`. For SilverBullet's documentation or its own CSS, read its source at the server's version, which `system.getVersion()` starts with: `gh api "repos/silverbulletmd/silverbullet/contents/<path>?ref=<version>" -H "Accept: application/vnd.github.raw"`. Documentation is under `docs/`, such as `docs/Reference/Theming/Selectors/Data.md` (the selectors SilverBullet keeps stable), and styles are under `client/styles/`. docs.silverbullet.md renders in the browser, so fetching it returns an empty page.
2. Write the page in the space at `Library/crosbyh/<Name>`. A new page gets this frontmatter, which sets it up to publish here:

   ```yaml
   share:
     uri: "https://github.com/crosbyh/silverbullet-libraries/blob/main/Library/crosbyh/<Name>.md"
     mode: push
   ```

   Library files that aren't pages, such as fonts, go into the space with `space.writeFile(path, encoding.base64Decode(b64))`, sent through the Runtime API. Then check that `crypto.sha256(space.readFile(path))` in the runtime equals `sha256sum` of the repo file.

   For any behaviour you add or change, add or update the library's test script in git. See [Test scripts](#test-scripts).
3. Verify until all of these are clean:
   - the `write`/`edit` result reports a reload without errors
   - `space.lint("Library/crosbyh/<Name>")` returns `[]`
   - the library's test script, `tests/<Name>.lua`, passes: `python3 scripts/space.py test "<Name>"`
   - a `screenshot` of a page that uses the library shows it working. For a change to how pages look, follow `docs/agents/visual-checks.md`.

   Take screenshots one at a time. The runtime is shared, so parallel screenshots race each other.
4. Publish to the repo with `python3 scripts/space.py publish "<Name>"`, such as `publish "Wide Pages"` or `publish Fonts/IosevkaTerm`. It writes `Library/crosbyh/<Name>.md` from the dev copy's publish text, `share.prepare(name, space.readPage(name)).outgoing`, byte for byte, and checks its sha256 against the runtime's. It needs `SB_URL` and a token, as `space.py test` does: see [Test scripts](#test-scripts).
   - **Pull mode:** it refuses, writing nothing, when the dev copy is in pull mode. That means the Library Manager installed the page over the dev copy: stop and tell the maintainer.
   - **Other errors:** when the page isn't in the space, has no `share.uri`, or the sha256s differ, it writes nothing and exits 1. Its message says which.
   - **Library files:** it publishes only the page. Files that aren't pages are already in git, and step 2 says how to put them into the space.
   - **Without a token:** check that `share.prepare(name, space.readPage(name)).mode` is `"push"`. Write its `.outgoing` to `Library/crosbyh/<Name>.md`, then check that `crypto.sha256` of that text in the runtime equals `sha256sum` of the file.
5. Run `git pull --rebase`, `python3 scripts/libraries.py build`, then `python3 scripts/libraries.py check`. Commit and push once `check` reports zero errors.

## Changing the scripts

`scripts/test_libraries.py` is the pytest suite for the repo check. Each test builds a small repo of its own and runs the check on it. `scripts/test_space.py` covers `scripts/space.py` without a server: how it turns Runtime API responses into passes and failures, and when `publish` writes, leaves a repo copy unchanged or refuses. After changing a script, run `python3 -m pytest scripts`. Where pytest isn't installed, run `uv run --no-project --with pytest --with pyyaml python -m pytest scripts`. CI runs the suite on every push and pull request. These are pytest tests, not test scripts. Test scripts are the Lua files under `tests/`, apart from `tests/helpers.lua`.

## Test scripts

A test script checks one library's behaviour by running in the maintainer's space. Every library with testable behaviour gets one.

- **Where:** `tests/<Name>.lua`, where `<Name>` is the library's page name below `Library/crosbyh/`. For example, `tests/Breadcrumbs.lua` tests `Library/crosbyh/Breadcrumbs`, and `tests/Fonts/IosevkaTerm.lua` tests `Library/crosbyh/Fonts/IosevkaTerm`. Test scripts live only in git. They aren't published or installed.
- **Read-only:** a test script calls the library's public functions in its `crosbyh<Name>` table and reads what the library registered, such as its config keys, commands or tags. It never writes pages, changes configuration or calls external services, so running one leaves the space as it was.
- **Format:** copy `tests/Breadcrumbs.lua`. A test script holds its expectations, with any setup only it needs, and ends with its pass value. The helpers it calls, such as `expect` and `find`, and the `passed` counter live once in `tests/helpers.lua`, which is sent ahead of every test script. That file isn't a test script, so no library's test script can be named `helpers`. Review checks test scripts against the rules in `CODING_STANDARDS.md`.
- **Run:** `python3 scripts/space.py test` runs every test script, and `python3 scripts/space.py test "Wide Pages"` runs the named ones. Name a script by its path below `tests/`, without `.lua`, such as `Fonts/IosevkaTerm`. It sends `tests/helpers.lua` and then each file, unchanged, to the maintainer's space through SilverBullet's Runtime API. It tests the library code loaded in the space, which is the dev copy, so run it after your change is in the space.
  - **Setup:** set `SB_URL` to the maintainer's space URL, path included. The `silverbullet` skill names it. The token comes from `SB_TOKEN`, or else from `~/.netrc`, as the password for the URL's host. Never commit either.
  - **Pass:** the line starts `ok` and shows the pass value, for example `ok    Breadcrumbs: 5 expectations pass`.
  - **Failure:** the line starts `FAIL` and names the test script. A failed expectation shows its assert error, for example `FAIL  Breadcrumbs: Assertion failed: a nested page name gives one prefix per level, in order: got {…}, expected {…}`. Any other Lua error, either in the test script or in the library, also counts as a failure, and so does an HTTP or sign-in error, such as `HTTP 401: Unauthorized`. A script that returns no pass value fails too.
  - It exits 1 if any test script fails, or 2 if it can't start, such as when `SB_URL` or the token is missing.
  - **Without a token:** send `tests/helpers.lua` followed by the test script, both unchanged, as one `code` to the `lua` tool with `space: "Crosmos"`. Without the helpers first, the script fails with an error such as `attempt to call a nil value (global 'expect')`. A pass is the pass value, for example `{"result":"Breadcrumbs: 5 expectations pass"}`. A failure is an error such as `Lua error: Assertion failed: …`, followed by an "As an expression it failed with" line, which you can ignore.
- **Not in CI:** CI has no SilverBullet runtime, so a test script runs only when an agent runs it.

## SilverBullet 3 rules that break older code

- `space-lua` and `space-style` blocks run only on pages under `Library/`.
- A block that calls `config.define`, `config.set` or `tag.define` needs a `-- boot: true` line.
- Content above or below every page is a `view.define` with `dock = "page-top"` or `"page-bottom"`. The v2 `hooks:renderTopWidgets` and `hooks:renderBottomWidgets` events are deprecated.
- Prefix what a library adds with the namespace:
  - global table: `crosbyh<Name>`
  - config key: `crosbyh.<name>`
  - view name: `crosbyh.<name>`
  - CSS class or variable: `crosbyh-<feature>`, such as `crosbyh-wide` and `--crosbyh-wide-width`
- Names people type, such as tags and slash commands, come from the spec and go unprefixed: `#wide`, `/tc`.
- Entries a library adds under SilverBullet's own keys, such as a tag (`tags.wide`) or a font (`fonts.available.iosevka-term`), use the spec's name unprefixed. The prefix is for keys the library defines itself.

## Git

- Keep the repo-local commit identity that's already configured.
- Push over SSH (`git@github.com:crosbyh/silverbullet-libraries.git`). The maintainer's `gh` token has no `workflow` scope, so GitHub refuses HTTPS pushes that touch `.github/workflows/`.
- `Share: Page` and CI both commit to `main`, so start every change with `git pull --rebase`.

## Agent skills

### Issue tracker

Issues and specs live in GitHub Issues on crosbyh/silverbullet-libraries, managed with `gh`. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default labels: needs-triage, needs-info, ready-for-agent, ready-for-human, wontfix. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
