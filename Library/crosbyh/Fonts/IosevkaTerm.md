---
name: Library/crosbyh/Fonts/IosevkaTerm
tags: meta/library
description: Adds Iosevka Term, a narrow monospace font, to the fonts you can choose in Configuration → Appearance.
files:
- IosevkaTerm/IosevkaTerm-Regular.woff2
- IosevkaTerm/IosevkaTerm-Bold.woff2
- IosevkaTerm/IosevkaTerm-Italic.woff2
- IosevkaTerm/IosevkaTerm-BoldItalic.woff2
- IosevkaTerm/LICENSE.txt
---
Iosevka Term is the Term build of [Iosevka](https://github.com/be5invis/Iosevka), a narrow monospace font whose arrows and symbols each fit one character column. Installing this library adds it to the fonts in Configuration → Appearance, to choose as your Editor font, your Code font or both. It doesn't choose a font for you: nothing changes until you pick it. The font files install into your space, so it works offline and loads nothing from elsewhere.

# Installation
Run `Library: Install` and paste this URI:

    github:crosbyh/silverbullet-libraries@main/Library/crosbyh/Fonts/IosevkaTerm.md

The font files add about 4.8 MB to your space.

# Usage
* **Code font:** choose **Iosevka Term** as the Code font in Configuration → Appearance. Inline code, code blocks, frontmatter and Lua expressions then use it, and page text keeps your editor font. To set it in `Library/Config` instead, use `config.set("fonts.code", "iosevka-term")`.
* **Editor font:** choose it as the Editor font to set page text in Iosevka Term too.
* **Updates:** the font files change only when this library does, never with an upstream release. Check for updates in the Library Manager when you want a new version.

# Implementation
The library registers the font `iosevka-term` with four faces: regular and bold, each upright and italic. They're the unhinted WOFF2 files from Iosevka Term's webfont package in upstream release v34.9.2, unmodified:

| File | Size in bytes |
| --- | --- |
| `IosevkaTerm/IosevkaTerm-Regular.woff2` | 1,149,052 |
| `IosevkaTerm/IosevkaTerm-Bold.woff2` | 1,151,288 |
| `IosevkaTerm/IosevkaTerm-Italic.woff2` | 1,265,412 |
| `IosevkaTerm/IosevkaTerm-BoldItalic.woff2` | 1,270,468 |
| `IosevkaTerm/LICENSE.txt` | 4,493 |

* **Source:** the `WOFF2-Unhinted` folder of https://github.com/be5invis/Iosevka/releases/download/v34.9.2/PkgWebFont-Unhinted-IosevkaTerm-34.9.2.zip, an asset of the release at https://github.com/be5invis/Iosevka/releases/tag/v34.9.2
* **Licence:** Iosevka is licensed under the SIL Open Font License 1.1. The package has no licence file, so `LICENSE.txt` is the project's own `LICENSE.md`, from https://github.com/be5invis/Iosevka/blob/v34.9.2/LICENSE.md, renamed so that it doesn't become a page in your space

```space-lua
-- boot: true
config.set("fonts.available.iosevka-term", {
  name = "Iosevka Term",
  family = "'Iosevka Term', ui-monospace, monospace",
  kind = "mono",
  faces = {
    { src = "Library/crosbyh/Fonts/IosevkaTerm/IosevkaTerm-Regular.woff2", weight = 400 },
    { src = "Library/crosbyh/Fonts/IosevkaTerm/IosevkaTerm-Bold.woff2", weight = 700 },
    { src = "Library/crosbyh/Fonts/IosevkaTerm/IosevkaTerm-Italic.woff2", weight = 400, style = "italic" },
    { src = "Library/crosbyh/Fonts/IosevkaTerm/IosevkaTerm-BoldItalic.woff2", weight = 700, style = "italic" },
  },
  license = "OFL-1.1",
})
```
