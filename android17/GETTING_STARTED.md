<a id="android-17-はじめにgetting-started"></a>

# Android 17 はじめに

このファイルは、Android 17 調査を進める時に読む場所をまとめる。

## バージョンスコープ

- 比較元: `android-16.0.0_r4` / targetSdkVersion 36
- 対象: `android-17.0.0_r2` / targetSdkVersion 37
- 機械可読な正本: [research-scope.json](research-scope.json)

## 読む順番

1. [README.md](README.md) で Android 17 の version scope を確認する
2. [research-scope.json](research-scope.json) で機械可読なtag・targetSdkVersion・出力先を確認する
3. [behavior-changes/README.md](behavior-changes/README.md) で Behavior Change 一覧と分類を見る
4. [behavior-changes/APPLICABILITY_CLASSIFICATION.md](behavior-changes/APPLICABILITY_CLASSIFICATION.md) で適用条件分類を確認する
5. [templates/customer-report-template.md](templates/customer-report-template.md) で調査レポートの書式を確認する
6. [templates/one-page-summary-template.md](templates/one-page-summary-template.md) で 1ページ要約の書式を確認する
7. Kotlin、Manifest、XML、native、testの対応例が必要な場合は [Android 17対応例テンプレート](templates/implementation-examples-template.md) を使う
8. Android 16 / 17 間の挙動差を比較する場合は [Android OS バージョン間挙動比較テンプレート](../docs/templates/android-os-version-behavior-comparison-template.md) を使う
9. 調査済み項目の差は [Android 16 → 17 挙動比較一覧](behavior-changes/version-comparisons/README.md) で確認する
10. 調査済み項目の実装・設定例は [Android 17対応例一覧](behavior-changes/implementation-examples/README.md) で確認する
11. [summaries/README.md](summaries/README.md) で要約一覧を確認する
12. 特定アプリ向けの横断評価は[アプリ別調査一覧](app-reports/README.md)で確認する
13. [decisions/DECISION_LOG.md](decisions/DECISION_LOG.md) で人間の判断ログを確認する

## 公式ドキュメント

主要ドキュメント（Primary documentation）:

- 全アプリ向け: https://developer.android.com/about/versions/17/behavior-changes-all
- Apps targeting Android 17+: https://developer.android.com/about/versions/17/behavior-changes-17
- Android 17 overview: https://developer.android.com/about/versions/17

注意:
- Android 17 の公式 Behavior Change 文書と `android-17.0.0_r2` release tag は公開済み。
- 公式一覧は更新されるため、比較一覧の確認日と未収録項目を併記する。
- AOSP evidence should use explicit tag comparisons from `android-16.0.0_r4` to `android-17.0.0_r2`.

## 計画とバックログ

| 確認したいこと（Need） | リンク（Link） |
| --- | --- |
| Android 17 planning | [planning/ROADMAP.md](planning/ROADMAP.md) |
| Android 17 backlog | [planning/RESEARCH_BACKLOG.md](planning/RESEARCH_BACKLOG.md) |

## Codex CLI

Codex CLI で Android 17 調査を実行する場合は、共通手順書を読んだ上で、このディレクトリの version scope と template path を使う。

通常の入力は公式 Behavior Change セクション URL 1件だけとする。Codex が公式セクションを解析し、version scope、category、output path を補完した中間プロンプトを `tmp/research-prompts/` に生成して、同じセッション内で調査を実行する。

```text
../docs/workflow/CODEX_CLI_RESEARCH_GUIDE.md
```

<a id="analysis-生成analysis-generation"></a>

## 分析補助資料の生成

最新の version scope で analysis files を再生成する場合:

```bash
VERSION_DIR=android17 scripts/generate_target.sh
```

tagとcodenameは[research-scope.json](research-scope.json)から読み取る。

## 調査資料の読み方

結論・対応候補・対象条件・信頼度と未確認を先に確認する。詳細な根拠と検証条件は主レポート、
最初の判断材料は要約から読む。[共通書式](../docs/workflow/REPORT_FORMAT.md)に従い、書式更新と技術的な再検証は区別する。
