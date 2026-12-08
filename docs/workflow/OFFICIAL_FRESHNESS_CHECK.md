# Codexによる公式情報の定期確認

公式情報の鮮度は、週1回・毎週月曜9:00（日本時間）を基本とする。
新しい調査を始める前の手動確認も引き続き行う。

GitHub Actionsの`Validate repository structure`は削除した。
定期チェックはMacのlaunchdからCodex CLIを直接起動する。
この接続で利用できる定期タスク機能は既存タスクの参照・更新のみで、
新規作成はできないため、この方法を使用する。ChatGPTのScheduledへの登録ではない。

## 確認する内容

- AOSPの最新通常タグと、各版のscopeに登録された比較元・比較先との差。
- Behavior Changes、Compatの公開状態と、本文・適用条件・例外の変更候補。
- AGPのstable・preview、Release Notes・互換性条件と既存調査との差。

[定期確認プロンプト](../../.codex/prompts/check-official-freshness.md)を正本とする。
更新候補の検出、取得・解析失敗、構成不整合を分けて報告する。
初回・前回の記録なしは、その境界を明記する。
更新検知だけでは既存調査・scope・confidence・所有者の判断を書き換えない。

## Macへの登録

Codex CLIがインストール・認証済みで、このリポジトリを参照できることが前提。
CLIの通常の保存済み認証と利用設定を使い、モデルや認証情報を設定ファイルに埋め込まない。
Macが起動・ログインしている間に動く。スリープ中の実行は復帰後に遅れることがある。
Macのシステムタイムゾーンを`Asia/Tokyo`にする。

リポジトリのルートで実行する。

```sh
python3 scripts/install_freshness_schedule.py
plutil -lint "$HOME/Library/LaunchAgents/jp.novumd.android-platform-research.freshness.plist"
launchctl bootstrap "gui/$(id -u)" "$HOME/Library/LaunchAgents/jp.novumd.android-platform-research.freshness.plist"
launchctl print "gui/$(id -u)/jp.novumd.android-platform-research.freshness"
```

設定を変更した場合は、先に次で登録を外してから再生成・登録する。

```sh
launchctl bootout "gui/$(id -u)/jp.novumd.android-platform-research.freshness"
```

即時実行が必要な場合は次を使う。この操作は実際にCodexを起動する。
中間promptを同一セッションで実行する本調査とは別の、独立した定期チェックである。

```sh
launchctl kickstart "gui/$(id -u)/jp.novumd.android-platform-research.freshness"
```

## 結果を見る

結果保存先は`~/Library/Logs/android-platform-research-freshness/`。

- `latest.md`：直近のCodex実行が出力した最終回答。
- 日時付きMarkdown：タスクが保存した過去の確認結果。
- `state.json`：前回の正常取得結果と関連節の比較用データ。
- `stdout.log`・`stderr.log`：起動結果・Codexの進行状況・エラー。

結果には確認日時を記載する。起動・認証が失敗した場合は以前の`latest.md`が残るため、
新しい結果がない場合は`stderr.log`とlaunchdの終了状態を確認する。
定期チェックが発見した更新は、別途調査・再検証の対象として扱う。

## 手動検証

Actions削除後も次のコマンドは利用できる。

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
bash -n scripts/generate_target.sh
python3 scripts/validate_repository_structure.py
python3 scripts/validate_repository_structure.py --online
```

定期起動の設定作成、launchdへの登録、実際のCodex実行、結果の保存は別々に確認する。
登録だけをもって、最初の定期実行や公式本文の比較が成功したとは扱わない。

2026-12-08の導入時は、このMac（JST）でplist検証・CLI認証状態・launchd登録を確認した。
登録直後は`runs = 0`で、初回の定期実行・結果保存は未確認。週次の初回予定は
2026-12-14 09:00 JST。通常sandbox内のbootstrapは終了コード5となり、
ユーザー用launchdへの登録をsandbox外で実行して成功した。
構成検証と既存27テストは通過。手動のオンライン検証ではAGPの版未反映2件を検出した。

Codex CLIの動作は[OpenAI公式の非対話実行仕様](https://developers.openai.com/codex/noninteractive)を参照する。
