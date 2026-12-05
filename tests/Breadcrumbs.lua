-- Test script for Library/crosbyh/Breadcrumbs.
-- Run it with `python3 scripts/space.py test`, which sends tests/helpers.lua ahead of it.
-- It only reads: it calls Breadcrumbs' public functions and reads its setting.
-- A pass returns the pass value; a failure is an assert error naming the expectation.

expect("Breadcrumbs is loaded in the space", type(crosbyhBreadcrumbs), "table")

expect("a nested page name gives one prefix per level, in order",
  crosbyhBreadcrumbs.prefixes("Journal/Daily/2026-11-29"),
  {"Journal", "Journal/Daily", "Journal/Daily/2026-11-29"})

expect("a top-level page name gives one prefix",
  crosbyhBreadcrumbs.prefixes("Inbox"),
  {"Inbox"})

local crumbs = string.split(crosbyhBreadcrumbs.markdown("Journal/Daily/2026-11-29"), " / ")
local home = config.get("crosbyh.breadcrumbs.home")

expect("the trail starts with the home link",
  crumbs[1],
  "[[" .. home .. "|🏠]]")

expect("the trail ends with the page's own last segment",
  crumbs[#crumbs],
  "[[Journal/Daily/2026-11-29|2026-11-29]]")

return "Breadcrumbs: " .. passed .. " expectations pass"
