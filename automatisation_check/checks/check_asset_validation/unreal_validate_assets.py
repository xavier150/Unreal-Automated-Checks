"""Executed by Unreal Editor, not by the host Python interpreter."""

import json
import os

import unreal


def main() -> None:
    roots = json.loads(os.environ["AUTOMATISATION_VALIDATION_ROOTS"])
    result_path = os.environ["AUTOMATISATION_VALIDATION_RESULT"]
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    registry.search_all_assets(True)

    assets = []
    empty_roots = []
    for root in roots:
        root_assets = registry.get_assets_by_path(root, recursive=True)
        if not root_assets:
            empty_roots.append(root)
            continue
        assets.extend(root_assets)

    settings = unreal.ValidateAssetsSettings()
    settings.skip_excluded_directories = False
    settings.show_if_no_failures = True
    settings.collect_per_asset_details = True
    settings.validation_usecase = unreal.DataValidationUsecase.MANUAL
    subsystem = unreal.get_editor_subsystem(unreal.EditorValidatorSubsystem)
    if subsystem is None:
        raise RuntimeError("The Unreal Data Validation subsystem is unavailable")
    _, results = subsystem.validate_assets_with_settings(assets, settings)

    issues = []
    for asset, details in results.assets_details.items():
        for severity, messages in (
            ("Error", details.validation_errors),
            ("Warning", details.validation_warnings),
        ):
            for message in messages:
                issue = {"asset": str(asset), "severity": severity, "message": str(message)}
                issues.append(issue)
                print("AUTOMATION_CHECK_ISSUE:" + json.dumps(issue, ensure_ascii=True), flush=True)

    report = {
        "checked": results.num_checked,
        "invalid": results.num_invalid,
        "warnings": results.num_warnings,
        "skipped": results.num_skipped,
        "unable": results.num_unable_to_validate,
        "limit_reached": results.asset_limit_reached,
        "empty_roots": empty_roots,
        "issues": issues,
    }
    with open(result_path, "w", encoding="utf-8") as result_file:
        json.dump(report, result_file, ensure_ascii=False)


if __name__ == "__main__":
    main()
