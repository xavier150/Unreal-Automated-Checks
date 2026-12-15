import importlib

from automatisation_check import automation_check_manager, base_check

if "automation_check_manager" in locals():
    importlib.reload(automation_check_manager)
if "base_check" in locals():
    importlib.reload(base_check)

from . import check_asset_naming
from . import check_asset_validation
from . import check_build_additional_files
from . import check_build_icon
from . import check_copyright_info
from . import check_deprecated_cpp
from . import check_deprecated_bp
from . import check_empty_folders
from . import check_encoding_files
from . import check_project_info
from . import check_project_version

if "check_asset_naming" in locals():
    importlib.reload(check_asset_naming)
if "check_asset_validation" in locals():
    importlib.reload(check_asset_validation)
if "check_build_additional_files" in locals():
    importlib.reload(check_build_additional_files)
if "check_build_icon" in locals():
    importlib.reload(check_build_icon)
if "check_copyright_info" in locals():
    importlib.reload(check_copyright_info)
if "check_deprecated_cpp" in locals():
    importlib.reload(check_deprecated_cpp)
if "check_deprecated_bp" in locals():
    importlib.reload(check_deprecated_bp)
if "check_empty_folders" in locals():
    importlib.reload(check_empty_folders)
if "check_encoding_files" in locals():
    importlib.reload(check_encoding_files)
if "check_project_info" in locals():
    importlib.reload(check_project_info)
if "check_project_version" in locals():
    importlib.reload(check_project_version)
