-- Test script for Library/crosbyh/Wide Pages.
-- Run it with `python3 scripts/space.py test`, or send it unchanged to the `lua` tool.
-- It only reads: it reads the tag definition Wide Pages registers.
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

local wide = config.get({"tags", "wide"})

expect("Wide Pages defines the wide tag", type(wide), "table")

-- The value when the list holds it, else the list, so a failure shows it
local function find(list, value)
  return table.includes(list, value) and value or list
end

local decoration = wide.pageDecoration or {}

expect("the wide tag's page decoration includes the crosbyh-wide class",
  find(decoration.cssClasses or {}, "crosbyh-wide"),
  "crosbyh-wide")

return "Wide Pages: " .. passed .. " expectations pass"
