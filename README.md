# SilverBullet libraries

[SilverBullet](https://silverbullet.md) 3 libraries by Crosby Hayton, for SilverBullet Server and Desktop. They use SilverBullet's built-in [library system](https://docs.silverbullet.md/Reference/Concepts/Library): you install and update them from inside SilverBullet, with nothing to download by hand.

## Install a library

**Add the whole repository** to browse everything here in the Library Manager:

1. Open **Workbench → Libraries** and click **Add repository…**.
2. Enter this URI:
   ```
   github:crosbyh/silverbullet-libraries@main/Library/Repository/crosbyh.md
   ```
3. Save it as `Library/Repository/crosbyh`.

The libraries then appear under **Available**. Click **Install** on the ones you want.

**Install a single library:** run `Library: Install` (or click **Install…** in the Library Manager) and paste the library's URI from the table below.

**Keep libraries updated:** click **Check for updates** in the Library Manager, then **Update** or **Update all**. If you edited an installed library, SilverBullet asks before it overwrites your changes. **Remove** takes a library out again.

## Libraries

<!-- libraries:start -->
| Library | Description | Install URI |
| --- | --- | --- |
| [Breadcrumbs](Library/crosbyh/Breadcrumbs.md) | Shows the current page's path as clickable breadcrumbs at the top of every page. | `github:crosbyh/silverbullet-libraries@main/Library/crosbyh/Breadcrumbs.md` |
| [IosevkaTerm](Library/crosbyh/Fonts/IosevkaTerm.md) | Adds Iosevka Term, a narrow monospace font, to the fonts you can choose in Configuration → Appearance. | `github:crosbyh/silverbullet-libraries@main/Library/crosbyh/Fonts/IosevkaTerm.md` |
| [Timecode](Library/crosbyh/Timecode.md) | Adds a /tc slash command that inserts the current time as a bold label, for logging when things happen. | `github:crosbyh/silverbullet-libraries@main/Library/crosbyh/Timecode.md` |
| [Wide Pages](Library/crosbyh/Wide%20Pages.md) | Gives pages tagged #wide a wider text column, with tables at their natural width. | `github:crosbyh/silverbullet-libraries@main/Library/crosbyh/Wide%20Pages.md` |
<!-- libraries:end -->

## Add a library

This section is for maintaining the repo. Agents follow [AGENTS.md](AGENTS.md) instead.

### How it fits together

```
Library/crosbyh/<Name>.md        a library page (tagged meta/library)
Library/crosbyh/<Name>/...       extra files that a library lists under `files`
Library/Repository/crosbyh.md    the repository page (generated: don't edit it)
templates/Example.md             a starting point for new libraries (not published)
tests/<Name>.lua                 a library's test script, which agents run against your space (CI doesn't)
tests/helpers.lua                helpers sent ahead of every test script
repository.json                  repo, branch, namespace and author for the generator
scripts/libraries.py             `check` and `build`
scripts/space.py                 `test` and `publish`: run the test scripts against your space, and publish a dev copy (need SB_URL and a token)
scripts/test_libraries.py        pytest tests for `check`, which CI runs
scripts/test_space.py            pytest tests for `test` and `publish`, which CI runs
```

Repo paths match space paths. The page `Library/crosbyh/Breadcrumbs` is stored as `Library/crosbyh/Breadcrumbs.md` and installs to the same page in other spaces.

You write and test a library in your own SilverBullet space, then publish it here with `Share: Page`. **Edit library pages in the space, not in the repo:** the next `Share: Page` replaces the repo copy with the space's version. Everything else lives in git: this README, the scripts, test scripts, CI, and any files a library ships.

### One-time setup in your space

1. The GitHub share won't push without a commit identity. Add it to the user block on `Library/Config`:
   ```lua
   config.set("github.name", "Crosby Hayton")
   config.set("github.email", "git@crosbyhayton.com")
   ```
2. The first `Share: Page` shows a device code, which you enter at github.com. The token is kept only on that device (`Credentials: List`, `Credentials: Clear`). Prefer this to putting a `github.token` on a page: if your space syncs to a Git remote, the token gets committed there.

### Create and publish a library

1. In your space, create a page at `Library/crosbyh/<Name>`. [`templates/Example.md`](templates/Example.md) is a template you can paste in. Start it with:
   ```yaml
   ---
   name: Library/crosbyh/<Name>   # must equal the page name; it decides where the library installs
   tags: meta/library
   description: One sentence for the Library Manager.
   ---
   ```
   Optional keys: `files`, `requires`, `website` and `author` (defaults to the author in `repository.json`).
2. Write the library on that page. It runs as you type because it's under `Library/`. Some rules:
   - Any `space-lua` block that calls `config.define`, `config.set` or `tag.define` needs a `-- boot: true` line.
   - Name what the library adds after it: a global table `crosbyh<Name>`, config keys `crosbyh.<name>`, CSS classes and variables `crosbyh-<feature>`. Names people type, such as tags (`#wide`) and slash commands (`/tc`), go unprefixed.
   - Check the page with **Workbench → Maintenance** or `space.lint("Library/crosbyh/<Name>")`.
3. Run `Share: Page` and choose **Github file**. Enter `crosbyh/silverbullet-libraries` as the repo and `main` as the branch. Keep the default file path, `Library/crosbyh/<Name>.md`. Then enter a commit message.
4. CI regenerates the repository page and the table above, commits them, and runs the checks. The library is now installable.

Your own copy now has `share.mode: push`. The Library Manager marks it **dev mode** and leaves it alone: it won't update it or offer to remove it.

### Update a library

Edit the page in your space and run `Share: Page` again (Ctrl/Cmd-P). People who installed it get the change through **Check for updates**.

### Extra files and requirements

- **`files`** lists paths relative to the library page's folder. On install, SilverBullet copies them next to the page. They can be pages, `.plug.js` plugs, fonts, and so on. `Share: Page` pushes only the page itself, so commit these files with git. Run `git pull --rebase` first, because `Share: Page` and CI commit straight to GitHub.
- **`requires`** lists other libraries to install first. For a library in this repo, use a relative path such as `Other.md`. For anyone else's library, use its full URI.

### Checks

`python3 scripts/libraries.py check` (needs PyYAML) runs on every push and pull request. It fails on these:

- a `name` that doesn't match the page path
- a missing `files` entry, or one that points outside the library's folder
- a bad relative `requires` entry
- a repository page or README table that is out of date (fix it with `python3 scripts/libraries.py build`)

It warns about these: a missing `description`, an unquoted frontmatter value that YAML cuts short at ` #`, leftover `share.*` keys, boot-time calls without `-- boot: true`, and files that no library ships.

The check and the test-script runner have their own tests: `python3 -m pytest scripts` (needs pytest and PyYAML), which CI runs too.

### Test an install

Install into a space that doesn't have your dev copy, such as a scratch SilverBullet Desktop space. Installing into your own space fails with "Page already exists", which is expected.

### Later

- **Pinned versions:** `ghr:crosbyh/silverbullet-libraries@<tag>/<asset>` URIs install from GitHub release assets. This needs a release workflow.
- **Publishing many at once:** the experimental [Share Collections](https://github.com/silverbulletmd/silverbullet-libraries/blob/main/Library/silverbulletmd/Share%20Collections.md) library adds `Share: All Changed`.
- **Announcing:** post in the community forum's [Plugs & Libraries](https://community.silverbullet.md/c/plugs-libraries/14) category.

## License

[MIT](LICENSE)
