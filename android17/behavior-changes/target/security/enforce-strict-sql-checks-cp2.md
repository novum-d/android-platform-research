<a id="cp2-での-strict-sql-checks-の強制"></a>

# CP2での厳格なSQL検証の強制

## 結論と対応

Android 17 では、targetSdkVersion 37 以上のアプリが `READ_CONTACTS` permission なしで `ContactsContract.Data` table を query する場合、CP2 が strict SQL query validation を強制する、と公式文書は説明している。`StrictColumns` と `StrictGrammar` が有効になり、互換性のない query は exception になる。

ContactsProvider 側で targetSdkVersion ゲート、`READ_CONTACTS` permission 判定、`setStrictColumns` / `setStrictGrammar` の呼び出し、Compat ChangeId を確認できたため、信頼度は High とする。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

### 最初に確認する対応候補

- `READ_CONTACTS` なしの `ContactsContract.Data` query を棚卸しする。

- projection / selection / sort order を provider が許容する column と grammar に絞る。

- Contact Picker Session URI では custom `selection` / `selectionArgs` を使わない。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
### 主な未確認・制約

- 2026-08-22の再検証では、実機観測を新規実施していない。

## 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

### 分類スナップショット

主分類:
- TARGET_SDK_37_CONDITIONAL

公式文書からの初期適用条件判断:
- 公式文書は、targetSdkVersion 37 以上のアプリが `READ_CONTACTS` permission なしで `ContactsContract.Data` table にアクセスする場合、CP2 が strict SQL query validation を強制すると説明している。
- `StrictColumns` と `StrictGrammar` が有効になり、互換性のない query pattern は rejected され exception になる。
- `frameworks-base` では `READ_CONTACTS` permission、`ContactsContract.Data` API surface、`SQLiteQueryBuilder#setStrictColumns` / `setStrictGrammar` API は確認できた。
- 追加 checkout の `platform/packages/providers/ContactsProvider` で、targetSdkVersion 37 / permission 条件に応じて `setStrictColumns` / `setStrictGrammar` を有効化する実装を確認した。

<a id="適用条件分類applicability-classification"></a>

### 適用条件分類

適用される条件:
- [ ] targetSdkVersion に関係なく Android 17 の全アプリへ適用
- [ ] Android 17 以上かつ targetSdkVersion 37 以上で適用
- [x] targetSdkVersion 37 以上かつ追加の実行時条件を満たす場合に適用
- [ ] Mainline / Google Play system update に依存
- [ ] API 追加のみであり、挙動変更ではない
- [ ] 追加 evidence が必要

必要な実行時条件:
- Androidバージョン: Android 17 以上。
- targetSdkVersion: 公式文書上は 37 以上。
- Permission condition: `READ_CONTACTS` permission なし。
- API condition: `ContactsContract.Data` table query。
- Query condition: strict columns / strict grammar と互換性のない projection / selection / sort order / expression を使う。
- Contact Picker condition: Picker Session URI は別 path。公式文書上、custom `selection` / `selectionArgs` は非対応。

Compat framework:
- Change ID: `484953293`
- 変更名: `ENFORCE_STRICT_SQL_CHECKS`
- 既定状態: `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`
- テスト時に切り替え可能か: compat change と `enforce_strict_sql_checks` flag により切り替え可能

分類信頼度:
- High

分類根拠:
- 公式 Behavior Change 文書は targetSdkVersion 37 以上、`READ_CONTACTS` なし、`ContactsContract.Data` query、strict SQL validation を明示している。
- `frameworks-base` Android 17 tag では `SQLiteQueryBuilder#setStrictColumns` / `setStrictGrammar` API と `ContactsContract.Data` contract を確認できる。
- `platform/packages/providers/ContactsProvider` Android 17 tag では `ChangeIds.ENFORCE_STRICT_SQL_CHECKS = 484953293L`、`@EnabledAfter(BAKLAVA)`、`ContactsProvider2.canEnforceStrictSqlChecksForQueries()`、Data query path の `setStrictColumns(true)` / `setStrictGrammar(true)` を確認した。

### 開発者影響

影響を受ける可能性が高いアプリ:
- `READ_CONTACTS` なしで `ContactsContract.Data` を query するアプリ。
- raw SQL 的な selection / sort order / projection expression に依存するアプリ。
- Contact Picker session URI と通常の Data query を同じ query builder で扱うアプリ。

対応候補:
- `ContactsContract.Data` query を棚卸しする。
- provider が許容する column 名と grammar だけを使う。
- Contact Picker Session URI では custom `selection` / `selectionArgs` を渡さない。
- exception を想定した fallback を実装する。

### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-salesforce--hubspot--sansan-のような-crm-連絡先連携"></a>

#### 例1: Salesforce / HubSpot / Sansan のような CRM 連絡先連携

- 具体サービス例: Salesforce、HubSpot、Sansan、Eight。
- 影響を受ける実装パターン: `READ_CONTACTS` なしで `ContactsContract.Data` を query し、raw SQL 的な selection、projection expression、非許可 column を組み立てる実装。
- 発生条件: Android 17 / targetSdkVersion 37 以上、`READ_CONTACTS` なし、`ContactsContract.Data` query、strict columns / strict grammar と互換性のない query。
- ユーザーに見える症状: 連絡先候補の検索、名刺取り込み後の連絡先照合、CRM 連携が exception により失敗する可能性。
- 技術的に起きていること: ContactsProvider が `SQLiteQueryBuilder#setStrictColumns(true)` / `setStrictGrammar(true)` を有効化し、許可されない SQL grammar を拒否する。
- 推奨対応シーン: CRM / business card / sales enablement app の contacts query builder。
- 検証観点: `READ_CONTACTS` あり / なし、targetSdkVersion 36 / 37、Data URI、Contact Picker Session URI、selection / sort order / projection。
- 根拠: `ENFORCE_STRICT_SQL_CHECKS = 484953293L`、`@EnabledAfter(BAKLAVA)`、`ContactsProvider2.canEnforceStrictSqlChecksForQueries()`、Data query path の strict options。
- Confidence（信頼度）: High。
- 注意: 上記サービスで発生確認した事実ではない。実際の影響は ContactsProvider query の組み立て方に依存する。

<a id="例2example-2-google-contacts--outlook--whatsapp-の連絡先検索招待導線"></a>

#### 例2: Google Contacts / Outlook / WhatsApp の連絡先検索・招待導線

- 具体サービス例: Google Contacts、Microsoft Outlook、WhatsApp、Telegram の連絡先検索・招待 UI。
- 影響を受ける実装パターン: permission を持たない状態でも限定的な contacts data を query しようとし、独自 SQL fragment を再利用する実装。
- 発生条件: Android 17 / targetSdkVersion 37 で `READ_CONTACTS` が拒否・未付与のまま Data query を実行する場合。
- ユーザーに見える症状: 連絡先候補が表示されない、招待候補検索が失敗する、fallback UI へ遷移する可能性。
- 技術的に起きていること: permission なし path では strict SQL validation が適用され、従来許容されていた緩い query が拒否される。
- 推奨対応シーン: permission denied fallback、Contact Picker 併用、連絡先候補表示。
- 検証観点: permission grant / denied / revoked、exception handling、Contact Picker Session URI の selection 制限。
- 根拠: 公式文書の `READ_CONTACTS` なし条件と ContactsProvider の targetSdkVersion gate。
- Confidence（信頼度）: High。
- 注意: 上記サービスで発生確認した事実ではない。Google Contacts など privileged / platform app は一般アプリと条件が異なる可能性がある。

## 対応と検証

### 対応・検証の参照先

対応候補は冒頭および関連要約を参照する。個別の実施結果は既存の記録に従う。

## 調査の根拠

<a id="aosp-調査aosp-investigation"></a>

### AOSP 調査

#### チェックアウト状態

根拠利用前に確認したコマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list android-17.0.0_r1
```

結果:
- `frameworks-base` working tree: clean at the time of investigation.
- 比較元タグ: `android-16.0.0_r4` exists.
- 比較先タグ: `android-17.0.0_r1` exists.

<a id="関連ファイルrelated-files"></a>

#### 関連ファイル

frameworks-base で確認:
- `core/java/android/provider/ContactsContract.java`
- `core/java/android/database/sqlite/SQLiteQueryBuilder.java`
- `core/java/android/Manifest.java`
- `core/res/AndroidManifest.xml`
- `core/java/android/provider/ContactsPickerSessionContract.java`
- `core/java/android/provider/OWNERS`

追加で必要な AOSP project:
- なし。`tmp/aosp-checkouts/ContactsProvider` に `platform/packages/providers/ContactsProvider` の Android 16 / Android 17 tag を取得して確認済み。

差分確認メモ:
- 広域の `frameworks-base` tag diff では rename detection が skipped される警告が出るため、根拠確認では `--no-renames` と provider / sqlite / contact contract path 限定の diff を併用した。
- `ContactsContract.java` には directory provider permission に関する Android 17 追記があり、`ContactsPickerSessionContract.java` には Contact Picker session URI の selection / selectionArgs 制限文言が追加されている。
- ただし、通常の `ContactsContract.Data.CONTENT_URI` query に対して CP2 が `SQLiteQueryBuilder#setStrictColumns` / `setStrictGrammar` を targetSdkVersion 37 / `READ_CONTACTS` 条件で有効化する実装は `frameworks-base` では確認できない。
- ContactsProvider 側では `ChangeIds.java`、`ContactsProvider2.java`、`contactsprovider_flags.aconfig` を確認した。

<a id="確認したソース文脈source-context-reviewed"></a>

#### 確認したソース文脈

| ファイル / シンボル | Android 16 baseline | Android 17 behavior | 関連性 |
| --- | --- | --- | --- |
| `ContactsContract.Data` | Data table API surface | Data table API surface | app-facing query URI / schema。provider enforcement ではない。 |
| `SQLiteQueryBuilder#setStrictColumns` | API exists | API exists | 公式文書の strict columns option。CP2 が呼ぶかは provider 側確認が必要。 |
| `SQLiteQueryBuilder#setStrictGrammar` | API exists | API exists | 公式文書の strict grammar option。CP2 が呼ぶかは provider 側確認が必要。 |
| `Manifest.permission.READ_CONTACTS` | dangerous permission | dangerous permission | strict SQL 適用条件の permission。 |
| `ContactsPickerSessionContract` | Android 17 API surface に存在 | Contact Picker session URI contract | `READ_CONTACTS` を避ける代替 path。selection / selectionArgs 制限は provider 側確認が必要。 |
| `ChangeIds.ENFORCE_STRICT_SQL_CHECKS` | なし | `484953293L`、`@EnabledAfter(BAKLAVA)` | targetSdkVersion 37 gate。 |
| `ContactsProvider2.canEnforceStrictSqlChecksForQueries()` | なし | session provider forwarded query、または `READ_CONTACTS` なし + flag + compat change enabled で true | strict SQL 適用条件の本体。 |
| `ContactsProvider2` Data / Data ID query path | strict options 設定なし | `setStrictColumns(true)` / `setStrictGrammar(true)` を設定 | CP2 query enforcement 本体。 |

Source context の補足:
- 入口 / 呼出元: app の `ContentResolver.query(ContactsContract.Data.CONTENT_URI, ...)`。
- 関連性: strict SQL options は `SQLiteQueryBuilder` の機能で、ContactsProvider が Data query path で有効化する。
- Baseline Android behavior: Android 16 tag では `ENFORCE_STRICT_SQL_CHECKS` ChangeId と Data query path の strict options gate は確認できない。
- Target Android behavior: Android 17 tag では targetSdkVersion 37 以上、`READ_CONTACTS` なし、flag enabled、compat change enabled の場合に strict options が有効化される。
- Source diff type: added compat gate / changed condition / added enforcement。
- Excluded code paths: Telephony provider の restricted query helper、CallLog provider の strict SQL comment、SettingsProvider query builder は CP2 ではないため除外した。

<a id="事実観察仮説結論"></a>

#### 事実・観察・仮説・調査上の結論

事実:
- `frameworks-base` の `android-16.0.0_r4` と `android-17.0.0_r1` tag は存在し、調査時点の working tree は clean。
- 公式文書は targetSdkVersion 37 以上かつ `READ_CONTACTS` なしの `ContactsContract.Data` query に strict SQL validation が適用されると説明している。
- `SQLiteQueryBuilder#setStrictColumns` / `setStrictGrammar` は frameworks-base API surface に存在する。
- `platform/packages/providers/ContactsProvider` Android 17 tag に `ENFORCE_STRICT_SQL_CHECKS = 484953293L` と strict SQL gate がある。

観察:
- targetSdkVersion ゲート / permission gate は ContactsProvider 側で確認できた。
- Contact Picker session forwarded query は `READ_CONTACTS` なしでも strict SQL path に入る別条件として扱われる。

結論:
- `TARGET_SDK_37_CONDITIONAL` と分類する。
- Android 17 / targetSdkVersion 37 以上、`READ_CONTACTS` なし、`ContactsContract.Data` query、strict grammar と互換性のない query が条件。
- Confidence は High。

## 調査情報と参照

<a id="基本情報metadata"></a>

### 基本情報

<a id="調査対象-android-バージョンandroid-versions"></a>

#### 調査対象 Android バージョン

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

以前の targetSdkVersion:
- 36

対象 targetSdkVersion:
- 37

<a id="behavior-change-文書behavior-change-source"></a>

<a id="behavior-change-文書"></a>

#### 挙動変更の公式文書

文書:
https://developer.android.com/about/versions/17/behavior-changes-17

関連文書:
- https://developer.android.com/reference/android/provider/ContactsContract.Data
- https://developer.android.com/reference/android/Manifest.permission#READ_CONTACTS
- https://developer.android.com/reference/android/database/sqlite/SQLiteQueryBuilder#setStrictColumns(boolean)
- https://developer.android.com/reference/android/database/sqlite/SQLiteQueryBuilder#setStrictGrammar(boolean)
- https://developer.android.com/about/versions/17/features/contact-picker

セクション:
- Enforce strict SQL checks in CP2

ページ種別:
- Android 17 以上をターゲットにするアプリ

<a id="調査日investigation-date"></a>

#### 調査日

2026-06-19

<a id="信頼度confidence"></a>

#### 信頼度

- High

## 所有者の判断

<a id="人間の判断欄human-decision"></a>


最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

## 更新・再検証履歴

<a id="追加調査-todo"></a>

### 初回調査時の追加確認項目

- `platform/packages/providers/ContactsProvider` の Android 16 / Android 17 tag を取得する。
- `READ_CONTACTS` なしかつ targetSdkVersion 37 以上で `setStrictColumns(true)` / `setStrictGrammar(true)` を設定する箇所を確認する。
- Compat ChangeId、default state、exception type を確認する。

### 再検証記録（2026-08-22）

<a id="調査日investigation-date-1"></a>

#### 調査日

- 2026-08-22

<a id="公式ドキュメント再確認original-documentation-recheck"></a>

#### 公式ドキュメント再確認

- Android 17 の all-apps / target Behavior Change ページを再取得し、このレポートが参照する公式 section の掲載と適用範囲を再確認した。
- 公式ページの最終更新表示: all-apps / target: 2026-08-14 UTC。
- Android 17 compat framework 一覧は 2026-08-22 時点でも HTTP 404 のため、公式 Behavior Change 文書と AOSP annotation / gate を正とした。
- 既存の引用は短い要約として扱い、適用条件は公式ページ種別と AOSP gate の両方で再評価した。

<a id="aosp-証拠ワークスペースaosp-evidence-workspaces"></a>

#### AOSP 証拠ワークスペース


##### `platform/frameworks/base`

- AOSPプロジェクト: `platform/frameworks/base`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/base`
- チェックアウト先: `frameworks-base/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-16.0.0_r4` / `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較先タグ / 解決済みコミット: `android-17.0.0_r1` / `94b4c163b7dfe5ce3607f7bb8456f9573f7de57d`
- 比較コマンド: `git -C frameworks-base diff --no-renames --name-only android-16.0.0_r4 android-17.0.0_r1`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


##### `platform/packages/providers/ContactsProvider`

- AOSPプロジェクト: `platform/packages/providers/ContactsProvider`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/providers/ContactsProvider`
- チェックアウト先: `tmp/aosp-checkouts/ContactsProvider/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-16.0.0_r4` / `5821e66694f1075d15e48f9a7d073bddd7b34aa8`
- 比較先タグ / 解決済みコミット: `android-17.0.0_r1` / `3788ede92ad2ab5f69d7d5da740c1e449980949c`
- 比較コマンド: `git -C tmp/aosp-checkouts/ContactsProvider diff --no-renames --name-only android-16.0.0_r4 android-17.0.0_r1`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


<a id="ソース文脈差分解釈の再確認source-context-reviewed--diff-interpretation"></a>

#### ソース文脈・差分解釈の再確認

- 各 official remote で Android 16 / 17 の最新通常リリースタグが `android-16.0.0_r4` / `android-17.0.0_r1` のままであることを確認した。
- 上表の project-level `--name-only` 比較を再実行し、既存本文の path / symbol 別 source context、gate、追加・削除・条件変更・既定値変更・差分なしの解釈を再確認した。
- タグと解決済み commit が既存調査の比較対象から変わっていないため、本文の evidence record を別タグへ機械的に置換していない。
- 実機 Observed は新規実施していない。既存の「未実施」「未確認」および不足根拠はそのまま維持した。

<a id="事実facts"></a>

#### 事実

- `android-16.0.0_r4` と `android-17.0.0_r1` は 2026-08-22 時点の最新通常リリースタグである。
- 上表に再検証時の working tree 状態を記録し、official remote、両タグ、解決済み commit を確認した。展開中または dirty の working tree は根拠に使用していない。
- 公式 section と AOSP evidence の比較 pair は一致している。

<a id="観察observations"></a>

#### 観察

- 最新タグが変わっていないため、今回の再検証で既存の source diff 解釈を変更する新しい AOSP tag evidence は生じなかった。
- report 内に残る Medium / Low confidence、OEM / Mainline / QPR 条件、未確認の module enforcement は解消したものとして扱わない。

<a id="仮説hypotheses"></a>

#### 仮説

- 新しい仮説は追加しない。既存本文で仮説または可能性として記載した事項は、実機・製品 build・未確認 module の evidence が得られるまで事実へ昇格しない。

<a id="結論conclusions"></a>

#### 調査上の結論

- 既存本文の主分類、confidence、対応候補を維持する。既存の不足根拠がある場合はその制約も維持する。
- 全件再検証の横断記録は [`android17/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

#### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 17 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

## 要約の補足記録

[関連要約](../../../summaries/target/security/enforce-strict-sql-checks-cp2-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

### 対象

Android 17 Behavior Change

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

<a id="根拠evidence"></a>

### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-17
- AOSP checkout: `frameworks-base` と `tmp/aosp-checkouts/ContactsProvider` の `android-16.0.0_r4` / `android-17.0.0_r1` tag を確認。
- AOSP: `core/java/android/provider/ContactsContract.java` の `ContactsContract.Data`
- AOSP: `core/java/android/database/sqlite/SQLiteQueryBuilder.java` の `setStrictColumns` / `setStrictGrammar`
- AOSP: `core/res/AndroidManifest.xml` の `READ_CONTACTS`
- AOSP: `ContactsProvider/src/com/android/providers/contacts/ChangeIds.java` に `ENFORCE_STRICT_SQL_CHECKS = 484953293` と `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`。
- AOSP: `ContactsProvider2.java` の `canEnforceStrictSqlChecksForQueries()` は `READ_CONTACTS` なし、flag enabled、compat enabled を条件に true を返す。
- AOSP: `DATA` / `DATA_ID` query path は上記条件で `setStrictColumns(true)` / `setStrictGrammar(true)` を呼ぶ。
- 差分解釈: targetSdkVersion 37 以上かつ `READ_CONTACTS` なしで Data query validation が厳格化される changed condition。

### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](enforce-strict-sql-checks-cp2.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。
