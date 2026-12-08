<a id="cp2-data-view-における-pii-fields-の制限"></a>

# CP2データビューの個人識別情報（PII）フィールドの制限

## 結論と対応

Android17/target37以上のCP2 Data viewではraw-contactのPII関連column参照が制限される。全連絡先PIIが消える変更とせず、許可projectionとRawContacts URI等の正式経路を分ける。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- Data queryのprojectionを棚卸しし、不要PII columnを削除する。
- 必要なraw-contact情報は正式URIと必要権限を使う。

### 主な未確認・制約

- OEM/provider flag配布状態と実queryの観測は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- restrictPiiDataUriColumns flag、calling UIDのtarget37 Compat、Data projection。
- READ_CONTACTSの有無とは別のPII projection gate。

### OS更新・targetSdkVersion・Compat条件

RESTRICT_DATA_URI_COLUMNS437318646/@EnabledAfter(BAKLAVA)。isDataProjectionRestricted→sDataProjectionMapRestricted。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- Data queryのprojectionを棚卸しし、不要PII columnを削除する。
- 必要なraw-contact情報は正式URIと必要権限を使う。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4にも437318646の定義はあるがtarget36ではdefault無効。制限機構が17で初めて存在したとは主張せず、target/flagごとのprojection選択を比較する。
- 比較先・旧target（36）の期待挙動: Android17/target36は437318646のdefault無効で通常のData projectionを使う。手動Compat overrideは別条件。
- 比較先・新target（37）の期待挙動: Android17/target37はflag＋437318646有効でrestricted Data projectionへ切り替える。READ_CONTACTSの有無だけで回避されるgateではなく、全連絡先PII削除でもない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- OEM/provider flag配布状態と実queryの観測は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Restrict PII fields in CP2 data view](https://developer.android.com/about/versions/17/behavior-changes-17#restrict-pii-fields-cp2-data-view)
- 検証対象の説明: CP2 Data viewのACCOUNT_NAME/ACCOUNT_TYPE/ACCOUNT_TYPE_AND_DATA_SETをtarget37以上で制限する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/packages/providers/ContactsProvider` / `src/com/android/providers/contacts/ChangeIds.java` — `RESTRICT_DATA_URI_COLUMNS`。437318646/@EnabledAfter(BAKLAVA)を確認。16r4にも定義があるため、17でclass/IDが初追加とは説明しない。
- `platform/packages/providers/ContactsProvider` / `src/com/android/providers/contacts/ContactsProvider2.java` — `isDataProjectionRestricted / setTablesAndProjectionMapForData / sRawContactColumnsRestricted / sDataProjectionMapRestricted`。target37 Compatとfeature flagでData projectionを切り替える。残すraw-contact columnと一般の連絡先data全体を区別する本体。

### 差分解釈

Android 16側の該当pathを明示diffし、Android 17で追加または更新された条件と比較した。

比較元で確認した挙動: Android16r4にも437318646の定義はあるがtarget36ではdefault無効。制限機構が17で初めて存在したとは主張せず、target/flagごとのprojection選択を比較する。

Android 17 r1 → r2で再確認した点: Compat定義とrestricted projection切替は維持。r2はProjectionMap builderに再構成されるがsRawContactColumnsRestrictedの許可columnとsDataProjectionMapRestrictedの役割は同じ。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「RESTRICT_DATA_URI_COLUMNS437318646/@EnabledAfter(BAKLAVA)。isDataProjectionRestricted→sDataProjectionMapRestricted。」であり、分類 `TARGET_SDK_37_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

OEM/provider flag配布状態と実queryの観測は未検証。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android17/target37以上のCP2 Data viewではraw-contactのPII関連column参照が制限される。全連絡先PIIが消える変更とせず、許可projectionとRawContacts URI等の正式経路を分ける。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [CP2データビューの個人識別情報（PII）フィールドの制限の要約](../../../summaries/target/security/restrict-pii-fields-cp2-data-view-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/packages/providers/ContactsProvider`

- 公式リモートURL: https://android.googlesource.com/platform/packages/providers/ContactsProvider
- チェックアウト先: `tmp/aosp-checkouts/ContactsProvider`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `5821e66694f1075d15e48f9a7d073bddd7b34aa8`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `c0988b545c9fd3f920f1c6b1204a5fe613b0292e`
- 旧比較先タグ・解決済みコミット: `android-17.0.0_r1` → `3788ede92ad2ab5f69d7d5da740c1e449980949c`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/ContactsProvider diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- src/com/android/providers/contacts/ChangeIds.java
git -C tmp/aosp-checkouts/ContactsProvider diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- src/com/android/providers/contacts/ChangeIds.java
git -C tmp/aosp-checkouts/ContactsProvider diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- src/com/android/providers/contacts/ContactsProvider2.java
git -C tmp/aosp-checkouts/ContactsProvider diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- src/com/android/providers/contacts/ContactsProvider2.java
```

#### `platform/frameworks/base`

- 公式リモートURL: https://android.googlesource.com/platform/frameworks/base
- チェックアウト先: `frameworks-base`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `008444ab4b0b846a884dcbe6de97d8d5cd4e7451`
- 旧比較先タグ・解決済みコミット: `android-17.0.0_r1` → `94b4c163b7dfe5ce3607f7bb8456f9573f7de57d`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/provider/ContactsPickerSessionContract.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/provider/ContactsPickerSessionContract.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/provider/ContactsContract.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/provider/ContactsContract.java
```

## 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_37_CONDITIONAL` → `TARGET_SDK_37_CONDITIONAL`。信頼度: High → High。
- 今回の差分解釈: Compat定義とrestricted projection切替は維持。r2はProjectionMap builderに再構成されるがsRawContactColumnsRestrictedの許可columnとsDataProjectionMapRestrictedの役割は同じ。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、targetSdkVersion 37 以上のアプリに対し、CP2 の `ContactsContract.Data` data view から account PII に該当する `ACCOUNT_NAME`、`ACCOUNT_TYPE`、`ACCOUNT_TYPE_AND_DATA_SET` が制限される、と公式文書は説明している。

この変更は、`ContactsContract.Data` query の projection にこれらの columns を含めているアプリに影響する。代替は `RAW_CONTACT_ID` を使って `ContactsContract.RawContacts` から account 情報を取得する設計である。

信頼度は High とする。ContactsProvider 側で Compat ChangeId、targetSdkVersion ゲート、restricted projection map を確認した。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

#### 最初に確認する対応候補

- `ContactsContract.Data` query projection を棚卸しする。

- account columns が必要な場合は `RAW_CONTACT_ID` で `RawContacts` から取得する。

- `getColumnIndex()` が `-1` になるケースを防ぐ。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- TARGET_SDK_37_CONDITIONAL

公式文書からの初期適用条件判断:
- 公式文書は、targetSdkVersion 37 以上のアプリに対し、Contacts Provider 2 (CP2) の `ContactsContract.Data` data view から PII を含む `ACCOUNT_NAME`、`ACCOUNT_TYPE`、`ACCOUNT_TYPE_AND_DATA_SET` が制限されると説明している。
- 該当 columns が必要な場合は、`RAW_CONTACT_ID` で `ContactsContract.RawContacts` と join して RawContacts 側から取得するよう案内されている。
- `frameworks-base` では `ContactsContract.Data` / `RawContacts` / `DataColumnsWithJoins` の API surface と `RAW_CONTACT_ID` 境界を確認できた。
- 追加 checkout の `platform/packages/providers/ContactsProvider` で、projection filtering、targetSdkVersion ゲート、Compat ChangeId を確認した。

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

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
- API condition: `ContactsContract.Data` data view query。
- Column condition: `ACCOUNT_NAME`、`ACCOUNT_TYPE`、`ACCOUNT_TYPE_AND_DATA_SET` を projection / mapping で使う。
- Alternative path: `ContactsContract.Data.RAW_CONTACT_ID` を使って `ContactsContract.RawContacts` から account columns を取得する。

Compat framework:
- Change ID: `437318646`
- 変更名: `RESTRICT_DATA_URI_COLUMNS`
- 既定状態: `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`
- テスト時に切り替え可能か: compat change と `restrict_pii_data_uri_columns` flag により切り替え可能

分類信頼度:
- High

分類根拠:
- 公式 Behavior Change 文書は targetSdkVersion 37 以上と制限対象 columns を明示している。
- `frameworks-base` Android 17 tag では `ContactsContract.Data` / `RawContacts` API surface と `RAW_CONTACT_ID` は確認できる。
- `core/java/android/provider/OWNERS` は Contacts 関連 provider 実装の owner を `platform/packages/providers/ContactsProvider` と示す。
- `platform/packages/providers/ContactsProvider` Android 17 tag では `ChangeIds.RESTRICT_DATA_URI_COLUMNS = 437318646L`、`@EnabledAfter(BAKLAVA)`、`ContactsProvider2.isDataProjectionRestricted()`、`sRawContactColumnsRestricted` を確認した。

#### 開発者影響

影響を受ける可能性が高いアプリ:
- `ContactsContract.Data` query で `ACCOUNT_NAME`、`ACCOUNT_TYPE`、`ACCOUNT_TYPE_AND_DATA_SET` を projection に含めるアプリ。
- account 別の同期 / 表示 / grouping を Data view から直接行うアプリ。

対応候補:
- Data query の projection を棚卸しする。
- account 情報が必要な場合は `RAW_CONTACT_ID` で `RawContacts` を query する。
- column missing / `getColumnIndex()` が `-1` になるケースを防ぐ。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-salesforce--hubspot--sansan-の-account-別連絡先同期"></a>

##### 例1: Salesforce / HubSpot / Sansan のアカウント別連絡先同期

- 具体サービス例: Salesforce、HubSpot、Sansan、Eight、Microsoft Dynamics 365。
- 影響を受ける実装パターン: `ContactsContract.Data` の projection に `ACCOUNT_NAME`、`ACCOUNT_TYPE`、`ACCOUNT_TYPE_AND_DATA_SET` を含め、連絡先を account 別に分類・同期する実装。
- 発生条件: Android 17 / targetSdkVersion 37 以上で `ContactsContract.Data` data view から制限対象 PII columns を読む場合。
- ユーザーに見える症状: account 別の連絡先分類ができない、同期対象 account の判定が失敗する、CRM 連携で一部連絡先が未分類になる可能性。
- 技術的に起きていること: ContactsProvider が Data view の projection map から account PII columns を除外し、Data query から直接取得できなくなる。
- 推奨対応シーン: CRM sync、business card import、contact deduplication、account grouping。
- 検証観点: `getColumnIndex()`、projection mismatch、`RAW_CONTACT_ID` から `RawContacts` への追加 query、targetSdkVersion 36 / 37。
- 根拠: `RESTRICT_DATA_URI_COLUMNS = 437318646L`、`@EnabledAfter(BAKLAVA)`、`ContactsProvider2.sRawContactColumnsRestricted`、`isDataProjectionRestricted()`。
- Confidence（信頼度）: High。
- 注意: 上記サービスで発生確認した事実ではない。実際の影響は Data view projection の内容に依存する。

<a id="例2example-2-whatsapp--telegram--outlook-の連絡先候補招待機能"></a>

##### 例2: WhatsApp / Telegram / Outlook の連絡先候補・招待機能

- 具体サービス例: WhatsApp、Telegram、Microsoft Outlook、Gmail。
- 影響を受ける実装パターン: 連絡先候補や招待対象を account provider ごとに表示するため、Data view から account columns を直接読む実装。
- 発生条件: targetSdkVersion 37 以上で Data view query の projection に制限対象 columns を含める場合。
- ユーザーに見える症状: 「Google 連絡先」「Exchange 連絡先」など account 別表示が欠落する、候補の grouping が変わる可能性。
- 技術的に起きていること: account PII は Data view ではなく RawContacts から `RAW_CONTACT_ID` 経由で取得する設計に移行する必要がある。
- 推奨対応シーン: contacts picker replacement、invite screen、account-scoped sync。
- 検証観点: RawContacts query fallback、permission state、cursor column handling、空 / missing column 時の UI。
- 根拠: 公式文書の代替 path と AOSP の restricted projection map。
- Confidence（信頼度）: High。
- 注意: 上記サービスで発生確認した事実ではない。platform / privileged app は一般アプリと条件が異なる可能性がある。

### 対応と検証

#### 対応・検証の参照先

対応候補は冒頭および関連要約を参照する。個別の実施結果は既存の記録に従う。

### 調査の根拠

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

##### チェックアウト状態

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

##### 関連ファイル

frameworks-base で確認:
- `core/java/android/provider/ContactsContract.java`
- `core/api/current.txt`
- `core/java/android/provider/OWNERS`
- `core/java/android/provider/ContactsPickerSessionContract.java`

追加で必要な AOSP project:
- なし。`tmp/aosp-checkouts/ContactsProvider` に `platform/packages/providers/ContactsProvider` の Android 16 / Android 17 tag を取得して確認済み。

差分確認メモ:
- 広域の `frameworks-base` tag diff では rename detection が skipped される警告が出るため、根拠確認では `--no-renames` と provider / sqlite / contact contract path 限定の diff を併用した。
- `ContactsContract.java` と `ContactsPickerSessionContract.java` には Android 17 の Contacts API / picker session contract 差分があるが、`ContactsContract.Data` data view の projection filtering 本体は確認できない。
- `SQLiteConnection` の trace 差分や SQLite 周辺の一般差分は CP2 の projection filtering ではないため除外した。
- ContactsProvider 側では `ChangeIds.java`、`ContactsProvider2.java`、`contactsprovider_flags.aconfig`、`ContactsProvider2Test.java` を確認した。

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 16 baseline | Android 17 behavior | 関連性 |
| --- | --- | --- | --- |
| `ContactsContract.Data` | Data table API surface | Data table API surface | app-facing query URI / columns の定義。filtering 実装ではない。 |
| `ContactsContract.DataColumnsWithJoins` | Data query returned columns の contract | 同じ | Data view が join column を返す contract。 |
| `ContactsContract.Data.RAW_CONTACT_ID` | RawContacts への参照 column | 同じ | 公式文書が示す代替 join path。 |
| `ContactsContract.RawContacts` | account columns を持つ raw contact API | 同じ | 制限対象 PII columns の代替取得先。 |
| `ContactsPickerSessionContract` | なし | Contact Picker session URI contract | `READ_CONTACTS` なしの代替取得 path として関連するが、通常の Data view projection filtering ではない。 |
| `core/java/android/provider/OWNERS` | Contacts owner は ContactsProvider | 同じ | 実 enforcement が別 project にあることを示す。 |
| `ContactsProvider2.sRawContactColumnsRestricted` | なし | `ACCOUNT_NAME` / `ACCOUNT_TYPE` / `ACCOUNT_TYPE_AND_DATA_SET` を含まない restricted map | Data view projection から対象 PII columns を除外する本体。 |
| `ContactsProvider2.isDataProjectionRestricted()` | なし | `restrictPiiDataUriColumns()` と `CompatChanges.isChangeEnabled(RESTRICT_DATA_URI_COLUMNS)` を確認 | feature flag と compat gate。 |
| `ChangeIds.RESTRICT_DATA_URI_COLUMNS` | なし | `437318646L`、`@EnabledAfter(BAKLAVA)` | targetSdkVersion 37 gate。 |

Source context の補足:
- 入口 / 呼出元: app の `ContentResolver.query(ContactsContract.Data.CONTENT_URI, projection, ...)`。
- 関連性: `frameworks-base` は API contract を定義し、ContactsProvider が Data view query の projection map を選択する。
- Baseline Android behavior: Android 16 tag では restricted projection map / compat gate は確認できない。
- Target Android behavior: Android 17 tag では targetSdkVersion 37 以上で compat change が有効になると restricted projection map が選ばれる。
- Source diff type: added compat gate / changed projection map。
- Excluded code paths: CallLog / Telephony / SystemUI の ContactsContract 利用箇所は provider enforcement ではないため除外した。

<a id="事実観察仮説結論"></a>

##### 事実・観察・仮説・調査上の結論

事実:
- `frameworks-base` の `android-16.0.0_r4` と `android-17.0.0_r1` tag は存在し、調査時点の working tree は clean。
- 公式文書は targetSdkVersion 37 以上で CP2 data view の PII columns が制限されると説明している。
- `ContactsContract.Data`、`ContactsContract.RawContacts`、`RAW_CONTACT_ID` は frameworks-base API surface に存在する。
- `platform/packages/providers/ContactsProvider` Android 17 tag に `RESTRICT_DATA_URI_COLUMNS = 437318646L` と restricted projection map がある。

観察:
- provider query projection filtering と targetSdkVersion ゲートは ContactsProvider 側で確認できた。
- 対象 columns は Data view から除外されるが、RawContacts 側の account columns は代替 path として残る。

結論:
- `TARGET_SDK_37_CONDITIONAL` と分類する。
- Android 17 / targetSdkVersion 37 以上かつ `ContactsContract.Data` で対象 PII columns を読む場合に影響する。
- Confidence は High。

### 調査情報と参照

<a id="基本情報metadata"></a>

#### 基本情報

<a id="調査対象-android-バージョンandroid-versions"></a>

##### 調査対象 Android バージョン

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

##### 挙動変更の公式文書

文書:
https://developer.android.com/about/versions/17/behavior-changes-17

関連文書:
- https://developer.android.com/reference/android/provider/ContactsContract.Data
- https://developer.android.com/reference/android/provider/ContactsContract.RawContacts
- https://developer.android.com/reference/android/provider/ContactsContract.SyncColumns#ACCOUNT_NAME
- https://developer.android.com/reference/android/provider/ContactsContract.SyncColumns#ACCOUNT_TYPE
- https://developer.android.com/reference/android/provider/ContactsContract.RawContactsColumns#ACCOUNT_TYPE_AND_DATA_SET

セクション:
- Restrict PII fields in CP2 data view

ページ種別:
- Android 17 以上をターゲットにするアプリ

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-19

<a id="信頼度confidence"></a>

##### 信頼度

- High

### 所有者の判断

<a id="人間の判断欄human-decision"></a>


最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

### 更新・再検証履歴

<a id="追加調査-todo"></a>

#### 初回調査時の追加確認項目

- 実機または provider test で `getColumnIndex()` / projection mismatch 時の app-visible cursor behavior を確認する。
- release config における `restrict_pii_data_uri_columns` flag default を確認する。

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date-1"></a>

##### 調査日

- 2026-08-22

<a id="公式ドキュメント再確認original-documentation-recheck"></a>

##### 公式ドキュメント再確認

- Android 17 の all-apps / target Behavior Change ページを再取得し、このレポートが参照する公式 section の掲載と適用範囲を再確認した。
- 公式ページの最終更新表示: all-apps / target: 2026-08-14 UTC。
- Android 17 compat framework 一覧は 2026-08-22 時点でも HTTP 404 のため、公式 Behavior Change 文書と AOSP annotation / gate を正とした。
- 既存の引用は短い要約として扱い、適用条件は公式ページ種別と AOSP gate の両方で再評価した。

<a id="aosp-証拠ワークスペースaosp-evidence-workspaces"></a>

##### AOSP 証拠ワークスペース


###### `platform/frameworks/base`

- AOSPプロジェクト: `platform/frameworks/base`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/base`
- チェックアウト先: `frameworks-base/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-16.0.0_r4` / `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較先タグ / 解決済みコミット: `android-17.0.0_r1` / `94b4c163b7dfe5ce3607f7bb8456f9573f7de57d`
- 比較コマンド: `git -C frameworks-base diff --no-renames --name-only android-16.0.0_r4 android-17.0.0_r1`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


###### `platform/packages/providers/ContactsProvider`

- AOSPプロジェクト: `platform/packages/providers/ContactsProvider`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/providers/ContactsProvider`
- チェックアウト先: `tmp/aosp-checkouts/ContactsProvider/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-16.0.0_r4` / `5821e66694f1075d15e48f9a7d073bddd7b34aa8`
- 比較先タグ / 解決済みコミット: `android-17.0.0_r1` / `3788ede92ad2ab5f69d7d5da740c1e449980949c`
- 比較コマンド: `git -C tmp/aosp-checkouts/ContactsProvider diff --no-renames --name-only android-16.0.0_r4 android-17.0.0_r1`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


<a id="ソース文脈差分解釈の再確認source-context-reviewed--diff-interpretation"></a>

##### ソース文脈・差分解釈の再確認

- 各 official remote で Android 16 / 17 の最新通常リリースタグが `android-16.0.0_r4` / `android-17.0.0_r1` のままであることを確認した。
- 上表の project-level `--name-only` 比較を再実行し、既存本文の path / symbol 別 source context、gate、追加・削除・条件変更・既定値変更・差分なしの解釈を再確認した。
- タグと解決済み commit が既存調査の比較対象から変わっていないため、本文の evidence record を別タグへ機械的に置換していない。
- 実機 Observed は新規実施していない。既存の「未実施」「未確認」および不足根拠はそのまま維持した。

<a id="事実facts"></a>

##### 事実

- `android-16.0.0_r4` と `android-17.0.0_r1` は 2026-08-22 時点の最新通常リリースタグである。
- 上表に再検証時の working tree 状態を記録し、official remote、両タグ、解決済み commit を確認した。展開中または dirty の working tree は根拠に使用していない。
- 公式 section と AOSP evidence の比較 pair は一致している。

<a id="観察observations"></a>

##### 観察

- 最新タグが変わっていないため、今回の再検証で既存の source diff 解釈を変更する新しい AOSP tag evidence は生じなかった。
- report 内に残る Medium / Low confidence、OEM / Mainline / QPR 条件、未確認の module enforcement は解消したものとして扱わない。

<a id="仮説hypotheses"></a>

##### 仮説

- 新しい仮説は追加しない。既存本文で仮説または可能性として記載した事項は、実機・製品 build・未確認 module の evidence が得られるまで事実へ昇格しない。

<a id="結論conclusions"></a>

##### 調査上の結論

- 既存本文の主分類、confidence、対応候補を維持する。既存の不足根拠がある場合はその制約も維持する。
- 全件再検証の横断記録は [`android17/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 17 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/target/security/restrict-pii-fields-cp2-data-view-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

#### 対象

Android 17 Behavior Change

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

<a id="根拠evidence"></a>

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-17
- AOSP checkout: `frameworks-base` と `tmp/aosp-checkouts/ContactsProvider` の `android-16.0.0_r4` / `android-17.0.0_r1` tag を確認。
- AOSP: `ContactsProvider/src/com/android/providers/contacts/ChangeIds.java` に `RESTRICT_DATA_URI_COLUMNS = 437318646` と `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`。
- AOSP: `ContactsProvider2.java` の `sRawContactColumnsRestricted` は account PII columns を除外する。
- AOSP: `setTablesAndProjectionMapForData(...)` は `isDataProjectionRestricted()` により restricted projection map を選択する。
- 差分解釈: targetSdkVersion 37 以上で projection map が制限版に切り替わる changed condition。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](restrict-pii-fields-cp2-data-view.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
