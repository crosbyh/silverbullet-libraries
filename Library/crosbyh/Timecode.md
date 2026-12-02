---
name: Library/crosbyh/Timecode
tags: meta/library
description: Adds a /tc slash command that inserts the current time as a bold label, for logging when things happen.
---
Type `/tc` to insert the current time as a bold label, then write what happened. It's for logging meetings and journal entries as they go.

# Installation
Run `Library: Install` and paste this URI:

    github:crosbyh/silverbullet-libraries@main/Library/crosbyh/Timecode.md

# Usage
Type `/tc` and pick **Timecode** from the slash-command menu. At 23 minutes and 7 seconds past 2 in the afternoon, it inserts:

```
**14:23:07:** 
```

That shows as **14:23:07:** followed by a space, with the cursor after the space so you can keep typing. The time is your local time on a 24-hour clock, zero-padded, so every entry has the same width and sorts as text. There are no settings.

# Implementation
```space-lua
crosbyhTimecode = crosbyhTimecode or {}

-- What /tc inserts for time t (seconds since the epoch, as os.time() gives,
-- or now when nil): the local 24-hour time as "**HH:MM:SS:** ", then the |^|
-- cursor marker
function crosbyhTimecode.text(t)
  return "**" .. os.date("%H:%M:%S", t) .. ":** |^|"
end

slashCommand.define {
  name = "tc",
  displayName = "Timecode",
  description = "Insert the current time as a bold HH:MM:SS: label",
  icon = "clock",
  group = "Dates",
  run = function()
    editor.insertAtCursor(crosbyhTimecode.text(), false, true)
  end,
}
```
