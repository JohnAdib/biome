---
"@biomejs/biome": patch
---

Fixed [#13990](https://github.com/biomejs/biome/issues/13990): commands that use `--use-server` no longer miss files that were added or deleted since the previous run. For example, [`noImportCycles`](https://biomejs.dev/linter/rules/no-import-cycles/) no longer reports a cycle with a deleted file, and [`noUnresolvedImports`](https://biomejs.dev/linter/rules/no-unresolved-imports/) no longer reports an import after its file was added.
