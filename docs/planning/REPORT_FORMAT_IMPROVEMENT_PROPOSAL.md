# 調査レポートのフォーマット改善案

検討日: 2026-12-08。状態: **2026-12-08にユーザー承認済み**。
追加指示により、Android 16・17の全調査へ適用する。実際の書式は[運用書式](../workflow/REPORT_FORMAT.md)、
適用範囲と検証は[移行記録](../records/ANDROID_REPORT_FORMAT_MIGRATION.md)を参照する。
Build System成果物への適用は今回の範囲に含めない。以下は承認された検討内容を保持する。
対象はAndroidの詳細レポート・1ページ要約と、Build Systemの詳細調査・1ページサマリ・移行チェックリスト。

ユーザーの懸念は「情報量が多く、結論や必要な対応を見つけにくい」ことと、
「表・見出し・英語表記などの見た目」である。
docs_researcher・platform_researcher・build_researcherの読解結果を統括が整理した。
既存テンプレート・調査結果・タグ・信頼度は変更していない。技術的な再検証も行っていない。

## 推奨案

**冒頭を「結論→必要な対応→対象条件→未確認」に組み替え、証拠の詳細は後半に集約する。**
人が読む見出し・表の列名は日本語を基本にし、表は短い値の比較に使う。
API・分類ID・公式原文・機械的な状態値は意味を変えず保持する。

先に読める表示見本を作成した。見本内の技術内容は原本の再配置であり、最新性を確認した結果ではない。

- [Androidの1ページ要約の見本](format-previews/android-summary.md)
- [Build Systemの1ページサマリの見本](format-previews/build-system-summary.md)

見出しだけの変更よりも、読む順番と重複を見直す方が、結論と対応への到達を改善すると考える。
これは構成に基づく提案であり、読者テストや表示幅を変えた比較による実測ではない。

## 現状で探しにくい箇所

| 現物 | 読解で確認した問題 | 改善する方向 |
| --- | --- | --- |
| [Android16詳細テンプレート](../../android16/templates/customer-report-template.md)、[Android17詳細テンプレート](../../android17/templates/customer-report-template.md) | 要約は100行目。対応候補は約280〜320行目。分類・条件の欄が複数箇所にある | 冒頭に結論と対応の入口を置き、条件の詳細は1箇所へ |
| 同テンプレート | 文書名と主要章が同じH1。AOSP provenanceはURL・hash・commandを含む8列表 | H1を文書名1つにし、証拠はprojectごとの縦の記録へ |
| [Android16要約テンプレート](../../android16/templates/one-page-summary-template.md)、[Android17要約テンプレート](../../android17/templates/one-page-summary-template.md) | タグ・分類・条件表の後に要約と対応が来る | 結論と対応を先にし、調査metadataの詳細は原本へ |
| [AGPの既存サマリ](../../build-system/agp/summaries/agp-8.7-to-9.3-summary.md) | 必要対応は40行目以降。互換性表と最低要件に重複があり、対応・推奨手順・PR方針も別々に並ぶ | 対応の入口を先にし、環境比較は1回にまとめる |
| [Build System詳細テンプレート](../../build-system/templates/version-diff-template.md)、[サマリテンプレート](../../build-system/templates/one-page-summary-template.md) | 長文を含む6〜7列表や、複数の完成確認・事実再掲がある | 比較表と説明・手順を分け、必須項目を重複せず配置する |
| [AGPの既存チェックリスト](../../build-system/agp/checklists/agp-8.7-to-9.3-migration-checklist.md) | 番号付き手順の途中に無番号の環境要件・変更ファイル節が挟まる | 事前準備・対応・検証・差し戻しを一貫した手順へ |

代表例はAndroid16の[Adaptive layouts本編](../../android16/behavior-changes/target/device-form-factors/adaptive-layouts.md)と
[要約](../../android16/summaries/target/device-form-factors/adaptive-layouts-summary.md)、
Android17の[Bluetooth再ペアリング本編](../../android17/behavior-changes/all/connectivity/autonomous-repairing-bluetooth-bond-losses.md)と
[要約](../../android17/summaries/all/connectivity/autonomous-repairing-bluetooth-bond-losses-summary.md)、
AGPの[差分本編](../../build-system/agp/versions/agp-8.7-to-9.3.md)・上記サマリ・チェックリストを確認した。

## 候補の比較

| 候補 | 効果 | 負担・限界 |
| --- | --- | --- |
| 見出し・英語表記だけを整理 | 小さく導入できる | 結論までの距離や重複が残る |
| **結論・対応を先にし、要約と詳細の役割を整理** | 読み始めに対象・対応・不確実性を確認でき、証拠も保持できる | テンプレート、検証器、リンクの整合が必要 |
| 詳細の大部分を折りたたむ | 初期表示を短くできる | 表示環境に依存し、適用条件や未確認を見落としやすい |

初期導入は中央の案を推奨する。折りたたみは必要性が出た場合に補助として検討する。

## 共通の表示ルール案

- **冒頭:** 結論を2〜3文、対応を3〜5項目以内で示す。条件付きの対応は、その条件を省かない。
  調査状態、判断待ち、信頼度と不足証拠も短く示す。
- **見出し:** H1は文書名1つ、H2は主要章、H3は条件・証拠・変更項目にする。
  人向けの見出しへ毎回英語を併記しない。
- **表:** 同じ軸の比較、短い状態値、事実と根拠の対応に使う。目安は3〜4列とし、
  長い手順やURL・hash・commandを無理に1行へ入れない。比較に必要な表は列数だけで分割しない。
- **用語:** API、DSL、property、task、分類IDは原表記を保持する。説明は日本語を基本にし、
  補足が必要な訳語は初出だけ併記する。既存の[翻訳スタイルガイド](../translation/STYLE_GUIDE.md)と整合させる。
- **状態値:** 例として`High`の値は維持し、「信頼度: High（高）」等の日本語表示を添える。
  Research CompleteとDecision Complete、ExpectedとObservedを同じ表示へまとめない。
- **重複:** 適用条件・証拠の詳細は主レポートを正本とする。要約には結論に必要な条件を残し、
  完全な条件と根拠へリンクする。必要な注意まで削って短くしない。
- **空欄・記入例:** 完成文書に未使用の選択肢、書き方の説明、記入例を残さない。
  「該当なし」「未確認」「未実施」は区別して埋める。
- **日付:** 技術調査日・再検証日と、書式を直した日を分ける。形式変更だけで調査の鮮度を更新しない。

1ページ要約は、結論と対応への入口と位置づける。表示環境によって変わる厳密な紙面1ページを
初期の合格条件にはせず、冒頭から結論・対象条件・必要な対応・未確認を拾えるかで確認する。

## 成果物ごとの構成案

### Androidの詳細レポート

```text
文書名
  結論と対応
  対象条件と影響
    OSとtargetSdkVersionの違い、追加条件・例外、影響する実装
  対応と検証
    対応候補、期待結果と観測結果、未確認
  調査の根拠
    公式statement、AOSPソース文脈、差分解釈、gateとCompat情報
    project別の証拠ワークスペース
  調査情報と参照
  所有者の判断
  更新・再検証履歴
```

事実・観測・仮説・結論は該当内容の区分として保持する。
ソース文脈や適用条件を同じ文章で末尾へ再掲する形は避ける。
AOSP workspaceはprojectごとにremote・checkout・dirty riskを項目で記録し、
tag / resolved commitの比較だけを小さい表、比較コマンドをコードブロックにする。

### Build Systemの詳細調査

```text
文書名
  結論
  必要な確認・対応
  対象・調査条件（調査の起点を含む）
  必要環境と互換性
  変更点と影響
    変更一覧・deep dive有無と理由
    変更ごとの条件・検出・対応・根拠
  移行・検証計画
    更新の分離、PR構成、検証コマンド・範囲、差し戻し
  根拠と解釈（事実・観測・仮説・結論）
  残課題と所有者の判断
  参考資料・調査の完了確認
```

変更IDを使い、冒頭の対応から詳細条件・検出・根拠へ辿れるようにする。
リスクには対象条件・理由・限界を添え、所有者の最終的な深刻度・リリース判断と分ける。

### 1ページ要約と移行チェックリスト

要約は「結論」「必要な対応」「対象条件または必要環境」「検証と未確認」「根拠・判断状態」を基本にする。
全変更一覧、全テストケース、全参考資料、詳細コマンドは主レポートや専用資料へ置く。
最低要件・推奨値・互換性・主要根拠・検証方針・残課題・判断待ちを省略せず、短い説明と詳細リンクで示す。

Build Systemチェックリストは「対象→事前確認→現状記録→環境準備→対応→検証→差し戻し→完了確認」の順にする。
実行チェック・結果・対象projectの判断はproject側へ記録する既存ルールを維持する。
Androidの実装例・FAQ・挙動比較も既存の専用ディレクトリを使い、要約へコードを集約しない。

## 保持する情報と実装上の注意

| 情報 | 新構成での扱い |
| --- | --- |
| 調査version・tag・targetSdkVersion・分類・信頼度・例外 | 主レポートで全保持。要約にも適用判断に必要な条件と信頼度・未確認を表示 |
| 公式statement、AOSP project / remote / checkout / dirty risk / resolved hash / command、ソース文脈・差分・Compat情報 | 詳細の証拠節で全保持し、結論から辿れるようにする |
| Build変更一覧・deep dive理由、互換性、Minimum / Recommended、breaking change分類、影響module・検出方法 | 詳細の変更・環境節で全保持し、主要対応からリンクする |
| 検証候補・実行結果・test scope・rollback・follow-up・PR分割 | 対応・移行計画へ整理。未実施の検証を実施済みにしない |
| 事実・観測・仮説・結論、References、調査の完了条件、所有者の判断、再検証履歴 | 区別と記録を保持。調査完了を人間の最終判断にしない |

現在の[構成検証器](../../scripts/validate_repository_structure.py)は、英語語句の存在で多くの必須項目を検出する。
Androidのreport / templateでは`Original Documentation`・`Source Context Reviewed`・`Diff Interpretation`等、
AGPのsummary / checklistでは`Target`・`Outcome`・`Scope`等が検証に使われる。
日本語見出しへ変更する実装時は、日本語名と既存英語名の両方を認識する検証へ調整する必要がある。
英語をHTMLコメントに残すだけで検証を通す方法は採らない。

既存の[test](../../tests/test_validate_repository_structure.py)には、新形式の成功と、
必須情報を欠いた新形式の失敗、旧形式の継続動作を追加する候補がある。
見出しに依存するfragmentリンクと、指示・レビュー項目も同時に点検する。

AGP実例の`Should Verify / Optional / Separate`と共通分類の表示差も見つかったが、
単なる整形で分類を再解釈しない。意味の整理が必要な場合は別の確認事項として扱う。

## 採用後の進め方案

1. この提案と2つの表示見本で、読む順番・表の使い方・見出し表記を確認する。
2. テンプレート、翻訳スタイルガイド、必須項目の対応表、検証器・tests・参照リンクを一緒に調整する。
3. Android16/17を各1組、Build Systemをdetail / summary / checklistの1組に絞って適用する。
   個別の技術内容を変えず、調査日・tag・confidence・未確認・判断状態を保持する。
4. 作成担当と別のreviewerが下記の確認項目で新旧を比較する。
5. 問題がなければ新規調査へ適用する。過去の全レポートを一括で書き換えず、必要なものから移行する。

確認項目:

- 冒頭だけで「何が変わるか」「自分が対象か」「最初に何を確認するか」「何が未確認か」が分かるか。
- 対応の条件と例外が省かれていないか。重要な根拠・完全な適用条件へ辿れるか。
- 通常幅と狭い表示で、横長表・見出しの同格化・英語併記が読解を妨げないか。
- metadataと技術結論が維持され、必須項目の欠落を検証で検出できるか。

初回検討時点では、テンプレート・既存レポート・検証器の変更は行わなかった。
承認後、ユーザーの追加指示に従いAndroid 16・17全体の移行を実施する。
