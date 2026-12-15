import os
from pathlib import Path
from typing import Callable, List, Optional, Tuple

from automatisation_check import base_check, config, plugin_utils


# Root of your Unreal project
PROJECT_ROOT_PATH: Path = config.project_path.parent

# Folders to scan
TARGET_FOLDERS: List[str] = ["Source", "Plugins"]

# File extensions to count
VALID_EXTENSIONS: List[str] = [".h", ".cpp", ".cs"]

# Folders to ignore
IGNORED_FOLDERS: List[str] = ["Intermediate", "Binaries", "DerivedDataCache", ".svn", ".git", ".vs", "Saved", "Build", "ThirdParty"]

EXCLUDED_PLUGIN_PATHS: List[Path] = plugin_utils.get_excluded_plugin_root_path_list(config.project_path)

def should_ignore(path: Path) -> bool:
    for ignored in IGNORED_FOLDERS:
        if ignored.lower() in str(path).lower():
            return True
        
    for excluded_plugin in EXCLUDED_PLUGIN_PATHS:
        if excluded_plugin in path.parents or excluded_plugin == path:
            return True
    return False

def check_code_info(
    add_error: Optional[Callable[[str], str]] = None,
    log_message: Callable[[str], None] = print,
) -> None:
    # Count the number of lines of code in the Source folder



    total_lines = 0
    total_non_empty_lines = 0
    file_count = 0
    total_size_bytes = 0


    
    ## Please update to PATHLIB
    for folder in TARGET_FOLDERS:
        folder_path = PROJECT_ROOT_PATH / folder

        if not folder_path.exists():
            continue

        for root, _, files in os.walk(folder_path):
            root_path = Path(root)
            if should_ignore(root_path):
                continue

            for file in files:
                if any(file.endswith(ext) for ext in VALID_EXTENSIONS):
                    file_path = root_path / file

                    try:
                        file_size = file_path.stat().st_size
                        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                            lines = f.readlines()

                            total_lines += len(lines)
                            total_non_empty_lines += sum(1 for l in lines if l.strip())

                            file_count += 1
                            total_size_bytes += file_size

                    except OSError as e:
                        message = f"Error reading {file_path}: {e}"
                        print(add_error(message) if add_error else message)


    print("===== Unreal Code Stats =====")
    log_message(f"Files counted: {file_count}")
    log_message(f"Total lines: {total_lines}")
    log_message(f"Non-empty lines: {total_non_empty_lines}")
    total_size_mb = total_size_bytes / (1024 * 1024)
    log_message(f"Total weight: {total_size_mb:.2f} MB ({total_size_bytes:>12,} bytes)")


def get_largest_code_files(
    limit: int = 10,
    add_error: Optional[Callable[[str], str]] = None,
    log_message: Callable[[str], None] = print,
) -> None:
    """Display the largest code files in the Source and Plugins folders"""


    files_with_sizes: List[Tuple[Path, int]] = []

    for folder in TARGET_FOLDERS:
        folder_path = PROJECT_ROOT_PATH / folder

        if not folder_path.exists():
            continue

        for root, _, files in os.walk(folder_path):
            root_path = Path(root)
            if should_ignore(root_path):
                continue

            for file in files:
                # Only include valid code file extensions
                if any(file.endswith(ext) for ext in VALID_EXTENSIONS):
                    file_path = root_path / file
                    try:
                        file_size = file_path.stat().st_size
                        files_with_sizes.append((file_path, file_size))
                    except OSError as e:
                        message = f"Error reading {file_path}: {e}"
                        print(add_error(message) if add_error else message)

    # Sort by size in descending order and take the top 'limit'
    largest_files = sorted(files_with_sizes, key=lambda x: x[1], reverse=True)[:limit]

    print(f"\n===== Top {limit} Largest Code Files =====")
    for idx, (file_path, size) in enumerate(largest_files, 1):
        size_mb = size / (1024 * 1024)
        relative_path = file_path.relative_to(PROJECT_ROOT_PATH)
        log_message(f"{idx:2d}. {str(relative_path):<60} {size_mb:>10.2f} MB ({size:>12,} bytes)")


class ProjectInfoCheck(base_check.BaseCheck):
    name = "Project info"

    def _run_check(self) -> None:
        check_code_info(self.add_error, self.log_message)
        get_largest_code_files(add_error=self.add_error, log_message=self.log_message)


def run_check_project_info() -> None:
    ProjectInfoCheck().run_check()
