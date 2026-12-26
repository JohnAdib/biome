---
"@biomejs/biome": patch
---

Fixed how `biome check` and `biome ci` choose which files to scan with `--only` and `--skip`. Selecting a project rule now loads its dependencies, and skipping the last enabled project rule avoids an unnecessary project scan.
