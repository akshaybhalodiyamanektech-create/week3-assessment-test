import unittest

from instruction_loader import resolve_instruction_loads


class TestInstructionLoader(unittest.TestCase):
    def test_nested_start_folder_loads_ancestors_and_no_path_rules_az(self) -> None:
        launch, per_file = resolve_instruction_loads(
            start_folder="backend/billing",
            claude_md_files=[
                "CLAUDE.md",
                "backend/CLAUDE.md",
                "backend/billing/CLAUDE.md",
                "admin/CLAUDE.md",
            ],
            rule_files={
                "zebra.md": None,
                "alpha.md": [],
                "billing.md": ["backend/billing/**"],
            },
            opened_files=[
                "backend/billing/service.ts",
                "admin/panel.ts",
            ],
        )
        self.assertEqual(
            launch,
            [
                "CLAUDE.md",
                "backend/CLAUDE.md",
                "backend/billing/CLAUDE.md",
                "alpha.md",
                "zebra.md",
            ],
        )
        self.assertEqual(per_file[0], ["billing.md"])
        self.assertEqual(per_file[1], ["admin/CLAUDE.md"])

    def test_multiple_matching_rules_load_az_and_no_prefix_bleed(self) -> None:
        launch, per_file = resolve_instruction_loads(
            start_folder="",
            claude_md_files=["CLAUDE.md"],
            rule_files={
                "z_tests.md": ["**/*.test.ts"],
                "a_jobs.md": ["jobs/**"],
                "b_all_ts.md": ["**/*.ts"],
            },
            opened_files=[
                "jobs_extra/run.test.ts",
                "jobs/nightly/cleanup.test.ts",
            ],
        )
        self.assertEqual(launch, ["CLAUDE.md"])
        # jobs_extra/ must NOT match jobs/**
        self.assertEqual(per_file[0], ["b_all_ts.md", "z_tests.md"])
        # b_all_ts.md and z_tests.md already loaded; only a_jobs.md is new
        self.assertEqual(per_file[1], ["a_jobs.md"])

    def test_extension_pattern_checks_filename_only_and_folder_matches_any_depth(self) -> None:
        launch, per_file = resolve_instruction_loads(
            start_folder=".",
            claude_md_files=[],
            rule_files={
                "styles.md": ["**/*.css"],
                "deep.md": ["src/ui/**"],
            },
            opened_files=[
                "dir.css/component.ts",
                "src/ui/nested/deep/button.css",
            ],
        )
        self.assertEqual(launch, [])
        self.assertEqual(per_file[0], [])
        self.assertEqual(per_file[1], ["deep.md", "styles.md"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
