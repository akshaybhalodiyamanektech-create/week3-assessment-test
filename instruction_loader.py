from pathlib import PurePosixPath
from typing import Iterable, Mapping, Optional, Sequence


def _normalize_path(path: str) -> str:
    """Normalize a repo-relative POSIX path, treating root markers as ''."""
    cleaned = path.strip().replace("\\", "/").strip("/")
    if cleaned in ("", ".", "(repo root)"):
        return ""
    return cleaned


def _folder_chain(folder: str) -> list[str]:
    """Return folders from repo root ('') down to `folder`, top first."""
    norm = _normalize_path(folder)
    if not norm:
        return [""]
    parts = norm.split("/")
    return [""] + ["/".join(parts[: i + 1]) for i in range(len(parts))]


def _matches_pattern(file_path: str, pattern: str) -> bool:
    """Match a repo-relative file path against `folder/**` or `**/*.ext`."""
    norm_file = _normalize_path(file_path)
    norm_pat = pattern.strip().replace("\\", "/").lstrip("/")

    if norm_pat.endswith("/**"):
        folder_prefix = norm_pat[:-3].strip("/")
        if not folder_prefix:
            return bool(norm_file)
        return norm_file.startswith(folder_prefix + "/")

    if norm_pat.startswith("**/*"):
        suffix = norm_pat[4:]
        filename = PurePosixPath(norm_file).name
        return filename.endswith(suffix)

    return norm_file == norm_pat


def resolve_instruction_loads(
    start_folder: str,
    claude_md_files: Iterable[str],
    rule_files: Mapping[str, Optional[Sequence[str]]],
    opened_files: Iterable[str],
) -> tuple[list[str], list[list[str]]]:
    """Compute instruction files loaded at launch and on each opened file.

    Returns:
        (launch_loads, per_file_loads) where `per_file_loads` has one list
        per entry in `opened_files` (empty if nothing new loads).
    """
    available_claude_mds = {_normalize_path(p) for p in claude_md_files}
    loaded: set[str] = set()

    def load_claude_mds_for_folder(folder: str) -> list[str]:
        newly_loaded: list[str] = []
        for ancestor in _folder_chain(folder):
            candidate = f"{ancestor}/CLAUDE.md" if ancestor else "CLAUDE.md"
            if candidate in available_claude_mds and candidate not in loaded:
                loaded.add(candidate)
                newly_loaded.append(candidate)
        return newly_loaded

    # Rule 1: Launch loads CLAUDE.md from root down to start_folder, then no-path rules A-Z.
    launch_loads = load_claude_mds_for_folder(start_folder)
    no_path_rules = sorted(
        name for name, patterns in rule_files.items() if not patterns
    )
    for rule_name in no_path_rules:
        if rule_name not in loaded:
            loaded.add(rule_name)
            launch_loads.append(rule_name)

    # Rule 2: Each opened file loads unseen ancestor CLAUDE.md files, then matching rules A-Z.
    per_file_loads: list[list[str]] = []
    for file_path in opened_files:
        norm_file = _normalize_path(file_path)
        file_folder = str(PurePosixPath(norm_file).parent)
        if file_folder == ".":
            file_folder = ""

        step_loads = load_claude_mds_for_folder(file_folder)

        matching_rules = sorted(
            name
            for name, patterns in rule_files.items()
            if patterns
            and name not in loaded
            and any(_matches_pattern(norm_file, pat) for pat in patterns)
        )
        for rule_name in matching_rules:
            loaded.add(rule_name)
            step_loads.append(rule_name)

        per_file_loads.append(step_loads)

    return launch_loads, per_file_loads


if __name__ == "__main__":
    start = "(repo root)"
    claude_mds = [
        "CLAUDE.md",
        "backend/CLAUDE.md",
        "backend/billing/CLAUDE.md",
        "admin/CLAUDE.md",
    ]
    rules = {
        "security.md": None,
        "tests.md": ["**/*.test.ts"],
        "jobs.md": ["jobs/**"],
        "billing.md": ["backend/billing/**"],
        "styles.md": ["**/*.css"],
    }
    opened = [
        "backend/health.ts",
        "jobs/run_daily.sql",
        "backend/billing/service.ts",
        "admin/src/theme.css",
        "backend/billing/service.test.ts",
        "admin/src/home.tsx",
        "backend/billing/service.ts",
    ]

    launch, per_file = resolve_instruction_loads(start, claude_mds, rules, opened)
    print(f"Launch: {launch}")
    for file_path, loads in zip(opened, per_file):
        print(f"Open {file_path}: {loads}")
