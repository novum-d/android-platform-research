<a id="mediastore-version-lockdown"></a>

# MediaStoreのバージョン固定

## 結論と対応

MediaStoreのversion文字列はtarget36以上かつversionLockdownフラグが有効なら、DB UUIDと呼出UIDから生成するopaqueな値になる。r36にも同じ主要実装があるため、OSタグ差による新規hash処理の追加ではなく、公式の適用方針・compat既定状態・モジュール状態を分けて説明する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- `MediaStore#getVersion(...)` の戻り値を opaque string として扱い、format parsing を削除する。
- cross-app / cross-device correlation の input として使わない。
- 自アプリ cache invalidation では、保存済み token との equality comparison のみに留める。

### 主な未確認・制約

- アプリ更新・再インストール、仕事用プロファイル、ユーザーやvolumeの違いによるトークン変化は、原調査では実装からの推論を含む。端末上での実測結果と区別する。
- 戻り値をアプリ間比較/format parseする顧客実装は未調査。shared UIDでは同UIDで同値になり得るのでper-package固有保証とはしない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16/target36以上、MediaStore version文字列利用。 343977174=LOCKDOWN_MEDIASTORE_VERSIONは@EnabledSince(BAKLAVA)、versionLockdown flagと呼出UID。target35は既定旧形式。

### OS更新・targetSdkVersion・Compat条件

343977174=LOCKDOWN_MEDIASTORE_VERSIONは@EnabledSince(BAKLAVA)、versionLockdown flagと呼出UID。target35は既定旧形式。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- `MediaStore#getVersion(...)` の戻り値を opaque string として扱い、format parsing を削除する。
- cross-app / cross-device correlation の input として使わない。
- 自アプリ cache invalidation では、保存済み token との equality comparison のみに留める。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36にも343977174の@EnabledSince(BAKLAVA)とversionLockdownフラグを使う分岐がある。有効ならDB UUID＋呼出UIDのfarmHashFingerprint64文字列、無効ならdbVersion:UUIDを返す。比較元を常に旧形式とすることはできず、製品module／フラグ・target状態は未確認。
- 比較先・旧target（35）の期待挙動: Android16 r4／targetSdkVersion 35では343977174は既定無効なので、明示compat override等がなければ旧形式の分岐になる。戻り値のformatを解析せず、アプリ内でopaque tokenとして比較する。
- 比較先・新target（36）の期待挙動: Android16 r4／targetSdkVersion 36では343977174が既定有効で、versionLockdownフラグも有効ならDB UUID＋UIDからhashを返す。UID単位のためshared UIDまでパッケージ別に異なる値になるとは保証しない。r36にも同じ主要分岐が存在する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- アプリ更新・再インストール、仕事用プロファイル、ユーザーやvolumeの違いによるトークン変化は、原調査では実装からの推論を含む。端末上での実測結果と区別する。
- 戻り値をアプリ間比較/format parseする顧客実装は未調査。shared UIDでは同UIDで同値になり得るのでper-package固有保証とはしない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [MediaStore version lockdown](https://developer.android.com/about/versions/16/behavior-changes-16#mediastore-lockdown)
- 検証対象の説明: MediaStore.getVersion()はtargetSdkVersion 36以上でアプリごとに固有となり、形式を推測に利用しないよう求める。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/packages/providers/MediaProvider` / `src/com/android/providers/media/MediaProvider.java` — `LOCKDOWN_MEDIASTORE_VERSION|shouldLockdownMediaStoreVersion|final String input = dbUuid|Hashing.farmHashFingerprint64`。343977174 target36 gate+versionLockdown flag、DB UUID+UIDをopaque文字列化。

### 差分解釈

指定したr36／r4の両タグに343977174とDB UUID＋UID hash／旧形式の分岐が存在する。target36以上のcompat既定状態とversionLockdownフラグが結果を分けるため、比較元が常に旧形式だったとする追加差分の説明は訂正する。

比較元で確認した挙動: Android15 r36にも343977174の@EnabledSince(BAKLAVA)とversionLockdownフラグを使う分岐がある。有効ならDB UUID＋呼出UIDのfarmHashFingerprint64文字列、無効ならdbVersion:UUIDを返す。比較元を常に旧形式とすることはできず、製品module／フラグ・target状態は未確認。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「343977174=LOCKDOWN_MEDIASTORE_VERSIONは@EnabledSince(BAKLAVA)、versionLockdown flagと呼出UID。target35は既定旧形式。」であり、分類 `TARGET_SDK_36_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

アプリ更新・再インストール、仕事用プロファイル、ユーザーやvolumeの違いによるトークン変化は、原調査では実装からの推論を含む。端末上での実測結果と区別する。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

MediaStoreのversion文字列はtarget36以上かつversionLockdownフラグが有効なら、DB UUIDと呼出UIDから生成するopaqueな値になる。r36にも同じ主要実装があるため、OSタグ差による新規hash処理の追加ではなく、公式の適用方針・compat既定状態・モジュール状態を分けて説明する。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [MediaStoreのバージョン固定の要約](../../../summaries/target/security/mediastore-version-lockdown-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/packages/providers/MediaProvider`

- 公式リモートURL: https://android.googlesource.com/platform/packages/providers/MediaProvider
- チェックアウト先: `tmp/aosp-checkouts/MediaProvider`
- 比較元タグ・解決済みコミット: `android-15.0.0_r36` → `6c6fe3157b6e54d27e8c199ed062fecb7f2707d9`
- 比較先タグ・解決済みコミット: `android-16.0.0_r4` → `217515852d78543d1d7da39bd69d4e03957ee118`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/MediaProvider diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- src/com/android/providers/media/MediaProvider.java
```

## 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_36_CONDITIONAL` → `TARGET_SDK_36_CONDITIONAL`。信頼度: High → High。
- 今回の差分解釈: 指定したr36／r4の両タグに343977174とDB UUID＋UID hash／旧形式の分岐が存在する。target36以上のcompat既定状態とversionLockdownフラグが結果を分けるため、比較元が常に旧形式だったとする追加差分の説明は訂正する。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

- Android 16 target では `MediaStore#getVersion(...)` の戻り値が app ごとに unique になる behavior change として扱うべきである。
- AOSP evidence は `LOCKDOWN_MEDIASTORE_VERSION` Change ID、`@EnabledSince(BAKLAVA)`、`CompatChanges.isChangeEnabled(... uid)`、`hash(dbUuid + uid)` による戻り値生成で公式文書を支持している。
- targetSdkVersion 35 以下の Android 16 アプリには default では適用されない見込みであり、「Android 16 へ OS update しただけの影響」と「targetSdkVersion 36 化した時の影響」は分けて説明する必要がある。
- 自アプリ内 cache invalidation のための opaque equality token として使う実装は大きな変更不要の可能性が高い。
- format parsing、cross-app comparison、device / database / storage 状態の推測、fingerprinting input としての利用は Android 16 target で修正が必要である。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

#### 最初に確認する対応候補

- `MediaStore#getVersion(...)` の戻り値を opaque string として扱い、format parsing を削除する。

- cross-app / cross-device correlation の input として使わない。

- 自アプリ cache invalidation では、保存済み token との equality comparison のみに留める。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- アプリ更新・再インストール、仕事用プロファイル、ユーザーやvolumeの違いによるトークン変化は、原調査では実装からの推論を含む。端末上での実測結果と区別する。

### 対象条件と影響

<a id="applicability-classification"></a>

#### 適用条件分類

主分類: `TARGET_SDK_36_CONDITIONAL`

根拠:

- 公式文書は apps targeting Android 16 or higher としている。
- AOSP には `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` がある。
- Provider path は `CompatChanges.isChangeEnabled(LOCKDOWN_MEDIASTORE_VERSION, callingUid)` を確認している。
- さらに MediaProvider flag `versionLockdown()` が true であることが必要。
- 実質的な影響は `MediaStore#getVersion(...)` を呼び、戻り値の format / cross-app equality / identifying properties に依存するアプリに限定される。

OS version condition:

- Android 16 以上の MediaProvider behavior として扱う。
- Android 15 tag に guarded code は存在するが、公式 Android 16 behavior としての適用は Android 16 scope で説明する。

targetSdkVersion condition:

- targetSdkVersion 36 以上で `LOCKDOWN_MEDIASTORE_VERSION` が default enabled。
- targetSdkVersion 35 以下では compat change が default disabled と解釈され、legacy format が維持される見込み。

Compat framework:

- AOSP Change ID: `343977174`
- Default state evidence: `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`
- Official compat list evidence: 公式 compat framework changes ページでは該当 ID を確認できず。
- Force-enable / force-disable: AOSP compat gate はあるが、公式一覧未掲載のため顧客向けには「adb/app-compat で toggle 可能と断定しない」。

<a id="expected-behavior-matrix"></a>

#### 期待挙動の比較

| 条件 | 期待挙動 | 影響 |
|---|---|---|
| Android 16 / targetSdkVersion 35 | compat change default disabled。legacy `db.getVersion() + ":" + dbUuid` が返る見込み | OS update だけでは target 36 behavior は原則適用されない |
| Android 16 / targetSdkVersion 36 | `versionLockdown()` かつ compat enabled なら `hash(dbUuid + uid)` が返る | app ごとに unique。format parsing / cross-app comparison が壊れる |
| Android 15 / targetSdkVersion 36 | 公式 Android 16 behavior の対象外。tag 上に guarded code はあるが Android 15 端末挙動としては module / flag 依存 | Android 15 上の target 36 検証は参考扱い |

<a id="detailed-scenario-matrix"></a>

#### 詳細シナリオの比較

| 条件 | Expected behavior / check point |
|---|---|
| Android 16 / targetSdkVersion 36 / `MediaStore#getVersion(Context)` | `VOLUME_EXTERNAL_PRIMARY` の opaque token を返す。lockdown 有効なら calling UID に依存 |
| Android 16 / targetSdkVersion 36 / `MediaStore#getVersion(Context, volumeName)` | 指定 volume の database から token を返す。volume ごとに値が変わる可能性が高い |
| same app / repeated calls | database UUID と UID が同じなら安定する見込み |
| different apps / same device / same volume | UID が異なるため異なる token になる見込み |
| same app / after media DB changes | version API の intended use は substantial changes 検出。細かい item 差分は generation API で検証すべき |
| app update with same package | UID が維持される通常 update では token も維持される可能性が高い |
| app reinstall | UID 変更により token が変わる可能性がある |
| different Android users / profiles | UID / user context が異なり token が変わる可能性が高い |
| external volume | 指定 volume の database UUID に依存 |
| internal volume | volumeName が許容される場合は別 token になる可能性 |
| app parses version format | legacy の `number:uuid` 前提は破綻する |
| app only checks equality for own cache invalidation | 原則継続可能。ただし null / volume unavailable / reinstall などは扱う |
| app compares version across apps or devices | Android 16 target では成立しない前提として修正が必要 |

<a id="developer-impact"></a>

#### 開発者への影響

影響を受ける可能性が高いアプリ:

- `MediaStore#getVersion()` を使っているアプリ
- MediaStore version を自アプリ内 cache invalidation に使っているアプリ
- MediaStore version を複数アプリ間・複数端末間で比較しているアプリ
- MediaStore version string を parse / pattern-match しているアプリ
- MediaStore version から media database / provider / build / storage 状態を推測しているアプリ
- 写真・動画・音楽・ファイル管理・ギャラリー・バックアップ・同期アプリ
- media indexer / scanner state に依存するアプリ
- privacy / anti-fingerprinting 要件に関係する SDK / analytics library

自アプリ内の cache invalidation token として equality comparison だけを行う場合は、多くのケースで変更不要と考えられる。一方で、`:` 区切りを parse する、version number を取り出す、UUID を device/media database identifier として扱う、複数アプリ間で値を照合する実装は修正対象である。

### 対応と検証

<a id="recommended-action-candidates"></a>

#### 対応候補

- `MediaStore#getVersion(...)` の戻り値を opaque string として扱い、format parsing を削除する。
- cross-app / cross-device correlation の input として使わない。
- 自アプリ cache invalidation では、保存済み token との equality comparison のみに留める。
- media item 単位の差分検出には `MediaStore#getGeneration(...)` / generation-based query を検討する。
- app update / reinstall / work profile / volume unavailable 時の fallback を実装する。
- SDK / analytics library が MediaStore version を fingerprinting input にしていないか確認する。

<a id="test-considerations"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 36
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較
- 同一アプリで `getVersion()` を複数回呼んだ場合の安定性
- 異なるアプリで `getVersion()` を呼んだ場合の値の違い
- `getVersion(Context)` と `getVersion(Context, volumeName)` の違い
- media item 追加 / 削除 / 更新後の version 変化
- app update / reinstall 後の version 変化
- work profile / secondary user での version 変化
- external storage / internal storage / volumeName ごとの違い
- version string format を parse する既存コードの互換性
- cache invalidation が正しく動くか
- fingerprinting / cross-app correlation に使えなくなることの確認

### 調査の根拠

<a id="official-documentation-review"></a>

#### 公式ドキュメント確認

2026-07-03 に公式ドキュメントの該当セクションを再確認した。対象ページは 2026-07-01 UTC 更新として表示されていた。

確認した公式記述:

- Apps targeting Android 16 or higher では `MediaStore#getVersion()` がアプリごとに unique になる。
- version string から identifying properties を取り除き、fingerprinting 目的の悪用を防ぐ。
- アプリは version の format を仮定すべきではない。
- 本来の用途である「MediaStore の大きな変更を検出して cache を再スキャンする」使い方では、多くの場合 current behavior を変更する必要はない。
- 追加情報を推測する目的で使っている場合は影響を受ける可能性がある。

依頼文の Original statements / Applicability details と公式本文に実質差分は見つからなかった。

<a id="aosp-checkout-hygiene"></a>

#### AOSPチェックアウトの状態確認

`frameworks-base` は clean で、`android-15.0.0_r36` と `android-16.0.0_r4` tag が存在することを確認した。ただし、この behavior change の主要実装は `frameworks-base` ではなく MediaProvider module にある。

MediaProvider evidence:

- Repository: `platform/packages/providers/MediaProvider`
- From tag commit: `android-15.0.0_r36` = `c118118eb3f198764d5ad060a2b958a7b3484347`
- To tag commit: `android-16.0.0_r4` = `30d7b6964c6448b2c281efc989dd41c3068953cb`
- Local checkout: `tmp/aosp-checkouts/MediaProvider`

<a id="facts"></a>

#### 事実

<a id="public-api-surface"></a>

##### 公開API

`MediaStore#getVersion(Context)` と `MediaStore#getVersion(Context, String)` は Android 15 / Android 16 の API surface で signature 変更はない。

- `apex/framework/api/current.txt`
  - `getVersion(@NonNull Context)`
  - `getVersion(@NonNull Context, @NonNull String)`

Android 16 の `MediaStore.java` では、API doc が引き続き version string を opaque と説明している。`getVersion(Context)` は `VOLUME_EXTERNAL_PRIMARY` 向けの wrapper で、`getVersion(Context, String)` は `ContentProviderClient.call(GET_VERSION_CALL, ...)` を MediaProvider に送る。

Reviewed source:

- `apex/framework/java/android/provider/MediaStore.java`
  - `MediaStore#getVersion(Context)`
  - `MediaStore#getVersion(Context, String)`

<a id="provider-implementation"></a>

##### Providerの実装

MediaProvider は `GET_VERSION_CALL` を `getResultForGetVersion(Bundle)` に dispatch する。

Android 16 `MediaProvider.java` の実装では、volume 名から database を取得し、database UUID を取得したうえで次のどちらかを返す。

- lockdown 有効時: `dbUuid + calling uid` を `farmHashFingerprint64()` で hash 化した文字列
- lockdown 無効時: `db.getVersion() + ":" + dbUuid`

Reviewed source:

- `src/com/android/providers/media/MediaProvider.java`
  - `GET_VERSION_CALL`
  - `getResultForGetVersion(Bundle)`
  - `shouldLockdownMediaStoreVersion()`
- `src/com/android/providers/media/DatabaseHelper.java`
  - `getOrCreateUuid(SQLiteDatabase)`

この実装により、lockdown 有効時の戻り値は少なくとも calling UID に依存する。異なる UID のアプリでは同じ MediaProvider database / volume でも同一文字列にならないため、cross-app comparison や device-wide stable identifier としての利用は成立しにくくなる。

<a id="compat--feature-flag"></a>

##### 互換性設定と機能フラグ

AOSP には次の compat change がある。

- Change ID: `343977174`
- Symbol: `LOCKDOWN_MEDIASTORE_VERSION`
- Annotation: `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`
- Description in source: MediaStore versioning schema / format を更新し identifying properties を減らす。

`shouldLockdownMediaStoreVersion()` は次の 2 条件を両方要求する。

- MediaProvider aconfig flag `version_lockdown` が true
- `CompatChanges.isChangeEnabled(LOCKDOWN_MEDIASTORE_VERSION, callingUid)` が true

`mediaprovider_flags.aconfig` では `version_lockdown` が `is_fixed_read_only: true` で定義され、説明は MediaStore versioning を apps across でより unique にする flag となっている。

公式 compat framework changes ページでは、2026-07-03 の検索時点で `343977174` / `LOCKDOWN_MEDIASTORE_VERSION` の項目は見つからなかった。このため、force-enable / force-disable 可能性は公式一覧からは確認できない。ただし AOSP 上は `@ChangeId` と `CompatChanges.isChangeEnabled(...)` による compat gate が存在する。

<a id="observations"></a>

#### 観察

##### Android 15 baseline と Android 16 target の差分

`android-15.0.0_r36` と `android-16.0.0_r4` の MediaProvider source には、`LOCKDOWN_MEDIASTORE_VERSION`、`versionLockdown()`、`shouldLockdownMediaStoreVersion()`、hash 版 / legacy 版の分岐がどちらの tag にも存在する。

差分としては Android 16 側で `getVersion` の metrics logging と一部 documentation 変更が追加されているが、lockdown 分岐の中心ロジック自体は両 tag で大きく変わっていない。

解釈:

- この behavior change は public framework API signature の変更ではない。
- MediaProvider module 内の feature flag + compat change により、Android 16 / targetSdkVersion 36 以上のアプリに対して有効化される behavior と解釈する。
- Android 15 tag に同じ guarded code が存在することから、ソース上の存在だけで Android 15 端末に公式 Android 16 behavior が適用されるとは判断しない。公式 behavior change の適用範囲は Android 16 targeting apps として扱う。

<a id="previous-behavior"></a>

##### 変更前の挙動

lockdown 無効時は `db.getVersion() + ":" + dbUuid` が返る。ここには SQLite database schema version と database UUID が含まれるため、format を parse するアプリ、複数アプリ間で比較するアプリ、device/media database の識別材料として扱うアプリは、意図された opaque token の範囲を超えている。

<a id="target-behavior"></a>

##### 調査対象の挙動

lockdown 有効時は `dbUuid + callingUid` の hash が返る。database UUID は入力に残るが、生の `db.getVersion()` と `dbUuid` は返らない。calling UID を混ぜることで、同じ database / volume でも app ごとに異なる token になる。

<a id="cache-invalidation-semantics"></a>

##### キャッシュ無効化の意味と条件

公式 API doc は従来から、MediaStore を自アプリ cache に import している場合に「substantial changes」を検出する opaque version string として使うことを想定している。Android 16 の実装でも同じ app / same UID / same volume で比較する用途は残る。

ただし lockdown 有効時の実装は `db.getVersion()` を直接含めない。database UUID が変わるケースでは token が変わるが、media item の追加・削除・更新に対する細かい差分追跡には `MediaStore#getGeneration(...)` のほうが適している。version string の内部構造や単調性を仮定してはならない。

<a id="hypotheses"></a>

#### 仮説

- app update で UID が維持される場合、same app の version token は database UUID が変わらない限り維持される可能性が高い。
- uninstall / reinstall で UID が変わる場合、同じ package name でも token が変わる可能性がある。
- work profile / secondary user では calling UID と database / user context が異なるため、同じ package name でも token が異なる可能性が高い。
- external / internal volume の扱いは `volumeName` ごとに database selection が変わるため、volume ごとに token が異なる可能性が高い。

これらは AOSP implementation からの推論であり、端末上の実測で確認すべきである。

### 調査情報と参照

#### 調査メタデータ

- Androidバージョン: Android 16
- Version directory: `android16`
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 以前のtargetSdkVersion: 35
- 対象targetSdkVersion: 36
- Behavior Change section: MediaStore version lockdown
- 公式文書URL: https://developer.android.com/about/versions/16/behavior-changes-16#mediastore-lockdown
- Official documentation category: Security
- 適用条件分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date"></a>

##### 調査日

- 2026-08-22

<a id="公式ドキュメント再確認original-documentation-recheck"></a>

##### 公式ドキュメント再確認

- Android 16 の all-apps / target Behavior Change ページを再取得し、このレポートが参照する公式 section の掲載と適用範囲を再確認した。
- 公式ページの最終更新表示: all-apps: 2026-08-14 UTC / target: 2026-08-17 UTC。
- Android 16 compat framework 一覧も 2026-08-22 に再取得した。
- 既存の引用は短い要約として扱い、適用条件は公式ページ種別と AOSP gate の両方で再評価した。

<a id="aosp-証拠ワークスペースaosp-evidence-workspaces"></a>

##### AOSP 証拠ワークスペース


###### `platform/frameworks/base`

- AOSPプロジェクト: `platform/frameworks/base`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/base`
- チェックアウト先: `frameworks-base/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `396d32905ded85c082232bc510b525c9e372e585`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較コマンド: `git -C frameworks-base diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


###### `platform/packages/providers/MediaProvider`

- AOSPプロジェクト: `platform/packages/providers/MediaProvider`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/providers/MediaProvider`
- チェックアウト先: `tmp/aosp-checkouts/MediaProvider/`
- 作業ツリー: 展開中
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `6c6fe3157b6e54d27e8c199ed062fecb7f2707d9`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `217515852d78543d1d7da39bd69d4e03957ee118`
- 比較コマンド: `git -C tmp/aosp-checkouts/MediaProvider diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
- 作業ツリーの変更リスク・制約: 部分クローンの working tree 展開中。根拠は解決済みタグの object 比較だけを使用し、展開途中のファイルを含めない。


<a id="ソース文脈差分解釈の再確認source-context-reviewed--diff-interpretation"></a>

##### ソース文脈・差分解釈の再確認

- 各 official remote で Android 15 / 16 の最新通常リリースタグが `android-15.0.0_r36` / `android-16.0.0_r4` のままであることを確認した。
- 上表の project-level `--name-only` 比較を再実行し、既存本文の path / symbol 別 source context、gate、追加・削除・条件変更・既定値変更・差分なしの解釈を再確認した。
- タグと解決済み commit が既存調査の比較対象から変わっていないため、本文の evidence record を別タグへ機械的に置換していない。
- 実機 Observed は新規実施していない。既存の「未実施」「未確認」および不足根拠はそのまま維持した。

<a id="事実facts"></a>

##### 事実

- `android-15.0.0_r36` と `android-16.0.0_r4` は 2026-08-22 時点の最新通常リリースタグである。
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
- 全件再検証の横断記録は [`android16/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/target/security/mediastore-version-lockdown-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="key-evidence"></a>

#### 主要な根拠

- `MediaStore#getVersion(Context)` は `getVersion(context, VOLUME_EXTERNAL_PRIMARY)` を呼ぶ。
- `MediaStore#getVersion(Context, String)` は MediaProvider に `GET_VERSION_CALL` を送る。
- MediaProvider lockdown 有効時は `hash(dbUuid + callingUid)` を返す。
- MediaProvider lockdown 無効時は legacy format `db.getVersion() + ":" + dbUuid` を返す。
- AOSP compat Change ID は `343977174` / `LOCKDOWN_MEDIASTORE_VERSION`。
- 公式 compat framework changes ページでは該当 ID は確認できなかったため、force-enable / force-disable の顧客向け説明は断定しない。

<a id="expected-behavior"></a>

#### 期待挙動

| 条件 | 期待挙動 |
|---|---|
| Android 16 / targetSdkVersion 35 | legacy version format が維持される見込み |
| Android 16 / targetSdkVersion 36 | app ごとに unique な opaque token を返す |
| Android 15 / targetSdkVersion 36 | 公式 Android 16 behavior の対象外。module / flag 状態に依存する可能性があるため参考扱い |

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](mediastore-version-lockdown.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
