---
name: Library/crosbyh/Breadcrumbs
tags: meta/library
description: Shows the current page's path as clickable breadcrumbs at the top of every page.
---
Shows where you are in the space: a 🏠 link to the index page, then a link for each level of the current page's name. On `Journal/Daily/2026-11-29` it shows 🏠 / Journal / Daily / 2026-11-29.

# Installation
Run `Library: Install` and paste this URI:

    github:crosbyh/silverbullet-libraries@main/Library/crosbyh/Breadcrumbs.md

# Usage
The breadcrumbs sit at the top of every page except the home page. Hover over them for the dock menu, which moves them to the bottom of the page instead; SilverBullet remembers the choice.

* **Configuration → Breadcrumbs → Home page**: the page the 🏠 links to, `index` by default. Change it if you set a different index page in the Dashboard.

# Configuration
```space-lua
-- boot: true
config.define("crosbyh.breadcrumbs", {
  description = "Settings for the Breadcrumbs library",
  type = "object",
  properties = {
    home = {
      type = "string",
      description = "Page the 🏠 crumb links to; match the index page set in the Dashboard",
      default = "index",
      ui = {category = "Breadcrumbs", label = "Home page"},
    },
  },
  additionalProperties = false,
})
```

# Implementation
```space-lua
crosbyhBreadcrumbs = crosbyhBreadcrumbs or {}

function crosbyhBreadcrumbs.home()
  return config.get("crosbyh.breadcrumbs.home", "index")
end

-- Every path prefix of a page name: "A/B/C" -> {"A", "A/B", "A/B/C"}
function crosbyhBreadcrumbs.prefixes(pageName)
  local prefixes, current = {}, nil
  for _, part in ipairs(string.split(pageName, "/")) do
    current = current and (current .. "/" .. part) or part
    table.insert(prefixes, current)
  end
  return prefixes
end

-- The trail as Markdown: [[index|🏠]] / [[A|A]] / [[A/B|B]] / ...
function crosbyhBreadcrumbs.markdown(pageName)
  pageName = pageName or editor.getCurrentPage()
  local crumbs = {markdown.link(crosbyhBreadcrumbs.home(), "🏠")}
  for _, prefix in ipairs(crosbyhBreadcrumbs.prefixes(pageName)) do
    table.insert(crumbs, markdown.link(prefix, prefix:match("[^/]+$")))
  end
  return table.concat(crumbs, " / ")
end

view.define {
  name = "crosbyh.breadcrumbs",
  title = "Breadcrumbs",
  command = "Navigate: Breadcrumbs",
  dock = "page-top",
  supportedDocks = {"page-top", "page-bottom"},
  frame = "minimal",
  content = function()
    local pageName = editor.getCurrentPage()
    if pageName == nil or pageName == crosbyhBreadcrumbs.home() then
      return nil
    end
    return widget.new {
      markdown = crosbyhBreadcrumbs.markdown(pageName),
      cssClasses = {"crosbyh-breadcrumbs"},
    }
  end,
}
```

# Styles
```space-style
.crosbyh-breadcrumbs {
  font-family: var(--ui-font);
  font-size: 0.85em;
  color: var(--subtle-color);
}
```
