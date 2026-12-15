from pathlib import Path
from typing import List

from automatisation_check import base_check, bpl, config, project_utils


class BuildIconCheck(base_check.BaseCheck):
    name = "Build icon"

    def run_check(self) -> None:
        self.clear_issues()
        print("- Checking build icon...")

        icon_not_found: List[Path] = []

        def check_icon(icon_filepath: Path) -> bool:
            # Check if the icon file exists
            if icon_filepath.is_file():
                return True
            else:
                icon_not_found.append(icon_filepath)
                return False

        project_path = project_utils.get_project_path(config.project_path)
        windows_icon_relative_path: Path = project_path / "Build" / "Windows" / "Application.ico"
        linux_icon_relative_path: Path = project_path / "Build" / "Linux" / "Application.png"

        # Check icons
        check_icon(windows_icon_relative_path)
        check_icon(linux_icon_relative_path)

        if len(icon_not_found) > 0:
            for icon in icon_not_found:
                print(bpl.color_set.red(self.add_error(f"The icon {icon} was not found!")))

            text: str = f'You can find the icons at the path: {config.splash_and_icons_path}\n'
            text += 'In Unreal Editor, go to Edit > Project Settings > Platforms > Windows/Linux and set the icon paths accordingly.'
            print(text)


def run_check_build_icon() -> None:
    BuildIconCheck().run_check()