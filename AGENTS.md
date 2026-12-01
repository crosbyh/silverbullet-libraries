# AGENTS.md

This repo distributes SilverBullet 3 libraries. `README.md` covers the human workflow, the frontmatter keys and installing. Read it before you change a library.

## Sources of truth

- **Library pages:** the source is the copy in the maintainer's SilverBullet space, at `Library/crosbyh/<Name>`. That copy carries `share.uri` and `share.mode: push`. The repo copy is a publish of it, byte-for-byte what `share.prepare` returns. Change libraries in the space, then republish. The next `Share: Page` overwrites any change made only in the repo.
- **Generated files:** `python3 scripts/libraries.py build` generates `Library/Repository/crosbyh.md` and the README table between the `libraries:` markers. To change them, change the library frontmatter or `repository.json`, then build.
- **Everything else** lives only in git: README prose, scripts, CI, and files listed under `files`.

## Changing or adding a library

You need a SilverBullet 3 runtime: the SilverBullet MCP server's `lua`, `write`, `edit`, `read` and `screenshot` tools. Space Lua can't be tested anywhere else, so without that runtime, report it and stop.

1. Load the space's `Space Lua` skill with the `help` tool. Before using any API, look it up with `spacelua.describe` or on docs.silverbullet.md.
2. Write the page in the space at `Library/crosbyh/<Name>`. A new page gets this frontmatter, the same as `Share: Page` would write:

   ```yaml
   share:
     uri: "https://github.com/crosbyh/silverbullet-libraries/blob/main/Library/crosbyh/<Name>.md"
     mode: push
   ```

3. Verify until all of these are clean:
   - the `write`/`edit` result reports a reload without errors
   - `space.lint("Library/crosbyh/<Name>")` returns `[]`
   - a `screenshot` of a page that uses the library shows it working

   Take screenshots one at a time. The runtime is shared, so parallel screenshots race each other.
4. Publish to the repo:
   - Write `share.prepare(name, space.readPage(name)).outgoing` to `Library/crosbyh/<Name>.md`.
   - Check that `crypto.sha256` of that text in the runtime equals `sha256sum` of the file.
5. Run `git pull --rebase`, `python3 scripts/libraries.py build`, then `python3 scripts/libraries.py check`. Commit and push once `check` reports zero errors.

## SilverBullet 3 rules that break older code

- `space-lua` and `space-style` blocks run only on pages under `Library/`.
- A block that calls `config.define`, `config.set` or `tag.define` needs a `-- boot: true` line.
- Content above or below every page is a `view.define` with `dock = "page-top"` or `"page-bottom"`. The v2 `hooks:renderTopWidgets` and `hooks:renderBottomWidgets` events are deprecated.
- Prefix everything a library adds with the namespace:
  - global table: `crosbyh<Name>`
  - config key: `crosbyh.<name>`
  - view name: `crosbyh.<name>`
  - CSS class: `crosbyh-<name>`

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
