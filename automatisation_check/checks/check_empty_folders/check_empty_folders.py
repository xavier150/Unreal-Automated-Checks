import os
from pathlib import Path
import stat
from typing import Callable, Dict, List, Optional, Set

from automatisation_check import base_check, bpl, check_utils, config


class EmptyFoldersCheck(base_check.BaseCheck):
    name = "Empty folders"

    def _run_check(self) -> None:
        content_paths = check_utils.get_project_and_plugin_content_paths()
        source_paths = check_utils.get_project_and_plugin_source_paths()
        additional_paths = check_utils.get_project_empty_path_check()
        locations_to_check = content_paths + source_paths + additional_paths
        excluded_dirs = config.exclude_content_check_directory
        self.empty_directories: List[Path] = []

        roots = {Path(location).resolve() for location in locations_to_check}
        required_roots = {
            Path(location).resolve()
            for location in content_paths[:1] + source_paths[:1] + additional_paths
        }
        optional_plugin_roots = {
            Path(location).resolve() for location in content_paths[1:] + source_paths[1:]
        } - required_roots
        empty: Set[Path] = set()

        def report_error(error: OSError) -> None:
            if (
                isinstance(error, FileNotFoundError)
                and error.filename is not None
                and Path(error.filename) == root
                and root in optional_plugin_roots
            ):
                return
            print(self.add_error(f"Error accessing directory: {error}"))

        for root in roots:
            entries = []
            try:
                for current, directories, filenames in os.walk(root, onerror=report_error):
                    directory = Path(current)
                    children = [directory / name for name in directories]
                    entries.append((directory, children, filenames))
                    directories[:] = [
                        child.name for child in children
                        if not any(excluded in child.parts for excluded in excluded_dirs)
                        and not _is_link_or_reparse_point(child)
                    ]
                for directory, children, filenames in reversed(entries):
                    if directory not in roots and not filenames and all(child in empty for child in children):
                        empty.add(directory)
            except OSError as error:
                report_error(error)

        self.empty_directories = sorted(
            (directory for directory in empty if directory.parent not in empty),
            key=str,
        )
        self._empty_trees: Dict[Path, Set[Path]] = {
            directory: set() for directory in self.empty_directories
        }
        for directory in empty:
            top = directory
            while top.parent in empty:
                top = top.parent
            self._empty_trees[top].add(directory)
        for directory in self.empty_directories:
            print_empty_directory_warning(directory, self.add_warning)

    def _run_post_check(self) -> None:
        if self.empty_directories:
            ask_remove(self.empty_directories, self.add_error, expected_trees=self._empty_trees)


def run_check_empty_folders() -> None:
    EmptyFoldersCheck().run_check()


def _is_link_or_reparse_point(path: Path) -> bool:
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def ask_remove(
    empty_directories: List[Path],
    add_error: Optional[Callable[[str], str]] = None,
    log_message: Callable[[str], None] = print,
    expected_trees: Optional[Dict[Path, Set[Path]]] = None,
) -> None:
    print("\nDo you want to remove the following empty directories?\n")
    for path in empty_directories:
        print(f" - {path}")
    response = input("\nType 'yes' to confirm deletion: ").strip().lower()

    if response in ["yes", "y"]:
        for path in empty_directories:
            try:
                directories = []

                def raise_error(error: OSError) -> None:
                    raise error

                if _is_link_or_reparse_point(path):
                    raise OSError("Directory is a link or reparse point")
                for current, children, files in os.walk(path, onerror=raise_error):
                    directory = Path(current)
                    if files or any(_is_link_or_reparse_point(directory / child) for child in children):
                        raise OSError("Directory contents have changed since the scan")
                    directories.append(directory)
                if not directories:
                    raise OSError("Directory no longer exists")
                if expected_trees is not None and set(directories) != expected_trees[path]:
                    raise OSError("Directory contents have changed since the scan")
                for directory in reversed(directories):
                    directory.rmdir()
                    log_message(f"Deleted directory: {directory}")
            except OSError as e:
                message = f"Error deleting {path}: {e}"
                print(add_error(message) if add_error else message)
    else:
        log_message("\nNo directories were deleted.")

def print_empty_directory_warning(directory_path: Path, add_warning: Optional[Callable[[str], str]] = None) -> None:
    warning_message = f"Warning: Directory '{directory_path}' is empty."
    if add_warning:
        warning_message = add_warning(warning_message)
    print(bpl.color_set.yellow(warning_message))
