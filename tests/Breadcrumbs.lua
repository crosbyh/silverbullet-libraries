-- Test script for Library/crosbyh/Breadcrumbs.
-- Run it with `python3 scripts/space.py test`, or send it unchanged to the `lua` tool.
-- It only reads: it calls Breadcrumbs' public functions and reads its setting.
-- A pass returns the pass value; a failure is an assert error naming the expectation.

local passed = 0

local function show(value)
  if type(value) == "table" then
    return "{" .. table.concat(value, ", ") .. "}"
  end
  return tostring(value)
end

-- Lists compare element by element, anything else with ==
local function same(actual, expected)
  if type(actual) ~= "table" or type(expected) ~= "table" then
    return actual == expected
  end
  if #actual ~= #expected then
    return false
  end
  for i = 1, #expected do
    if actual[i] ~= expected[i] then
      return false
    end
  end
  return true
end

local function expect(expectation, actual, expected)
  assert(same(actual, expected),
    expectation .. ": got " .. show(actual) .. ", expected " .. show(expected))
  passed = passed + 1
end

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
