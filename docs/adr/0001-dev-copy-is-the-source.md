---
status: superseded by ADR-0003
---

# Library pages are written in the maintainer's space, not in the repo

Each library's dev copy in the maintainer's space is its source of truth. The repo copy is a publish of it, byte-for-byte what `Share: Page` would push, so the next publish overwrites any edit made only in the repo. We chose this over writing libraries in git because Space Lua can only be run and checked inside SilverBullet, and `Share: Page` gives a one-step publish, with the Library Manager's dev mode keeping the dev copy safe from updates. Library files and everything else in the repo are still written in git.
