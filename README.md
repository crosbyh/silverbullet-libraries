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

## Change or add a library

This section is for maintaining the repo. Agents follow [AGENTS.md](AGENTS.md) instead.

### How it fits together

```
Library/crosbyh/<Name>.md        a library page (tagged meta/library)
Library/crosbyh/<Name>/...       extra files that a library lists under `files`
Library/Repository/crosbyh.md    the repository page (generated: don't edit it)
templates/Example.md             a starting point for new libraries (not listed in the repository page)
tests/<Name>.lua                 a library's test script, which agents run against your space (CI doesn't)
tests/helpers.lua                helpers sent ahead of every test script
repository.json                  repo, branch, namespace and author for the generator
scripts/libraries.py             `check` and `build`
scripts/space.py                 `test` and `load`: run the test scripts against your space, and load a library into it from this checkout (need SB_URL and a token)
scripts/test_libraries.py        pytest tests for `check`, which CI runs
scripts/test_space.py            pytest tests for `test` and `load`, which CI runs
```

Repo paths match space paths. The page `Library/crosbyh/Breadcrumbs` is stored as `Library/crosbyh/Breadcrumbs.md` and installs to the same page in every space.

**This repo is the source of every library.** Your own space follows it like anyone else's: its libraries are installed from here and updated through the Library Manager. Change a library here, in git, then load it into your space to try it before you push. Updates and loads replace the installed library pages in your space, so make changes in git: an update asks before it replaces a page you've edited in your space, and `load` refuses. [ADR-0003](docs/adr/0003-repo-is-the-source.md) records why.

### Working with an agent

Changes are usually made by an agent, such as Claude Code, following [AGENTS.md](AGENTS.md). A change goes like this:

1. **Ask.** Describe the change, or file it as a GitHub issue and point the agent at it. Bigger work becomes a spec issue with one ticket per change.
2. **The agent changes the library in git** and loads it into your space, so the new version is live there before anything is pushed. It runs the library's test script and checks pages with screenshots.
3. **Try it.** When there's something to look at, the agent writes a demo page under `Tests/` in your space and links it. If your browser still shows the old version, run `System: Reload`. Demo pages stay until you delete them. Until the push, the Library Manager offers the repo's older version of that library as an update: clicking **Update** would put it back.
4. **Push or drop.** The agent pushes only when you say so. After the push your space already has the new version, and other spaces get it through **Check for updates**. To drop the change, say so: the agent puts the repo's version back in your space.

**If `load` refuses** because you edited a library page in your space, nothing was written. Copy any edits you want to keep into git, or ask the agent to. Then **Remove** the library in the Library Manager and load it again.

### One-time setup

`space.py` reaches your space through SilverBullet's Runtime API, which must be enabled on the server, with an API token for the space.

1. Set `SB_URL` to your space's URL, path included, such as `https://notes.example.com/myspace`.
2. Put the token in `SB_TOKEN`, or in `~/.netrc` as the password for the URL's host. Keep both out of the repo.
3. Add the repository page to your space's Library Manager, as in [Install a library](#install-a-library), and install the libraries you use.

### Add a library

1. Copy [`templates/Example.md`](templates/Example.md) to `Library/crosbyh/<Name>.md`. Its frontmatter starts:
   ```yaml
   ---
   name: Library/crosbyh/<Name>   # must equal the page name; it decides where the library installs
   tags: meta/library
   description: One sentence for the Library Manager.
   ---
   ```
   Optional keys: `files`, `requires`, `website` and `author` (defaults to the author in `repository.json`).
2. Write the library on that page. Some rules:
   - Any `space-lua` block that calls `config.define`, `config.set` or `tag.define` needs a `-- boot: true` line.
   - Name what the library adds after it: a global table `crosbyh<Name>`, config keys `crosbyh.<name>`, CSS classes and variables `crosbyh-<feature>`. Names people type, such as tags (`#wide`) and slash commands (`/tc`), go unprefixed.
3. Load it into your space with `python3 scripts/space.py load "<Name>"`. It installs the page and its files from your checkout, the way the Library Manager installs them, and makes the library live. Try it there, and check the page with **Workbench → Maintenance** or `space.lint("Library/crosbyh/<Name>")`. `python3 scripts/space.py test "<Name>"` runs its test script. Load again after each change.
4. Run `git pull --rebase` and load the library once more, then commit and push. CI regenerates the repository page and the table above, commits them, and runs the checks. The library is now installable, and your space's copy already matches it.

### Change a library

Edit its page in git, then follow steps 3 and 4 above. People who installed it get the change through **Check for updates**. To drop a change you've loaded, `git restore` the page and load it again, or **Update** the library in the Library Manager. For a library that was never pushed, **Remove** it instead.

### Extra files and requirements

- **`files`** lists paths relative to the library page's folder. On install, SilverBullet copies them next to the page, and `load` does the same. They can be pages, `.plug.js` plugs, fonts, and so on.
- **`requires`** lists other libraries to install first. For a library in this repo, use a relative path such as `Other.md`. For anyone else's library, use its full URI. `load` doesn't install them, so install them first.

### Checks

`python3 scripts/libraries.py check` (needs PyYAML) runs on every push and pull request. It fails on these:

- a `name` that doesn't match the page path
- a missing `files` entry, or one that points outside the library's folder
- a bad relative `requires` entry
- a repository page or README table that is out of date (fix it with `python3 scripts/libraries.py build`)

It warns about these: a missing `description`, an unquoted frontmatter value that YAML cuts short at ` #`, leftover `share.*` keys, boot-time calls without `-- boot: true`, and files that no library ships.

`check` and `space.py` have their own tests: `python3 -m pytest scripts` (needs pytest and PyYAML), which CI runs too.

### Test an install

Your space installs from this repo like anyone else's, so its Library Manager tests the real thing: **Remove** a library, then **Install** it again. `load` writes the same page an install of that version writes.

### Later

- **Pinned versions:** `ghr:crosbyh/silverbullet-libraries@<tag>/<asset>` URIs install from GitHub release assets. This needs a release workflow.
- **Announcing:** post in the community forum's [Plugs & Libraries](https://community.silverbullet.md/c/plugs-libraries/14) category.

## License

[MIT](LICENSE)
