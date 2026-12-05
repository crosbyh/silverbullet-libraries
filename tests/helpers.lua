-- Helpers for test scripts. `python3 scripts/space.py test` sends this file
-- ahead of each test script, so a test script holds only its expectations.
-- Without the runner, send this file and then the test script, as one `code`,
-- to the SilverBullet `lua` tool.
-- Everything here is local, so nothing is left behind in the space.

-- The number of expectations that passed, for the test script's pass value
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

-- The value when the list holds it, else the list, so a failure shows it
local function find(list, value)
  return table.includes(list, value) and value or list
end
