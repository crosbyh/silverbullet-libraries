# SilverBullet libraries

SilverBullet libraries by Crosby Hayton, written in one SilverBullet space and installed by anyone into theirs.

## Language

### Distribution

**Library**:
A SilverBullet page, with any files it ships, that people install into their own space.
_Avoid_: plug, extension, customization

**Font library**:
A library that adds one font to the fonts a space can choose from.

**Library files**:
The extra files a library ships with its page, such as fonts and their licence.

**Repository page**:
The page that lists every library in this repo, which people add to their Library Manager to browse and install them.
_Avoid_: repository (on its own; "repo" means the git repo)

**Install**:
Add a library to a space through the Library Manager.

### Authoring

**Maintainer's space**:
Crosmos, the SilverBullet space where libraries are written and tested.

**Dev copy**:
A library's page in the maintainer's space; the source of truth for that library.
_Avoid_: original, master copy

**Publish**:
Send a dev copy to the repo, replacing the repo's copy of that library.
_Avoid_: share, deploy, release

**Publish text**:
What a publish of a dev copy sends: the page as `Share: Page` would push it, which becomes the repo's copy byte for byte.

**Port**:
A library rewritten from a SilverBullet v2 customization.

**Test script**:
A Lua file in the repo that checks a library's behaviour by running against the maintainer's space.

### Library concepts

**Timecode**:
The current local clock time, inserted into a page.
_Avoid_: timestamp

**Wide page**:
A page the reader has marked to use more of the window than the normal reading column.
