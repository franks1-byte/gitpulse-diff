# GitPulse Diff

A **Myers $O(ND)$ Diff, Unified Patch, and 3-Way Merge Engine** written in pure Python 3.11+ with **zero dependencies**.

## Features

- **Myers $O(ND)$ shortest-edit-script** diff algorithm from scratch
- **Unified diff** generator with configurable context hunks (`@@ -a,b +c,d @@`)
- **3-way merge** (`merge3`) with automatic non-overlapping merge and `<<<<<<<` / `=======` / `>>>>>>>` conflict markers
- **HTML side-by-side diff** report generator

## Run

```bash
python cli.py diff a.txt b.txt
python cli.py diff a.txt b.txt --html diff.html
python cli.py merge base.txt ours.txt theirs.txt
python -m unittest discover -s tests -v
```
