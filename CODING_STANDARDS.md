# Coding standards

What review checks, on top of `AGENTS.md` (workflow and naming) and `GLOSSARY.md` (vocabulary). These are judgement calls. A rule a script can check belongs in `python3 scripts/libraries.py check` instead.

## Test scripts

- **Loaded guard first:** the first expectation shows the library loaded: its `crosbyh<Name>` table, or what it registers when it has no table, such as its tag.
- **One behaviour per expectation:** each `expect` call states one expectation as a sentence about the behaviour, then the actual value, then the expected value.
- **Literal expected values:** expected values are written out, like `{"Journal", "Journal/Daily"}`, independent of how the library computes them. The exception is a setting the user can change: the test reads it with `config.get` and builds the literal around it, as the home-link check in `tests/Breadcrumbs.lua` does.
- **Failures show the actual value:** an "includes" check passes the found value or the whole list, as `find` in `tests/Wide Pages.lua` does, so a failure prints what was there.
- **Pass value last:** the script ends with `return "<Name>: " .. passed .. " expectations pass"`.
- **Re-run it:** send the changed library's test script to the `lua` tool yourself and compare the result with what the implementer reported. Without the SilverBullet tools, report the result as unverified.

## Library pages

- **Description:** one sentence saying what the library does ("Shows…", "Adds…", "Gives…"). A value containing ` #` is quoted, because YAML reads the rest of it as a comment.
- **Sections:** an opening paragraph, then `# Installation` and `# Usage`, then whichever of `# Configuration`, `# Implementation` and `# Styles` the library has, in that order.
- **Selectors:** styles build on SilverBullet's documented variables first, then on the selectors it keeps stable (see `AGENTS.md` step 1 for where they're listed). A comment names any other SilverBullet class a style uses, with the SilverBullet version it was checked against.
