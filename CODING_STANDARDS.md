# Coding standards

What review checks, on top of `AGENTS.md` (workflow and naming) and `GLOSSARY.md` (vocabulary). These are judgement calls. A rule a script can check belongs in `python3 scripts/libraries.py check` instead.

## Test scripts

- **Loaded guard first:** the first expectation shows the library loaded: its `crosbyh<Name>` table, or what it registers when it has no table, such as its tag.
- **One behaviour per expectation:** each `expect` call states one expectation as a sentence about the behaviour, then the actual value, then the expected value.
- **Literal expected values:** expected values are written out, like `{"Journal", "Journal/Daily"}`, independent of how the library computes them. The exception is a setting the user can change: the test reads it with `config.get` and builds the literal around it, as the home-link check in `tests/Breadcrumbs.lua` does.
- **Failures show the actual value:** an "includes" check passes the found value or the whole list, as the `find` helper does, so a failure prints what was there.
- **Shared helpers:** a general check or display helper, like `expect` or `find`, goes in `tests/helpers.lua`, as a `local`. A helper that sets up one library's inputs stays in that library's test script, like `at` in `tests/Timecode.lua`. A test script never declares a local with a helper's name: its own `passed` would hide the counter `expect` adds to.
- **Pass value last:** the script ends with `return "<Name>: " .. passed .. " expectations pass"`, where `<Name>` is the script's name as the runner shows it, such as `Fonts/IosevkaTerm`.
- **Re-run it:** run the changed library's test script yourself with `python3 scripts/space.py test "<Name>"`, or through the `lua` tool with `tests/helpers.lua` first when there's no token, and compare the result with what the implementer reported. With neither, report the result as unverified.

## Library pages

- **Description:** one sentence saying what the library does ("Shows…", "Adds…", "Gives…").
- **Sections:** an opening paragraph, then `# Installation` and `# Usage`, then whichever of `# Configuration`, `# Implementation` and `# Styles` the library has, in that order.
- **Selectors:** styles build on SilverBullet's documented variables first, then on the selectors it keeps stable (see `AGENTS.md` step 1 for where they're listed). A comment names any other SilverBullet class a style uses, with the SilverBullet version it was checked against.
