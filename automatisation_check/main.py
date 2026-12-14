from typing import Tuple

from . import base_check
from . import bpl
from .checks import check_asset_naming
from .checks import check_asset_validation
from .checks import check_build_additional_files
from .checks import check_build_icon
from .checks import check_copyright_info
from .checks import check_deprecated_cpp
from .checks import check_deprecated_bp
from .checks import check_empty_folders
from .checks import check_encoding_files
from .checks import check_project_info
from .checks import check_project_version

def main() -> None:
    bpl.advprint.print_simple_title("Automatisation checks")
    bpl.console_utils.clear_console()

    non_unreal_cmd_checks: Tuple[base_check.BaseCheck, ...] = (
        check_project_version.check_project_version.ProjectVersionCheck(),
        check_build_icon.check_build_icon.BuildIconCheck(),
        check_build_additional_files.check_build_additional_files.BuildAdditionalFilesCheck(),
        check_empty_folders.check_empty_folders.EmptyFoldersCheck(),
        check_encoding_files.check_encoding_files.EncodingFilesCheck(),
        check_deprecated_cpp.check_deprecated_cpp.DeprecatedCppCheck(),
        check_copyright_info.check_copyright_info.CopyrightInfoCheck(),
        check_asset_naming.check_asset_naming.AssetNamingCheck(),
    )
    project_info_check = check_project_info.check_project_info.ProjectInfoCheck()
    unreal_cmd_checks: Tuple[base_check.BaseCheck, ...] = (
        check_deprecated_bp.check_deprecated_bp.DeprecatedBpCheck(),
        check_asset_validation.check_asset_validation.AssetValidationCheck(
            check_game=True, check_plugins=False
        ),
        check_asset_validation.check_asset_validation.AssetValidationCheck(
            check_game=False, check_plugins=True
        ),
    )
    checks = non_unreal_cmd_checks + unreal_cmd_checks + (project_info_check,)

    print("Choose a check:")
    print("[1] ALL")
    print("[2] ALL except Unreal CMD")
    print("----------------------")
    for choice, check in enumerate(non_unreal_cmd_checks, start=3):
        print(f"[{choice}] Check {check.name}")
    print("----------------------")
    for choice, check in enumerate(unreal_cmd_checks, start=3 + len(non_unreal_cmd_checks)):
        print(f"[{choice}] (Unreal CMD) Check {check.name}")
    print("----------------------")
    project_info_choice = 3 + len(non_unreal_cmd_checks) + len(unreal_cmd_checks)
    print(f"[{project_info_choice}] Check {project_info_check.name}")
    print("----------------------")
    print("[0] Exit")

    while True:
        selection = input("Choice: ").strip()
        if selection == "0":
            return
        if selection == "1":
            selected_checks = checks
            break
        if selection == "2":
            selected_checks = non_unreal_cmd_checks + (project_info_check,)
            break

        try:
            check_index = int(selection) - 3
        except ValueError:
            check_index = -1

        if 0 <= check_index < len(checks):
            selected_checks = (checks[check_index],)
            break

        print("Invalid choice. Please select one of the listed numbers.")

    print("Start checks...")
    for check in selected_checks:
        check.run_check()
