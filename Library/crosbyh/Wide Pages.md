---
name: Library/crosbyh/Wide Pages
tags: meta/library
description: "Gives pages tagged #wide a wider text column, with tables at their natural width."
---
Tag a page `#wide` to make it a wide page, for pages full of tables. Its text column grows to 1400px, and its tables take their natural width instead of filling the column. Pages without the tag keep the normal reading column.

# Installation
Run `Library: Install` and paste this URI:

    github:crosbyh/silverbullet-libraries@main/Library/crosbyh/Wide%20Pages.md

# Usage
* **Make a page wide:** tag it `wide`, with `tags: wide` in its frontmatter or `#wide` on a line of its own.
* **Tables:** on a wide page, tables in query results and widgets are only as wide as their columns need, and a narrow one sits at the left of the text column. A table that's still too wide for the window scrolls sideways.
* **Change the width:** set `--crosbyh-wide-width` in a `space-style` block of your own on a page under `Library/`:

  ```css
  html {
    --crosbyh-wide-width: 1600px;
  }
  ```
* **Without the tag:** give the page the `crosbyh-wide` class in its frontmatter instead:

  ```yaml
  pageDecoration:
    cssClasses:
      - crosbyh-wide
  ```

# Implementation
```space-lua
-- boot: true
tag.define {
  name = "wide",
  pageDecoration = {cssClasses = {"crosbyh-wide"}},
}
```

# Styles
```space-style
/* Built on SilverBullet's documented --editor-width and its stable
   selectors #sb-main .cm-editor and .sb-lua-directive-block, checked
   against SilverBullet 3.0.1. A markdown table has no stable selector, so
   the table rules also name one internal class, .sb-table-widget. */

/* The text column, and the top bar above it, follow SilverBullet's
   documented --editor-width */
body.crosbyh-wide {
  --editor-width: var(--crosbyh-wide-width, 1400px);
}

/* Tables in widgets, query results and markdown take their natural width
   instead of filling the width they're given.
   .sb-table-widget, SilverBullet's box around a markdown table, is internal
   (SilverBullet 3.0.1). No stable selector names a markdown table, and a
   plain #sb-main .cm-editor table would also widen tables SilverBullet
   leaves alone, such as those in inline widgets. */
body.crosbyh-wide #sb-main .cm-editor :is(.sb-lua-directive-block, .sb-table-widget) table {
  width: max-content;
}

/* A markdown table, or a table alone in a widget, sits in a box SilverBullet
   makes at least as wide as the text column (min-width: 100%). Let the box
   fit the table, at the left of the column. A table wider than the column
   keeps SilverBullet's centring, and scrolls sideways once it's wider than
   the window. A box SilverBullet doesn't widen, such as a widget with text
   beside its table, keeps its width.
   .sb-table-widget is internal, as above. !important because SilverBullet's
   selector for query results is more specific than this one. */
body.crosbyh-wide #sb-main .cm-editor :is(.sb-lua-directive-block, .sb-table-widget):has(table) {
  min-width: 0 !important;
  margin-right: auto;
}
```
