import os
from pathlib import Path
from typing import Callable, List, Optional

from automatisation_check import base_check, bpl, check_utils, config, project_utils


class CopyrightInfoCheck(base_check.BaseCheck):
    name = "Copyright"

    def _run_check(self) -> None:
        """Check copyright information in source files using pathlib for file system operations."""
        project_default_game_data = project_utils.get_project_default_game_data(config.project_path)
        copyright_notice = project_default_game_data['/Script/EngineSettings.GeneralProjectSettings']['CopyrightNotice']
        locations_to_check: List[Path] = []
        locations_to_check += check_utils.get_project_and_plugin_source_paths()
        self.invalid_files: List[Path] = []

        for location in locations_to_check:
            location_path = Path(location)

            # Use pathlib's rglob to recursively find source files
            for file_path in location_path.rglob('*'):
                if file_path.is_file() and file_path.suffix in ('.h', '.cpp') or file_path.name.endswith('.Build.cs'):
                    # Invalid utf-8 bytes are reported by the encoding check, not here
                    with open(file_path, 'r', encoding='utf-8', errors='replace') as file:
                        first_line = file.readline().strip()
                    if copyright_notice not in first_line:
                        warning_message = (
                            f"Warning: '{file_path}' does not contain the expected copyright line. "
                            f"Expected: {copyright_notice} Current: {first_line}"
                        )
                        print(bpl.color_set.yellow(self.add_warning(warning_message)))
                        self.invalid_files.append(file_path)

    def _run_post_check(self) -> None:
        if self.invalid_files:
            ask_open_files(self.invalid_files)


def run_check_copyright_files() -> None:
    CopyrightInfoCheck().run_check()

def ask_open_files(
    file_paths: List[Path],
    add_error: Optional[Callable[[str], str]] = None,
    log_message: Callable[[str], None] = print,
) -> None:
    print("\nDo you want to open the following files?\n")
    for path in file_paths:
        print(f" - {path}")
    response = input("\nType 'yes' to open them all: ").strip().lower()

    if response in ["yes", "y"]:
        for path in file_paths:
            try:
                os.startfile(path)  # Windows only
                log_message(f"Opened: {path}")
            except OSError as e:
                message = f"Failed to open {path}: {e}"
                print(add_error(message) if add_error else message)
    else:
        log_message("No files were opened.")
