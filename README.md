# Dupesweep

Dupesweep is a fast, read-only duplicate file finder for the command line. It compares file sizes before hashing, supports JSON output, and never deletes or modifies files.

## Install

```powershell
python -m pip install -e .
```

## Usage

```powershell
dupesweep C:\Users\you\Documents
dupesweep C:\Users\you\Documents --min-size 1MB --json
dupesweep C:\Users\you\Pictures D:\Photos --exclude .git node_modules cache
```

Use `--help` to see all options. Without `--json`, output is formatted for humans. Exit status is `0` when no duplicates are found and `1` when duplicates are found.
