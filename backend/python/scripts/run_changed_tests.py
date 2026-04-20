#!/usr/bin/env python3
"""Run the smallest relevant Django test set for changed files.

Usage:
    python scripts/run_changed_tests.py [changed_file ...]

If no paths are supplied, the script inspects git diff output and runs the
matching test labels. Unknown or broad changes fall back to the full
inventory test suite.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
MANAGE_PY = REPO_ROOT / "manage.py"

TEST_LABELS = {
    "inventory/services/": [
        "inventory.tests.test_services_unit",
        "inventory.tests.test_services",
    ],
    "inventory/repositories/": ["inventory.tests.test_repositories"],
    "inventory/serializers/": [
        "inventory.tests.test_serializers",
        "inventory.tests.test_parameterized_serializers",
    ],
    "inventory/controllers/": [
        "inventory.tests.test_api_products",
        "inventory.tests.test_api_categories",
        "inventory.tests.test_api_bulk_csv",
        "inventory.tests.test_integration_api_flow",
    ],
    "inventory/management/commands/": ["inventory.tests.test_management_commands"],
    "inventory/seeds/": ["inventory.tests.test_seeders"],
    "inventory/models/": ["inventory.tests"],
    "inventory/tests/": [],
    "django_app/": ["inventory.tests"],
}


def get_changed_files_from_git() -> list[str]:
    commands = [
        ["git", "diff", "--name-only", "--cached"],
        ["git", "diff", "--name-only"],
    ]
    for command in commands:
        completed = subprocess.run(
            command,
            cwd=REPO_ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        files = [line.strip() for line in completed.stdout.splitlines() if line.strip()]
        if files:
            return files
    return []


def module_name_from_test_path(path: str) -> str | None:
    if not path.startswith("inventory/tests/") or not path.endswith(".py"):
        return None
    relative = path.removesuffix(".py")
    return relative.replace("/", ".")


def resolve_test_labels(changed_files: list[str]) -> list[str]:
    labels: set[str] = set()

    for file_path in changed_files:
        normalized_path = file_path.replace("\\", "/")

        module_name = module_name_from_test_path(normalized_path)
        if module_name:
            labels.add(module_name)
            continue

        matched = False
        for prefix, mapped_labels in TEST_LABELS.items():
            if normalized_path.startswith(prefix):
                matched = True
                labels.update(mapped_labels)
                break

        if not matched:
            return ["inventory.tests"]

    if not labels:
        return ["inventory.tests"]

    if "inventory.tests" in labels:
        return ["inventory.tests"]

    return sorted(labels)


def main() -> int:
    changed_files = sys.argv[1:] or get_changed_files_from_git()
    test_labels = resolve_test_labels(changed_files)

    print("Changed files:")
    for file_path in changed_files:
        print(f"  - {file_path}")

    print("\nRunning tests:")
    print("  " + " ".join(test_labels))

    command = [sys.executable, str(MANAGE_PY), "test", *test_labels]
    completed = subprocess.run(command, cwd=REPO_ROOT)
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
