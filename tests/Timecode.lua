-- Test script for Library/crosbyh/Timecode.
-- Run it with `python3 scripts/space.py test`, or send it unchanged to the `lua` tool.
-- It only reads: it calls Timecode's public function for fixed local times.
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

-- A local time of day on a fixed date
local function at(hour, min, sec)
  return os.time({year = 2026, month = 12, day = 2, hour = hour, min = min, sec = sec})
end

expect("Timecode is loaded in the space", type(crosbyhTimecode), "table")

expect("an afternoon time gives a bold 24-hour timecode, then the cursor marker",
  crosbyhTimecode.text(at(14, 23, 7)),
  "**14:23:07:** |^|")

expect("a morning time with single-digit fields comes out zero-padded",
  crosbyhTimecode.text(at(9, 5, 3)),
  "**09:05:03:** |^|")

return "Timecode: " .. passed .. " expectations pass"
