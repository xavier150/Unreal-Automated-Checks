from automatisation_check import base_check, bpl, project_version_utils


class ProjectVersionCheck(base_check.BaseCheck):
    name = "Project version"

    def _run_check(self) -> bool:
        if not project_version_utils.is_valid_app_version():
            print(bpl.color_set.red(self.add_error(f"Project version '{project_version_utils.get_project_version()}' is not valid!")))
            self.log_message("Expected format: [RELEASE].[MAJOR].[MILESTONE].[PATCH]-[PHASE][ITERATION]")
            self.log_message("Example: 1.0.0.0-ap19 more details: https://github.com/xavier150/MMVS/wiki/Versioning")
            return False

        return True


def run_check_project_version() -> bool:
    result = ProjectVersionCheck().run_check()
    if result is None:
        raise RuntimeError("Project version check did not return a result")
    return result