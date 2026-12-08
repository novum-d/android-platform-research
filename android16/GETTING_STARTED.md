<a id="android-16-はじめにgetting-started"></a>

# Android 16 はじめに

このファイルは、Android 16 調査を進める時に読む場所をまとめる。

## バージョンスコープ

- 比較元: `android-15.0.0_r36` / targetSdkVersion 35
- 対象: `android-16.0.0_r4` / targetSdkVersion 36
- 機械可読な正本: [research-scope.json](research-scope.json)

## 読む順番

1. [README.md](README.md) で Android 16 のバージョンスコープを確認する
2. [research-scope.json](research-scope.json) で機械可読なtag・targetSdkVersion・出力先を確認する
3. [behavior-changes/README.md](behavior-changes/README.md) で Behavior Change 一覧と分類を見る
4. [behavior-changes/CASE_BASED_ACTION_GUIDE.md](behavior-changes/CASE_BASED_ACTION_GUIDE.md) で項目ごとのケース別対応手順を確認する
5. [behavior-changes/APPLICABILITY_CLASSIFICATION.md](behavior-changes/APPLICABILITY_CLASSIFICATION.md) で適用条件分類を確認する
6. [templates/customer-report-template.md](templates/customer-report-template.md) で調査レポートの書式を確認する
7. [templates/one-page-summary-template.md](templates/one-page-summary-template.md) で 1ページ要約の書式を確認する
8. 読者向け FAQ が必要な場合は [templates/behavior-change-faq-template.md](templates/behavior-change-faq-template.md) を使い、主レポートとは別のファイルにする
9. コード例や framework 別の移行例が必要な場合は [templates/implementation-examples-template.md](templates/implementation-examples-template.md) を使い、`behavior-changes/implementation-examples/` に置く
10. 調査済み項目の実装・設定例は [Android 16対応例一覧](behavior-changes/implementation-examples/README.md) で確認する
11. 複数の API / 実装方式について、実行時刻、callback の順序、fallback を比較する場合は [templates/runtime-behavior-comparison-template.md](templates/runtime-behavior-comparison-template.md) を使う
12. 同じ操作の Android 15 / 16 間の挙動差を比較する場合は [Android OS バージョン間挙動比較テンプレート](../docs/templates/android-os-version-behavior-comparison-template.md) を使う
13. 調査済み項目の Android 15 / 16 差は [Android 15 → 16 挙動比較一覧](behavior-changes/version-comparisons/README.md) で確認する
14. [summaries/README.md](summaries/README.md) で要約一覧を確認する
15. 特定アプリ向けの横断評価は[アプリ別調査一覧](app-reports/README.md)で確認する
16. [decisions/DECISION_LOG.md](decisions/DECISION_LOG.md) で人間の判断ログを確認する

## 計画とバックログ

| 確認したいこと | リンク |
| --- | --- |
| Android 16 の計画 | [planning/ROADMAP.md](planning/ROADMAP.md) |
| Android 16 のバックログ | [planning/RESEARCH_BACKLOG.md](planning/RESEARCH_BACKLOG.md) |

## Codex CLI

Codex CLI で Android 16 調査を実行する場合は、共通手順書を読んだ上で、このディレクトリのバージョンスコープとテンプレートのパスを使う。

```text
../docs/workflow/CODEX_CLI_RESEARCH_GUIDE.md
```

## 分析ファイルの生成

Android 16 の分析ファイルを再生成する場合:

```bash
VERSION_DIR=android16 scripts/generate_target.sh
```

tagとcodenameは[research-scope.json](research-scope.json)から読み取る。

## 調査資料の読み方

結論・対応候補・対象条件・信頼度と未確認を先に確認する。詳細な根拠と検証条件は主レポート、
最初の判断材料は要約から読む。[共通書式](../docs/workflow/REPORT_FORMAT.md)に従い、書式更新と技術的な再検証は区別する。
