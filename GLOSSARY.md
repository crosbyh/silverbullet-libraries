# SilverBullet libraries

SilverBullet libraries by Crosby Hayton, written in this repo and installed by anyone into their SilverBullet space, the maintainer included.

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

**Update**:
Replace a space's installed copy of a library with the repo's current version, through the Library Manager.

**Installed copy**:
A library's page and files in a space, put there by an install, an update or a load. It follows the repo: changes to a library are made in the repo.
_Avoid_: dev copy, local copy

### Authoring

**Maintainer's space**:
Crosmos, the maintainer's own SilverBullet space, where a change to a library is tried and tested before it's pushed. Its libraries are installed copies, as in anyone else's space.

**Load**:
Put a library from a checkout of the repo into the maintainer's space as an installed copy, to try a change before it's pushed.
_Avoid_: publish, deploy, sync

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
