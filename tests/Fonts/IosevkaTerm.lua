-- Test script for Library/crosbyh/Fonts/IosevkaTerm.
-- Run it with `python3 scripts/space.py test Fonts/IosevkaTerm`, which sends tests/helpers.lua ahead of it.
-- It only reads: it reads the font entry Iosevka Term registers and checks its files exist.
-- A pass returns the pass value; a failure is an assert error naming the expectation.

local font = config.get({"fonts", "available", "iosevka-term"})

expect("Iosevka Term registers the font iosevka-term", type(font), "table")

expect("the font's display name is Iosevka Term", font.name, "Iosevka Term")

expect("the font's kind is mono, so it's offered as a Code font", font.kind, "mono")

expect("the font's licence is OFL-1.1", font.license, "OFL-1.1")

local faces = font.faces or {}

expect("the font has exactly four faces", #faces, 4)

-- Each face as "<weight> <style> <file>"; SilverBullet reads a face without a style as normal
local described = {}
for _, face in ipairs(faces) do
  table.insert(described,
    tostring(face.weight) .. " " .. (face.style or "normal") .. " " .. face.src)
end

expect("the faces are regular, bold, italic and bold italic, each from its own file, in that order",
  described,
  {"400 normal Library/crosbyh/Fonts/IosevkaTerm/IosevkaTerm-Regular.woff2",
   "700 normal Library/crosbyh/Fonts/IosevkaTerm/IosevkaTerm-Bold.woff2",
   "400 italic Library/crosbyh/Fonts/IosevkaTerm/IosevkaTerm-Italic.woff2",
   "700 italic Library/crosbyh/Fonts/IosevkaTerm/IosevkaTerm-BoldItalic.woff2"})

local missing = {}
for _, face in ipairs(faces) do
  if not space.fileExists(face.src) then
    table.insert(missing, face.src)
  end
end

expect("every face's file exists in the space", missing, {})

expect("the licence exists in the space",
  space.fileExists("Library/crosbyh/Fonts/IosevkaTerm/LICENSE.txt"),
  true)

return "Fonts/IosevkaTerm: " .. passed .. " expectations pass"
