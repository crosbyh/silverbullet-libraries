# Visual checks

For a change to how pages look: styles, layout, fonts. The runtime behind the SilverBullet MCP tools is a headless client that the maintainer's space shares.

## Steps

1. **Check page.** Write a temporary page outside `Library/`, such as `<Name> Check`, holding one example of every case the change touches. For tables that means:
   - a query result alone in its widget
   - a markdown table
   - a table sharing a widget with text (`widget.markdown`)
   - a markdown table in a list item, after a blank line
   - a markdown table in a quote
   - a version of each that's too wide for the window
2. **Measure.** With `lua`, read computed widths (`js.window.getComputedStyle(el).width`) and compare `scrollWidth` with `clientWidth` to tell whether a box scrolls. Numbers settle what a screenshot only suggests.
3. **Screenshot** the check page. Then take away the opt-in (the tag or class) and measure and screenshot again, to show that other pages are unchanged.
4. **Clean up.** Reset the zoom, `editor.navigate("index")`, then `space.deletePage` the check page. Done when `space.pageExists` returns false for it.

## Runtime gotchas

- **The window is 800px wide.** To see a layout wider than that, zoom the page out: `js.window.document.documentElement.style.zoom = "0.5"` gives a 1600px layout. Set it back to `""` when you're done.
- **CodeMirror draws only the lines it thinks are on screen.** While zoomed, a viewport `screenshot` leaves the lower page blank, and `fullPage` stitches some sections twice. Screenshot one section at a time with `page: "<Page>#<Heading>"`, or read the stitched image with that in mind.
- **Lower lines render only after scrolling.** Set `scrollTop` on `#sb-main .cm-scroller`, then call `editor.awaitRender()` before you measure.
- **Re-render after an edit** by navigating away and back, with `editor.awaitRender()` after each `editor.navigate`.
- **SilverBullet's own CSS:** read it in its source, as `AGENTS.md` step 1 describes. That's cheaper and clearer than dumping `document.styleSheets`.
