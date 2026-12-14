"""Run Unreal's folder asset validation on project and selected plugin content."""

import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from typing import List

from .. import base_check
from .. import bpl
from .. import config
from .. import plugin_utils


class AssetValidationCheck(base_check.BaseCheck):
    def __init__(self, check_game: bool = True, check_plugins: bool = True) -> None:
        self.check_game = check_game
        self.check_plugins = check_plugins
        if check_game and check_plugins:
            self.name = "Asset Validation"
            self.log_name = "check_asset_validation.log"
        elif check_game:
            self.name = "Asset Validation (Game Folder)"
            self.log_name = "check_asset_validation_game.log"
        elif check_plugins:
            self.name = "Asset Validation (Plugin Folders)"
            self.log_name = "check_asset_validation_plugins.log"
        else:
            raise ValueError("Select the game folder, plugin folders, or both.")

    def run_check(self) -> None:
        print(f"- Checking {self.name}...")
        editor = config.unreal_cmd_path
        project = config.project_path.resolve()
        if not editor.is_file() or not project.is_file():
            print(f"Asset validation incomplete: editor or project missing: {editor}, {project}")
            return

        log_path = project.parent / "Saved" / "AutomatisationChecks" / self.log_name
        try:
            roots: List[str] = ["/Game"] if self.check_game else []
            if self.check_plugins:
                for plugin in sorted(plugin_utils.get_valid_plugin_path_list(project)):
                    data = plugin_utils.get_plugin_data(plugin)
                    if data is None:
                        print(f"Asset validation incomplete: cannot read plugin descriptor {plugin}")
                        return
                    if data.get("CanContainContent", False):
                        roots.append(f"/{plugin.stem}")
            if not roots:
                print("No non-excluded project plugin content folders to validate.")
                return

            log_path.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(prefix="asset_validation_", dir=log_path.parent) as directory:
                result_path = Path(directory) / "result.json"
                env = os.environ.copy()
                env["AUTOMATISATION_VALIDATION_ROOTS"] = json.dumps(roots)
                env["AUTOMATISATION_VALIDATION_RESULT"] = str(result_path)
                script = Path(__file__).with_name("unreal_validate_assets.py").resolve()
                command = [
                    str(editor), str(project),
                    f"-ExecutePythonScript={script}",
                    "-EnablePlugins=PythonScriptPlugin,DataValidation",
                    "-unattended", "-nop4", "-nosplash", "-NullRHI",
                    "-stdout", "-FullStdOutLogOutput", "-UTF8Output",
                ]
                print("Running: " + subprocess.list2cmdline(command))
                print(f"Validation can take several minutes. Log: {log_path}")
                with log_path.open("w", encoding="utf-8") as log:
                    process = subprocess.run(
                        command, cwd=project.parent, env=env, stdin=subprocess.DEVNULL,
                        stdout=log, stderr=subprocess.STDOUT, check=False,
                    )
                if process.returncode or not result_path.is_file():
                    print(f"Asset validation incomplete: exit code {process.returncode}. See {log_path}")
                    return
                with result_path.open("r", encoding="utf-8") as result_file:
                    report = json.load(result_file)
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            print(f"Asset validation incomplete: {error}. Log: {log_path}")
            return

        for root in report["empty_roots"]:
            print(f"No assets found in {root}; the folder may be empty or the plugin not mounted.")
        for issue in report["issues"]:
            color = bpl.color_set.red if issue["severity"] == "Error" else bpl.color_set.yellow
            print(color(f"{issue['severity']} in {issue['asset']}: {issue['message']}"))
        print(
            f"Asset validation: {report['checked']} checked, {report['invalid']} invalid, "
            f"{report['warnings']} with warnings, {report['skipped']} skipped, "
            f"{report['unable']} unable to validate. Log: {log_path}"
        )
        if report["empty_roots"] or report["unable"] or report["limit_reached"]:
            print("Asset validation coverage incomplete; see the report and log.")


def run_check_asset_validation() -> None:
    AssetValidationCheck().run_check()
