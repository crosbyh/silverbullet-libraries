# The repo is on GitHub, not the maintainer's Gitea

SilverBullet's `Share: Page` can push only to GitHub (or to another SilverBullet space), so publishing from the maintainer's space needs a GitHub repo. A Gitea URL would serve installs but not publishes. The maintainer's other repos live on a self-hosted Gitea, which is why this one is the exception. Since ADR-0003, nothing publishes through `Share: Page`, so that reason has lapsed. The repo stays on GitHub because every install's `github:` URI points here.
