-- Test script for Library/crosbyh/Wide Pages.
-- Run it with `python3 scripts/space.py test`, which sends tests/helpers.lua ahead of it.
-- It only reads: it reads the tag definition Wide Pages registers.
-- A pass returns the pass value; a failure is an assert error naming the expectation.

local wide = config.get({"tags", "wide"})

expect("Wide Pages defines the wide tag", type(wide), "table")

local decoration = wide.pageDecoration or {}

expect("the wide tag's page decoration includes the crosbyh-wide class",
  find(decoration.cssClasses or {}, "crosbyh-wide"),
  "crosbyh-wide")

return "Wide Pages: " .. passed .. " expectations pass"
