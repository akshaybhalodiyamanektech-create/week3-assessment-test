# week3-assessment-test

A Python implementation and test suite that determines which Claude Code instruction files (`CLAUDE.md` and `.claude/rules/*.md`) are loaded at launch and as files are opened during a session.

## Rules Implemented

1. **Launch loading**:
   - Load `CLAUDE.md` from the repository root down to and including `start_folder` (top-down order).
   - Load all rule files with no `paths` patterns in A-Z order.
2. **File-open loading**:
   - Load every `CLAUDE.md` from the repository root down to the opened file's folder that has not been loaded yet (top-down order).
   - Load all rule files with at least one matching pattern that have not been loaded yet, in A-Z order.
3. **Session deduplication**:
   - Each `CLAUDE.md` and rule file loads at most once per session.
4. **Pattern matching**:
   - `folder/**` matches any file at any depth inside `folder/` (without matching sibling prefixes like `folder_other/`).
   - `**/*.ext` matches any file whose filename ends with `.ext`.

## Project Structure

- `instruction_loader.py` — `resolve_instruction_loads(...)` implementation and runnable example using the assessment dataset.
- `test_instruction_loader.py` — `unittest` suite covering nested start folders, A-Z rule ordering, prefix boundaries, and filename/depth matching.
- `.gitignore` — excludes Python cache and virtual environment artifacts.

## Usage

Run the assessment dataset example:

```bash
python instruction_loader.py
```

### Output on the Assessment Dataset

```text
Launch: ['CLAUDE.md', 'security.md']
Open backend/health.ts: ['backend/CLAUDE.md']
Open jobs/run_daily.sql: ['jobs.md']
Open backend/billing/service.ts: ['backend/billing/CLAUDE.md', 'billing.md']
Open admin/src/theme.css: ['admin/CLAUDE.md', 'styles.md']
Open backend/billing/service.test.ts: ['tests.md']
Open admin/src/home.tsx: []
Open backend/billing/service.ts: []
```

## Running Tests

```bash
python -m unittest -v test_instruction_loader.py
```

### Test Cases Included

- `test_nested_start_folder_loads_ancestors_and_no_path_rules_az`: Verifies launching inside `backend/billing` loads ancestor `CLAUDE.md` files top-first and no-path rules in A-Z order without reloading them later.
- `test_multiple_matching_rules_load_az_and_no_prefix_bleed`: Verifies `jobs/**` does not match `jobs_extra/...` and multiple matching rules load in A-Z order.
- `test_extension_pattern_checks_filename_only_and_folder_matches_any_depth`: Verifies `**/*.css` checks only the filename (ignoring `dir.css/...`) and `src/ui/**` matches nested depths.
