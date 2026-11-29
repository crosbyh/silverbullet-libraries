# Developing

How a library goes from your space to this repository, and from here into other people's spaces. This follows SilverBullet's own docs: [Library Development](https://docs.silverbullet.md/Development/Library%20Development), [Library](https://docs.silverbullet.md/Reference/Concepts/Library), [Repository](https://docs.silverbullet.md/Reference/Concepts/Repository) and [Share](https://docs.silverbullet.md/Features/Share).

## Layout

```
Library/crosbyh/<Name>.md        a library page (tagged meta/library)
Library/crosbyh/<Name>/...       extra files that a library lists under `files`
Library/Repository/crosbyh.md    the repository page (generated: don't edit it)
repository.json                  repo, branch, namespace and author for the generator
scripts/libraries.py             `check` and `build`
```

Repo paths match space paths. The page `Library/crosbyh/Foo` is stored as the file `Library/crosbyh/Foo.md` and installs to the same page in other spaces. SilverBullet's own [silverbullet-libraries](https://github.com/silverbulletmd/silverbullet-libraries) repo uses this layout too.

## Who owns what

- **Library pages are edited in the space** (Crosmos) and published with `Share: Page`. Don't edit them in this repo: the next `Share: Page` overwrites the repo copy with the space's version.
- **Everything else lives in git:** the README, the repository page, files listed under `files`, the scripts and CI.

## One-time setup in the space

1. The GitHub share provider won't push without a commit identity. Add it to the user block on `Library/Config`:

   ```lua
   config.set("github.name", "Crosby Hayton")
   config.set("github.email", "git@crosbyhayton.com")
   ```

2. The first `Share: Page` shows a device code, which you enter at github.com. The token is kept on that device only (`Credentials: List`, `Credentials: Clear`). Prefer this to a `github.token` in config: Crosmos syncs its pages to lab/silverbullet with Git Sync, so a token on a page would be committed there.

## Publish a new library

1. In the space, create `Library/crosbyh/<Name>`. `Example` is a template to copy. The required frontmatter:

   ```yaml
   ---
   name: Library/crosbyh/<Name>   # must equal the page name; it decides where the library installs
   tags: meta/library
   description: One sentence for the Library Manager.
   ---
   ```

   Optional keys: `files`, `requires`, `website` and `author` (defaults to the author in `repository.json`).

2. Develop it in place. Scripts and styles run because the page is under `Library/`. Any `space-lua` block that calls `tag.define`, `config.set` or `config.define` needs a `-- boot: true` line. To check a page, run `space.lint("Library/crosbyh/<Name>")` or open **Workbench → Maintenance**.

3. Run `Share: Page` and choose **Github file**. Enter `crosbyh/silverbullet-libraries` as the repo and `main` as the branch. Keep the default file path, which is `Library/crosbyh/<Name>.md`. Then enter a commit message.

4. CI regenerates the repository page and the README table, commits them as github-actions[bot], and runs the checks.

The space copy now has `share.mode: push`. The Library Manager marks it **dev mode** and leaves it alone: it won't update it or offer to remove it.

## Publish an update

Edit the page in the space and run `Share: Page` again (Ctrl/Cmd-P). People who installed it get the new version through **Check for updates** and then **Update**.

## Extra files

`files` entries are paths relative to the library page's folder. On install they are copied next to the page. They can be pages, `.plug.js` plugs, fonts, and so on. `Share: Page` pushes only the page itself, so commit the files with git. Run `git pull --rebase` first.

## Requiring other libraries

For a library in this repo, use a relative path such as `Other.md` or `../Fonts/Lora.md`. For anyone else's library, use the full URI. The generator copies `requires` into the repository entry, so the Library Manager can show requirements before install.

## Checks

`python3 scripts/libraries.py check` (needs PyYAML) runs on every push and pull request. It fails on these:

- a `name` that doesn't match the page path
- a `files` entry that is missing or points outside the library's folder
- a relative `requires` entry that is missing, starts with `/` or leaves the repo
- a repository page or README table that is out of date (fix it with `python3 scripts/libraries.py build`)

It warns about these: a missing `description`, leftover `share.*` keys, boot-time calls without `-- boot: true`, and files under `Library/crosbyh/` that no library distributes.

## Keep your clone current

`Share: Page` commits straight to GitHub, and CI adds commits of its own. Run `git pull --rebase` before you change anything here.

## Test an install

Install into a space that doesn't have your dev copies, such as a scratch SilverBullet Desktop space. Run `Library: Install` with the library's URI, or add the repository. In Crosmos itself the install fails with "Page already exists", which is expected.

## Later

- **Pinned versions:** `ghr:crosbyh/silverbullet-libraries@<tag>/<asset>` URIs read GitHub release assets, which is how Silversearch ships. This needs a release workflow that uploads the pages as assets. This scaffold uses `@main`.
- **Publishing many at once:** the experimental [Share Collections](https://github.com/silverbulletmd/silverbullet-libraries/blob/main/Library/silverbulletmd/Share%20Collections.md) library adds `Share: All Changed`.
- **Announcing:** post in the community forum's [Plugs & Libraries](https://community.silverbullet.md/c/plugs-libraries/14) category.
