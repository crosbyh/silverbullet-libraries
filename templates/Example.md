---
name: Library/crosbyh/Example
tags: meta/library
description: A starting point for new libraries, with one setting, one command, one slash command and a style.
---
A template library from [crosbyh/silverbullet-libraries](https://github.com/crosbyh/silverbullet-libraries). It isn't listed in the repository page: to start a new library, copy this file to `Library/crosbyh/<Name>.md`, set `name` in the frontmatter to `Library/crosbyh/<Name>`, and replace everything below.

# Installation
Run `Library: Install` and paste this URI:

    github:crosbyh/silverbullet-libraries@main/Library/crosbyh/<Name>.md

# Usage
* **Example: Say Hello** (command): shows a greeting.
* **/stamp** (slash command): inserts the current date and time.
* **Configuration → Example → Greeting**: changes the greeting.

# Configuration
This block calls `config.define`, so it carries `-- boot: true` and is applied before indexing and first render.

```space-lua
-- boot: true
config.define("crosbyh.example", {
  description = "Settings for the Example library",
  type = "object",
  properties = {
    greeting = {
      type = "string",
      description = "Text shown by Example: Say Hello",
      default = "Hello from the Example library!",
      ui = {category = "Example", label = "Greeting"},
    },
  },
  additionalProperties = false,
})
```

# Implementation
Globals are shared by the whole space, so everything goes in one namespaced table.

```space-lua
crosbyhExample = crosbyhExample or {}

function crosbyhExample.greeting()
  return config.get("crosbyh.example.greeting", "Hello from the Example library!")
end

command.define {
  name = "Example: Say Hello",
  run = function()
    editor.flashNotification(crosbyhExample.greeting())
  end,
}

slashCommand.define {
  name = "stamp",
  displayName = "Date and Time",
  description = "Insert the current date and time",
  icon = "clock",
  run = function()
    editor.insertAtCursor(os.date("%Y-%m-%d %H:%M"))
  end,
}
```

# Styles
```space-style
/* Scope your selectors so they don't leak into other libraries. */
html {
  --crosbyh-example-accent: var(--ui-accent-color);
}
```
