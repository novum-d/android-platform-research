#!/usr/bin/env python3
"""Install a user launchd schedule that calls Codex directly once a week."""

import os
from pathlib import Path
import plistlib
import shutil
import sys


LABEL = "jp.novumd.android-platform-research.freshness"


def main() -> int:
    if sys.platform != "darwin":
        raise SystemExit("この定期起動設定はmacOS専用です。")
    repo = Path(__file__).resolve().parent.parent
    codex = shutil.which("codex")
    if codex is None:
        raise SystemExit("PATH上にCodex CLIがありません。")
    results = Path.home() / "Library/Logs/android-platform-research-freshness"
    agent = Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist"
    # Keep the profile path stable across Nix/Home Manager upgrades.
    executable_path = str(Path(codex).parent)
    search_path = os.pathsep.join(
        dict.fromkeys([executable_path, "/usr/local/bin", "/opt/homebrew/bin",
                       "/usr/bin", "/bin", "/usr/sbin", "/sbin"])
    )
    instruction = (
        ".codex/prompts/check-official-freshness.mdを読み、その手順で公式情報の鮮度を"
        "確認してください。既存資料を更新せず、結果を日本語で報告してください。"
        "保存先はANDROID_RESEARCH_FRESHNESS_DIRです。"
    )
    definition = {
        "Label": LABEL,
        "ProgramArguments": [
            codex, "--search", "exec", "--cd", str(repo), "--approve-for-me",
            "--add-dir", str(results), "--color", "never",
            "--output-last-message", str(results / "latest.md"), instruction,
        ],
        "WorkingDirectory": str(repo),
        "EnvironmentVariables": {
            "PATH": search_path,
            "ANDROID_RESEARCH_FRESHNESS_DIR": str(results),
        },
        # launchd interprets this in the Mac's system timezone.
        "StartCalendarInterval": {"Weekday": 1, "Hour": 9, "Minute": 0},
        "StandardOutPath": str(results / "stdout.log"),
        "StandardErrorPath": str(results / "stderr.log"),
        "ProcessType": "Background",
    }
    results.mkdir(parents=True, exist_ok=True)
    agent.parent.mkdir(parents=True, exist_ok=True)
    agent.write_bytes(plistlib.dumps(definition))
    print(f"設定ファイル: {agent}")
    print(f"結果保存先: {results}")
    print("毎週月曜9:00（Macのシステム時刻）。launchctlでの登録は別途必要です。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
