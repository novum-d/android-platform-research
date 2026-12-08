# Android 17 調査

このディレクトリでは、Android 17 固有の Behavior Change 調査を管理する。

## バージョンスコープ

現在の状況:
- Android 17 の公式ドキュメントと release tag は公開済み。
- AOSP 根拠は、`android-16.0.0_r4` と `android-17.0.0_r2` の明示的なタグ比較で確認する。
- この組み合わせは、2026-12-08 に [AOSP `platform/frameworks/base` の公式 refs](https://android.googlesource.com/platform/frameworks/base/+refs) で確認した Android 16 / 17 の最新通常リリースタグである。新規調査と既存調査の更新開始時には、ルート `AGENTS.md` の tag freshness rule に従って再確認する。

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r2

主な targetSdkVersion:
- targetSdkVersion 37

機械可読な正本:
- [research-scope.json](research-scope.json)

## 読み進め方

Android 17 固有の読み進め方は以下を参照する。

```text
android17/GETTING_STARTED.md
```

Codex / agent 向けの Android 17 固有指示は以下を参照する。

```text
android17/AGENTS.md
```

## ディレクトリ構成

| ディレクトリ | 目的 |
| --- | --- |
| `analysis/` | AOSP 差分から生成した候補ファイル、分類補助ファイル |
| `app-reports/` | 特定アプリ種別向けの横断調査レポート |
| `behavior-changes/` | Behavior Changeセクションごとの調査レポート、挙動比較、Android 17対応例 |
| `decisions/` | Android 17 調査に関する人間の判断ログ |
| `knowledge/` | Android 17 固有の関連概念や調査テーマ |
| `planning/` | Android 17 固有のバックログ / ロードマップ |
| `summaries/` | 顧客説明・社内共有用の 1ページ要約 |
| `templates/` | Android 17 用のレポート / 要約テンプレート |

## 主な索引

| 索引 | 目的 |
| --- | --- |
| [behavior-changes/README.md](behavior-changes/README.md) | Behavior Change調査レポート一覧 |
| [summaries/README.md](summaries/README.md) | 1ページ要約一覧 |
| [app-reports/README.md](app-reports/README.md) | 特定アプリ向け横断調査の一覧 |

## 現在のアプリ別レポート

| レポート | 対象範囲 |
| --- | --- |
| [Wireless camera companion](app-reports/wireless-camera-companion/investigation-report.md) | カメラ連携アプリ向けに、Bluetooth、local network、audio、security、native / ART、大画面 UI などを横断評価 |
| [Payment multi-app architecture](app-reports/payment-multi-app-architecture/investigation-report.md) | 顧客別サービスアプリとカメラ・NFC 等の機能別アプリへ分割する構成の状態管理、画面遷移、運用コスト、Android 16 / 17 リスクを横断評価 |

## バージョニング

Android 16 調査結果は上書きしない。

参照:

```text
../docs/VERSIONING.md
```

## 調査資料の読み方

結論・対応候補・対象条件・信頼度と未確認を先に確認する。詳細な根拠と検証条件は主レポート、
最初の判断材料は要約から読む。[共通書式](../docs/workflow/REPORT_FORMAT.md)に従い、書式更新と技術的な再検証は区別する。

- [全項目の技術的再検証（2026-12-08）](analysis/REVALIDATION_2026-12-08.md)
