"""Report Blueprint deprecation diagnostics using Unreal's native commandlet.

This checks compiler messages, not all deprecated declarations. Suppressed
diagnostics, unused deprecated members and level Blueprints may not be reported.
No C++ source files are scanned and the commandlet does not save compiled assets.
"""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from automatisation_check import base_check, bpl, config
from . import check_deprecated_bp_utils as utils


class DeprecatedBpCheck(base_check.BaseCheck):
    name = "Deprecated Blueprint"

    def run_check(self) -> None:
        self.clear_issues()
        print("- Checking Blueprint deprecation diagnostics...")
        editor = config.unreal_cmd_path
        project = config.project_path.resolve()
        if not editor.is_file() or not project.is_file():
            print(self.add_error(
                f"Blueprint deprecation check incomplete: editor or project missing: "
                f"{editor}, {project}"
            ))
            return

        log_path = project.parent / "Saved" / "AutomatisationChecks" / "check_deprecated_bp.log"
        try:
            assets = utils.get_asset_allow_list()
            if not assets:
                print("No project/plugin .uasset candidates found; Blueprint compilation skipped.")
                return
            log_path.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(prefix="bp_check_", dir=log_path.parent) as directory:
                allow_list = Path(directory) / "assets.txt"
                # LoadANSITextFileToStrings widens each byte; UTF-8 is not supported.
                allow_list.write_text("\n".join(assets) + "\n", encoding="latin-1")
                command = [
                    str(editor),
                    str(project),
                    "-run=CompileAllBlueprints",
                    f"-AllowListFile={allow_list.relative_to(project.parent)}",
                    "-unattended",
                    "-nop4",
                    "-nosplash",
                    "-NullRHI",
                    "-culture=en",
                    "-stdout",
                    "-FullStdOutLogOutput",
                    "-UTF8Output",
                ]
                print("Running: " + subprocess.list2cmdline(command))
                print(f"Compilation can take several minutes. Log: {log_path}")
                with log_path.open("w", encoding="utf-8") as log:
                    result = subprocess.run(
                        command,
                        cwd=project.parent,
                        stdin=subprocess.DEVNULL,
                        stdout=log,
                        stderr=subprocess.STDOUT,
                        check=False,
                    )
            report = utils.parse_compilation_log(log_path)
        except (OSError, UnicodeError) as error:
            print(self.add_error(f"Blueprint deprecation check incomplete: {error}. Log: {log_path}"))
            return

        classified = set(report.warnings + report.errors)
        for title, diagnostics, label, color in (
            ("Deprecated", report.findings, "Warning! Blueprint deprecation", bpl.color_set.yellow),
            ("Warnings", report.warnings, "Warning! Blueprint warning", bpl.color_set.yellow),
            ("Errors", report.errors, "Error! Blueprint error", bpl.color_set.red),
        ):
            print(f"\n--- {title} report ---")
            for asset, line_number, message in diagnostics:
                text = (
                    f"{label} at {asset}:\n"
                    f"{message}\n"
                    f"(log {log_path}:{line_number})"
                )
                if title == "Errors":
                    self.add_error(text)
                elif title == "Warnings" or (asset, line_number, message) not in classified:
                    self.add_warning(text)
                print(color(text))
            print(f"Found {len(diagnostics)} Blueprint {title.lower()} diagnostic(s).")
        print(
            f"Found {len(report.findings)} Blueprint deprecation diagnostic(s); "
            f"{report.compiled_assets} Blueprint asset(s) selected by Unreal."
        )
        if report.summary is None:
            print(self.add_error(
                f"Blueprint deprecation check incomplete: no compilation summary "
                f"(exit code {result.returncode}). See {log_path}"
            ))
        else:
            errors, warnings, failed_loads = report.summary
            print(
                f"Blueprint compiler: {errors} error(s), {warnings} warning(s), "
                f"{failed_loads} failed load(s)."
            )
            if result.returncode or errors or failed_loads:
                print(self.add_error(
                    f"Blueprint deprecation check incomplete: compilation/load failure "
                    f"(exit code {result.returncode}). See {log_path}"
                ))
            elif not report.findings:
                print("No Blueprint deprecation diagnostics emitted by the compiler.")
        print(
            "Coverage: project and non-excluded plugin Blueprint assets only; "
            "level Blueprints, unused declarations and suppressed diagnostics "
            "are not guaranteed to be detected."
        )


def run_check_deprecated_bp() -> None:
    DeprecatedBpCheck().run_check()
