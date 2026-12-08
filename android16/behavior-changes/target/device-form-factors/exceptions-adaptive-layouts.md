

# Exceptions 調査レポート

## 結論と対応

game、利用者のaspect ratio設定による既定動作選択、sw600dp未満は大画面制約無視の例外。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- `targetSdkVersion 36`化前に、large screen / foldable / tablet / desktop windowingで固定方向 / 固定aspect ratio / サイズ変更不可を前提とするUIを洗い出す。
- game は `android:appCategory="game"` または `ApplicationInfo.category` が期待通り game になっているか確認する。
- user aspect ratio settings を変えたときの display mode、pillarboxing、bounds、activity recreation を確認する。

### 主な未確認・制約

- ゲームの例外はカテゴリ設定、ユーザーの例外はアスペクト比設定の条件に依存する。OEM・DeviceConfigによる小画面への上書きは、標準の大画面向け適用条件と区別する。
- 宣言値/getter値の保持と実効window policyは別。画面崩れ・状態喪失はアプリ依存であり実機未実施。target37のopt-out廃止は17側の別証拠として扱う。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16/target36以上のadaptive layout規則に対する例外。 357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

### OS更新・targetSdkVersion・Compat条件

357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- `targetSdkVersion 36`化前に、large screen / foldable / tablet / desktop windowingで固定方向 / 固定aspect ratio / サイズ変更不可を前提とするUIを洗い出す。
- game は `android:appCategory="game"` または `ApplicationInfo.category` が期待通り game になっているか確認する。
- user aspect ratio settings を変えたときの display mode、pillarboxing、bounds、activity recreation を確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36のuniversal-resizable処理にもgame除外、大画面判定、利用者の比率設定とrestricted-resizability propertyを参照する分岐がある。したがって、r4でこれらの例外が全て新規に導入されたとはしない。
- 比較先・旧target（35）の期待挙動: Android16／targetSdkVersion 35は357141415が既定無効。別の製品設定によるoverrideはあり得るが、確認した処理ではgame等の条件を別に判定しており、SDK値だけで全画面へ制約無視を強制しない。
- 比較先・新target（36）の期待挙動: Android16／targetSdkVersion 36でもgame、利用者が従来の比率を選ぶ設定、sw600dp未満は標準的な大画面制約無視の例外となる。propertyの一時opt-outと製品設定の追加条件も区別する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- ゲームの例外はカテゴリ設定、ユーザーの例外はアスペクト比設定の条件に依存する。OEM・DeviceConfigによる小画面への上書きは、標準の大画面向け適用条件と区別する。
- 宣言値/getter値の保持と実効window policyは別。画面崩れ・状態喪失はアプリ依存であり実機未実施。target37のopt-out廃止は17側の別証拠として扱う。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Exceptions](https://developer.android.com/about/versions/16/behavior-changes-16#exceptions)
- 検証対象の説明: game、利用者のaspect ratio設定による既定動作選択、sw600dp未満は大画面制約無視の例外。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/android/content/pm/ActivityInfo.java` — `UNIVERSAL_RESIZABLE_BY_DEFAULT|@EnabledAfter\(targetSdkVersion = Build.VERSION_CODES.VANILLA_ICE_CREAM`。357141415はtarget35より後=36以上で既定有効。
- `platform/frameworks/base` / `services/core/java/com/android/server/wm/ActivityRecord.java` — `boolean isUniversalResizeable|boolean canBeUniversalResizeable|CATEGORY_GAME|compatEnabled|configEnabled|isRestrictedFixedOrientation`。game/large-screen/config/property/user設定を含む実効policy。
- `platform/frameworks/base` / `services/core/java/com/android/server/wm/DisplayContent.java` — `boolean isLargeScreen|boolean getIgnoreOrientationRequest|LARGE_SCREEN_SMALLEST_SCREEN_WIDTH_DP`。sw600dp閾値とdisplay orientation無視条件。
- `platform/frameworks/base` / `services/core/java/com/android/server/wm/AppCompatResizeOverrides.java` — `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY|allowRestrictedResizability\(`。application/activity propertyで一時opt-out。
- `platform/frameworks/base` / `services/core/java/com/android/server/wm/AppCompatAspectRatioPolicy.java` — `isUniversalResizeable\(`。実効min/max aspect ratioを0にする経路。宣言値gettersの値自体を書換える意味ではない。

### 差分解釈

条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。

比較元で確認した挙動: Android15 r36のuniversal-resizable処理にもgame除外、大画面判定、利用者の比率設定とrestricted-resizability propertyを参照する分岐がある。したがって、r4でこれらの例外が全て新規に導入されたとはしない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。」であり、分類 `TARGET_SDK_36_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

ゲームの例外はカテゴリ設定、ユーザーの例外はアスペクト比設定の条件に依存する。OEM・DeviceConfigによる小画面への上書きは、標準の大画面向け適用条件と区別する。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

game、利用者のaspect ratio設定による既定動作選択、sw600dp未満は大画面制約無視の例外。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [Exceptions 調査レポートの要約](../../../summaries/target/device-form-factors/exceptions-adaptive-layouts-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/frameworks/base`

- 公式リモートURL: https://android.googlesource.com/platform/frameworks/base
- チェックアウト先: `frameworks-base`
- 比較元タグ・解決済みコミット: `android-15.0.0_r36` → `396d32905ded85c082232bc510b525c9e372e585`
- 比較先タグ・解決済みコミット: `android-16.0.0_r4` → `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/java/android/content/pm/ActivityInfo.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- services/core/java/com/android/server/wm/ActivityRecord.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- services/core/java/com/android/server/wm/DisplayContent.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- services/core/java/com/android/server/wm/AppCompatResizeOverrides.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- services/core/java/com/android/server/wm/AppCompatAspectRatioPolicy.java
```

## 所有者の判断

最終優先度:
- 未判断

最終 severity（Final Severity）:
- 未判断

リリース可否:
- 未判断

顧客説明の優先度:
- 未判断

所有者のメモ:
- 最終優先度、severity、release readiness、顧客 communication priority は repository owner が判断する。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_36_CONDITIONAL` → `TARGET_SDK_36_CONDITIONAL`。信頼度: High → High。
- 今回の差分解釈: 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

Companion guide: [Adaptive layouts Manifest / API 挙動ガイド](../../case-guides/adaptive-layouts-manifest-api-behavior-guide.md)

### 結論と対応

Android 16 の `Exceptions` 節は、Adaptive layouts の base behavior、つまり large screen で orientation / resizability / aspect ratio restrictions を無視する挙動が適用されない条件を列挙している。

公式文書で確認できる例外は、game、userがdeviceのaspect ratio settingsでapp default behaviorを明示選択する場合、`sw600dp`未満のscreenの3つである。AOSP evidenceでも、gameは`ApplicationInfo.CATEGORY_GAME`、small screenは`DisplayContent#isLargeScreen()`、user settingは`AppCompatAspectRatioOverrides`を通じて、あらゆるウィンドウサイズへ変更可能とする判定に接続される。

OEM / device configuration override は再確認時点の公式 `#exceptions` section には掲載されていなかったが、AOSP には `WindowManagerConstants` の DeviceConfig key と package opt-out list が存在する。そのため顧客向け説明では、公式の 3 例外と、端末実装・DeviceConfig による追加的な分岐を混ぜずに説明する。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

#### 最初に確認する対応候補

- `targetSdkVersion 36`化前に、large screen / foldable / tablet / desktop windowingで固定方向 / 固定aspect ratio / サイズ変更不可を前提とするUIを洗い出す。

- game は `android:appCategory="game"` または `ApplicationInfo.category` が期待通り game になっているか確認する。

- user aspect ratio settings を変えたときの display mode、pillarboxing、bounds、activity recreation を確認する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- ゲームの例外はカテゴリ設定、ユーザーの例外はアスペクト比設定の条件に依存する。OEM・DeviceConfigによる小画面への上書きは、標準の大画面向け適用条件と区別する。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `TARGET_SDK_36_CONDITIONAL`

補足:
- この項目は base behavior そのものではなく、Android 16 adaptive layouts の base behavior が適用されない例外条件を扱う。
- 依頼時の初期仮説は `TARGET_SDK_36_CONDITIONAL_WITH_EXCEPTIONS` だが、`android16/behavior-changes/APPLICABILITY_CLASSIFICATION.md` の既定 label としては `TARGET_SDK_36_CONDITIONAL` を使い、例外条件を本文で明示する。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下の全アプリに適用されるか | No | `UNIVERSAL_RESIZABLE_BY_DEFAULT` は Android 16 / API 36 以上 target で default enabled |
| targetSdkVersion 36 以上が必要か | Yes | AOSP `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 は `@EnabledAfter(VANILLA_ICE_CREAM)` |
| `sw < 600dp` は例外か | Yes | `DisplayContent#isLargeScreen()` は `smallestScreenWidthDp >= 600` を要求 |
| game は例外か | Yes | `ActivityRecord#canBeUniversalResizeable()` は `ApplicationInfo.CATEGORY_GAME` なら false |
| user aspect ratio setting は例外になり得るか | Yes | `AppCompatAspectRatioOverrides` の user preference 判定が `isUniversalResizeable()` の gate |
| OEM / device config override は存在するか | Yes | `WindowManagerConstants` の DeviceConfig key と package opt-out list |
| 公式 `#exceptions` に OEM override 文言があるか | No | 再確認時点の公式 section は game / user aspect ratio setting / `sw600dp` 未満の 3 例外を列挙 |
| Temporary opt-out は別条件として存在するか | Yes | `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` を application / activity property として読む |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [ ] OS update / all apps on Android 16 regardless of targetSdkVersion
- [ ] targetSdkVersion >= 36 on Android 16+
- [x] targetSdkVersion >= 36, with additional runtime conditions
- [ ] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] Unknown / needs more evidence

Base behavior が適用される条件（Base behavior applies when）:
- Androidバージョン: Android 16 以上。
- targetSdkVersion: 36 以上。
- 端末・形態: display `smallestScreenWidthDp >= 600`。
- App category: `ApplicationInfo.CATEGORY_GAME` ではない。
- ユーザー設定: user aspect ratio settings で app default behavior を明示選択していない。
- Opt-out: `android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` が application / activity に指定されていない。
- OEM / device config: device 側の package opt-out / config override により base behavior から外されていない。

例外条件（Exceptions）:
- ゲーム: `android:appCategory` 由来の `ApplicationInfo.CATEGORY_GAME`。
- User aspect ratio setting: device の aspect ratio settings で user が app default behavior を明示選択する場合。
- Small screens: `sw < 600dp`。
- OEM / device config: `WindowManagerConstants` / DeviceConfigの画面の向きの要求を無視する設定やpackage opt-out list。
- 一時回避設定: `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true`。公式文書では `Exceptions` ではなく隣接する `Opt out temporarily` 節で説明される。

Compat framework:
- Change ID: 357141415
- 変更名: `UNIVERSAL_RESIZABLE_BY_DEFAULT`
- 既定状態: 公式 compat page では Android 16 / API level 36 以上を target するアプリで enabled。
- AOSP annotation: `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.VANILLA_ICE_CREAM)`。
- Force-enable / force-disable: `@Overridable`。公式文書は app compatibility framework で `UNIVERSAL_RESIZABLE_BY_DEFAULT` を enabled にしてテスト可能と説明している。

<a id="変更内容what-changed"></a>

#### 変更内容

- Android 16 tagでは、`DisplayContent#getIgnoreOrientationRequest()`にlarge screen（`sw >= 600dp`）で画面の向きの要求を既定で無視する分岐が追加されている。
- `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 は `@EnabledAfter(VANILLA_ICE_CREAM)` の compat change として定義され、Android 16 / targetSdkVersion 36 以上で default enabled になる。
- `ActivityRecord#canBeUniversalResizeable()` は、game、large screen、compat change、DeviceConfig、package opt-out、temporary opt-out を評価する。
- `ActivityRecord#isUniversalResizeable()` は、activity-level opt-out と user aspect ratio preference も評価する。
- 例外に該当する場合、固定方向・アスペクト比・サイズ変更可否の制約を無視して、あらゆるウィンドウサイズへ変更可能とする処理経路に入らない。その結果、従来の画面の向きの要求、サイズ変更可否、アスペクト比、pillarboxing / compatibility modeの扱いが残る、またはdevice / user policyに従う。

<a id="適用条件applicability"></a>

#### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

##### OS アップデート時の挙動

- Android 16 に OS アップデートしただけで targetSdkVersion 35 以下の全アプリに適用されるか: No。
- Android 16 / targetSdkVersion 35: `UNIVERSAL_RESIZABLE_BY_DEFAULT` は default enabled ではないため、targetSdkVersion 36 起因の base behavior は既定適用されない。
- ただしOEM / DeviceConfigによる画面の向きの要求の無視、既存のuser aspect ratio settings、端末固有のapp compat policyは別経路で存在する。これはtargetSdkVersion 36のBehavior Changeと分けて検証する必要がある。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

##### targetSdkVersion 36 以上での挙動

- Android 16 / targetSdkVersion 36 / `sw >= 600dp` / non-game / user exception なし / opt-out なし / OEM package opt-out なしでは、base behavior が適用される。
- Android 16 / targetSdkVersion 36 でも、game、`sw < 600dp`、user aspect ratio setting exception、temporary opt-out、OEM / device config override に該当する場合は、base behavior が抑止される。
- base behavior が抑止される場合、`screenOrientation` / `setRequestedOrientation()`、`resizeableActivity=false`、`minAspectRatio` / `maxAspectRatio` は従来の policy に近い扱いに戻る可能性がある。ただし user setting や OEM config は端末固有のため、単純に全端末で同じ compatibility mode に戻るとは説明しない。

##### Android 15 / targetSdkVersion 36

- `android-15.0.0_r36` にも `UNIVERSAL_RESIZABLE_BY_DEFAULT`、opt-out property、`ActivityRecord#isUniversalResizeable()` の準備コードは存在する。
- ただし`android-16.0.0_r4`では`DisplayContent#getIgnoreOrientationRequest()`に「large screenでは既定で画面の向きの要求を無視する」分岐が追加されている。Android 15 tagには同等のdefault large screen分岐は確認できなかった。
- よって Android 15 / targetSdkVersion 36 は Android 16 の公式 Behavior Change と同一とは結論しない。検証可能な環境があれば Android 16 / targetSdkVersion 36 と比較する。

<a id="temporary-opt-out"></a>

##### 一時回避設定

- property: `android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY`
- 指定場所: application または activity の `<property>`。
- 値: `true` で restricted resizability を許可し、従来の compatibility mode 側へ戻す。
- 優先順位: AOSP は application level を先に確認し、true でなければ activity level を確認する。どちらかが true なら opt-out として扱われる。
- 将来 scope: `WindowManager.java` の comment に `TODO(b/357141415): Remove this from sdk 37` がある。Android 16 r4 の実装上は API 37 無効化 gate までは確認していないが、公式文書の将来無効化 statement と AOSP TODO は整合する。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

<a id="os--targetsdkversion-matrix"></a>

##### OS・targetSdkVersionによる比較

| シナリオ | 期待挙動 | 根拠 / 注意 |
| --- | --- | --- |
| Android 16 / targetSdkVersion 35 | targetSdkVersion 36 起因の base behavior は既定適用対象外 | compat change default は API 36 target 以上 |
| Android 16 / targetSdkVersion 36 | 条件が揃えば base behavior 適用。例外条件では抑止 | `UNIVERSAL_RESIZABLE_BY_DEFAULT` + runtime gates |
| Android 15 / targetSdkVersion 36 | Android 16 の large screen default ignore と同一とは結論しない | Android 16 tag で `DisplayContent#getIgnoreOrientationRequest()` に差分 |

<a id="exception-matrix"></a>

##### 例外条件の比較

| シナリオ | Base behavior | 期待挙動 / 確認点 |
| --- | --- | --- |
| Android 16 / targetSdkVersion 36 / `sw >= 600dp` / non-game / no user exception / no opt-out | 適用 | orientation / resizability / aspect ratio restrictions は無視 |
| Android 16 / targetSdkVersion 36 / `sw < 600dp` | 非適用 | large screen gate を満たさない |
| Android 16 / targetSdkVersion 36 / game app | 非適用 | `ApplicationInfo.CATEGORY_GAME` で `canBeUniversalResizeable()` が false |
| Android 16 / targetSdkVersion 36 / user aspect ratio setting exception | 非適用になり得る | user が app default behavior を明示選択した状態を確認 |
| Android 16 / targetSdkVersion 36 / OEM override enabled | 端末config次第 | DeviceConfigがcompat changeとは別に画面の向きの要求を無視する設定を有効化可能 |
| Android 16 / targetSdkVersion 36 / OEM override disabled / package opt-out | 非適用または抑止 | package opt-out list に入る場合は config path から外れる |
| Android 16 / targetSdkVersion 36 / Activity-level temporary opt-out | 非適用 | 該当 activity は restricted resizability を許可 |
| Android 16 / targetSdkVersion 36 / Application-level temporary opt-out | 非適用 | package 全体で restricted resizability を許可 |
| Android 16 / targetSdkVersion 36 / full-screen | 条件次第 | large screen + no exception なら base behavior |
| Android 16 / targetSdkVersion 36 / multi-window | 条件次第 | large screen + no exception なら base behavior |

<a id="影響対象affected-app-categories"></a>

#### 影響対象

##### games / `android:appCategory="game"` を指定しているアプリ

- `ApplicationInfo.CATEGORY_GAME`なら、あらゆるウィンドウサイズへ変更可能とする処理経路から外れる。
- Android 16 / targetSdkVersion 36 でも、Adaptive layouts の base behavior は標準では適用されない想定。
- ただし game UI の large screen 対応が不要という意味ではない。端末固有の windowing mode や user settings は別途検証する。

##### game だが `appCategory` を指定していないアプリ

- AOSP gate は `ApplicationInfo.category == CATEGORY_GAME` を見ている。
- manifest や installer category hint により category が game になっていない場合、game exception に入らない可能性がある。
- 実機では `ApplicationInfo.category` または package manager 表示を確認する。

##### user aspect ratio settings に依存するアプリ

- user が device の aspect ratio settings で app default behavior を選ぶと、base behavior から外れる可能性がある。
- 顧客サポートでは user setting による表示差を再現条件として明示する必要がある。

##### OEM device configuration の影響を受ける可能性があるアプリ

- `ignore_activity_orientation_request_screens` や package opt-out list により、端末ごとに挙動が変わり得る。
- Pixel / OEM device / emulator で結果が異なる場合は、DeviceConfig / dumpsys window の確認が必要。

##### `sw < 600dp` の phone / small screen 前提のアプリ

- 公式 Behavior Change の large screen base behavior は適用されない。
- ただし small screen でも fold / external display / desktop mode への遷移で `sw` が変わる可能性がある。

##### temporary opt-out 済みアプリ

- Android 16 target では一時的に base behavior を避けられる。
- API 37 以降は使えなくなる予定のため、adaptive layout 対応を並行して進める必要がある。

##### 固定方向 / aspect ratio / compatibility modeに依存するアプリ

- 例外条件に入らない場合は base behavior により制約が無視される。
- 例外条件に入る場合も、端末設定や user setting の変更で base behavior に戻る可能性があるため、固定前提の UI は長期的にリスクが残る。

##### Compose UI アプリと View UI アプリ

- Platform windowing policy の変更であり、Compose / View のどちらにも影響し得る。
- Compose のみでも、実際の window metrics / configuration / size class に基づく layout が必要。

### 対応と検証

<a id="テスト観点test-considerations"></a>

#### 検証観点

必須比較:
- Android 15 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 36。
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較。

例外条件:
- `sw >= 600dp` と `sw < 600dp`。
- game app category あり / なし。
- `android:appCategory="game"` 指定あり / なし。
- user aspect ratio settings の app default / fullscreen / custom aspect ratio 選択。
- OEM / device config override enabled / disabled。
- Activity-level opt-out と Application-level opt-out。

制約別:
- `screenOrientation` / `setRequestedOrientation()` / `getRequestedOrientation()` の exception 有無による差。
- `resizeableActivity=false` 指定あり / なし。
- `minAspectRatio` / `maxAspectRatio` 指定あり / なし。
- full-screen と multi-window。
- pillarboxing / compatibility mode の有無。
- visual regression / screenshot testing。

確認方法の候補:
- `adb shell am compat enable UNIVERSAL_RESIZABLE_BY_DEFAULT <package>` / `disable` で compat change を切り替える。
- game app は `android:appCategory="game"` の有無で比較する。
- aspect ratio settings は device UI で app default / fullscreen / custom ratio を切り替える。
- `dumpsys window` / `dumpsys package`でpackage category、要求した画面の向き、bounds、letterbox / compat mode関連stateを確認する。
- emulator / Pixel / OEM large screen device で DeviceConfig 差分を確認する。

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- `targetSdkVersion 36`化前に、large screen / foldable / tablet / desktop windowingで固定方向 / 固定aspect ratio / サイズ変更不可を前提とするUIを洗い出す。
- game は `android:appCategory="game"` または `ApplicationInfo.category` が期待通り game になっているか確認する。
- user aspect ratio settings を変えたときの display mode、pillarboxing、bounds、activity recreation を確認する。
- temporary opt-out は Android 16 向けの移行猶予としてのみ使い、API 37 以降に向けて adaptive layout 対応を進める。
- OEM device では DeviceConfig / package opt-out list / user setting の影響を含めて再現条件を記録する。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

検証対象 statement:

```text
The Android 16 orientation, resizability, and aspect ratio restrictions don't apply in the following situations:
```

```text
Games (based on the android:appCategory flag)
```

```text
Users explicitly opting in to the app's default behavior in aspect ratio settings of the device
```

```text
Screens that are smaller than sw600dp
```

依頼文に含まれる追加 statement:

```text
OEMs can provide overrides to the Android 16 behavior through device configurations.
```

<a id="最新本文との差分documentation-drift"></a>

##### 最新本文との差分

調査開始時に公式 URL の `#exceptions` セクションを再確認した。確認時点の公式本文では、`Exceptions` section は以下の 3 つを列挙していた。

- Games。
- Users explicitly opting in to the app's default behavior in aspect ratio settings。
- Screens that are smaller than `sw600dp`。

依頼文の `OEMs can provide overrides to the Android 16 behavior through device configurations.` は、再確認時点の公式 `#exceptions` section では見つからなかった。AOSP には DeviceConfig override の実装証跡があるため、report では「公式 section の original statement」と「AOSP / device configuration evidence」を分けて記録する。

<a id="解釈interpretation"></a>

##### 解釈

この節はbase behaviorの説明ではなく、base behaviorが適用されない条件を説明する節である。base behaviorが有効な場合、Android 16 / targetSdkVersion 36 / `sw >= 600dp`で`screenOrientation`、`resizeableActivity=false`、`minAspectRatio`、`maxAspectRatio`、`setRequestedOrientation()`などが最終的な制約として採用されない。`Exceptions`は、あらゆるウィンドウサイズへ変更可能とする処理経路から外れる条件として読む。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `core/java/android/content/pm/ActivityInfo.java`
- `core/java/android/content/pm/ApplicationInfo.java`
- `core/java/android/content/pm/PackageParser.java`
- `core/java/android/view/WindowManager.java`
- `services/core/java/com/android/server/wm/DisplayContent.java`
- `services/core/java/com/android/server/wm/ActivityRecord.java`
- `services/core/java/com/android/server/wm/AppCompatAspectRatioOverrides.java`
- `services/core/java/com/android/server/wm/AppCompatResizeOverrides.java`
- `services/core/java/com/android/server/wm/WindowManagerConstants.java`
- `services/core/java/com/android/server/wm/AppCompatAspectRatioPolicy.java`
- `core/api/current.txt`
- `core/api/test-current.txt`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15の基準動作 | Android 16の調査対象動作 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` | Change ID 357141415、`@EnabledAfter(VANILLA_ICE_CREAM)` が存在 | 同じ | targetSdkVersion 36 gate と compat override の根拠 |
| `DisplayContent#getIgnoreOrientationRequest()` | large screen default ignore分岐なし | `isLargeScreen()`なら画面の向きの要求を既定で無視 | base behaviorと`sw < 600dp`例外の根拠 |
| `DisplayContent#isLargeScreen()` / `WindowManager.LARGE_SCREEN_SMALLEST_SCREEN_WIDTH_DP` | threshold は 600 | threshold は 600 | `sw600dp` 判定 |
| `ApplicationInfo.category` / `CATEGORY_GAME` | `android:appCategory` 由来の category 定義あり | 同じ | game exception の入力値 |
| `PackageParser` / `AndroidManifestApplication_appCategory` | manifest の `appCategory` を `ApplicationInfo.category` に設定 | 同じ | `android:appCategory` から game exception へ接続する根拠 |
| `ActivityRecord#canBeUniversalResizeable()` | game、compat、DeviceConfig、package opt-outを評価 | 同じ | あらゆるウィンドウサイズへ変更可能とする処理経路から外れる条件 |
| `ActivityRecord#isUniversalResizeable()` | activity opt-out、user preference を評価 | 同じ | temporary opt-out と user setting exception |
| `AppCompatAspectRatioOverrides#userPreferenceCompatibleWithNonResizability()` | user aspect ratio setting を評価 | 同じ | user が app default behavior を選んだ場合の例外解釈 |
| `WindowManagerConstants` | DeviceConfig key と package opt-out list が存在 | 同じ | OEM / device configuration override evidence |
| `AppCompatResizeOverrides#allowRestrictedResizability()` | application / activity property を読む | 同じ | temporary opt-out evidence |
| `AppCompatAspectRatioPolicy#getMinAspectRatio()` / `getMaxAspectRatio()` | あらゆるウィンドウサイズへ変更可能と判定された場合は0 | 同じ | base behavior時にmin/max aspect ratioが無視される根拠 |
| `ActivityRecord#getOverrideOrientation()` / `isResizeable()` | あらゆるウィンドウサイズへ変更可能とする処理経路に接続 | 同じ | exception時にこの処理経路から外れることの意味 |
| `core/api/current.txt` / `test-current.txt` | `UNIVERSAL_RESIZABLE_BY_DEFAULT` は public current ではなく test-current | 同じ | public API surface 上の新規一般 API ではなく compat/test API |

必須記入項目（Required context）:
- 入口 / 呼出元: manifest parsing -> `PackageParser` -> `ApplicationInfo.category` / `ActivityInfo`、display policy -> `DisplayContent#getIgnoreOrientationRequest()`、resize policy -> `ActivityRecord#isUniversalResizeable()` / `canBeUniversalResizeable()`。
- 関連クラス・サービスの責務: WindowManager / ActivityTaskManager は activity の orientation、window bounds、resizeability、size compat、aspect ratio policy、letterbox / compatibility mode を解決する。
- Baseline Android behavior: Android 15 tagではAndroid 16のlarge screen default ignore分岐は確認できない。固定方向・サイズ変更不可・アスペクト比の制約は従来のpolicyに従う。
- Target Android behavior: Android 16 tagではtargetSdkVersion 36 compat changeとlarge screen gateにより、あらゆるウィンドウサイズへ変更可能とする処理経路が既定有効になる。ただし本reportの例外条件ではその処理経路から外れる。
- Diff kind: changed condition / changed default。Android 16 tag の `DisplayContent#getIgnoreOrientationRequest()` が large screen default true を返す条件を追加している。
- Classification support: targetSdkVersion 36 gate と runtime condition / exception があるため `TARGET_SDK_36_CONDITIONAL`。
- Unrelated or excluded paths: UI state loss、stretched layout、off-screen animation は `Common breaking changes` の影響説明であり、本 report では例外 gate の証跡としては扱わない。

<a id="base-behavior-の実装根拠"></a>

##### 基本となる挙動の実装根拠

`ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT`:

```text
@ChangeId
@Overridable
@TestApi
@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.VANILLA_ICE_CREAM)
public static final long UNIVERSAL_RESIZABLE_BY_DEFAULT = 357141415L;
```

このchange idは固定方向、アスペクト比、サイズ変更可否の制限を無視し、appがavailable areaを満たすようにするものとして定義されている。

Android 16 の `DisplayContent#getIgnoreOrientationRequest()`:

```text
boolean isLargeScreen() {
    return getConfiguration().smallestScreenWidthDp
            >= WindowManager.LARGE_SCREEN_SMALLEST_SCREEN_WIDTH_DP;
}

boolean getIgnoreOrientationRequest() {
    if (mHasSetIgnoreOrientationRequest
            || !Flags.universalResizableByDefault()) {
        return super.getIgnoreOrientationRequest();
    }
    return isLargeScreen() && !mWmService.isIgnoreOrientationRequestDisabled();
}
```

`WindowManager.LARGE_SCREEN_SMALLEST_SCREEN_WIDTH_DP` は 600。したがって `sw < 600dp` は base behavior の large screen gate を満たさない。

<a id="game-exception"></a>

##### ゲームの例外

`ApplicationInfo.category` は `android:appCategory` から設定される。`ApplicationInfo.CATEGORY_GAME` は game app を表す。

```text
Set from the android.R.attr#appCategory attribute in the manifest.
public @Category int category = CATEGORY_UNDEFINED;
public static final int CATEGORY_GAME = 0;
```

`PackageParser` は `AndroidManifestApplication_appCategory` を読み、`ApplicationInfo.category` に設定する。

```text
ai.category = sa.getInt(
        R.styleable.AndroidManifestApplication_appCategory,
        ApplicationInfo.CATEGORY_UNDEFINED);
```

`ActivityRecord#canBeUniversalResizeable()` は game なら即 false を返す。

```text
if (appInfo.category == ApplicationInfo.CATEGORY_GAME) {
    return false;
}
```

解釈:
- `android:appCategory="game"`が`ApplicationInfo.CATEGORY_GAME`になるappは、あらゆるウィンドウサイズへ変更可能とする処理経路に入らない。
- game だが `android:appCategory` を指定していない app は、この AOSP gate だけでは game exception として扱われない可能性がある。installer category hint など別入力もあり得るため、実機では `ApplicationInfo.category` を確認する。

<a id="user-aspect-ratio-setting-exception"></a>

##### ユーザーのアスペクト比設定による例外

`ActivityRecord#isUniversalResizeable()` は、base gate と opt-out を通ったあと、user preference を評価する。

```text
return mAppCompatController.getAspectRatioOverrides()
        .userPreferenceCompatibleWithNonResizability();
```

`AppCompatAspectRatioOverrides` では user aspect ratio code を参照する。

```text
boolean userPreferenceCompatibleWithNonResizability() {
    final int aspectRatio = getUserMinAspectRatioOverrideCode();
    return aspectRatio == USER_MIN_ASPECT_RATIO_UNSET
            || aspectRatio == USER_MIN_ASPECT_RATIO_FULLSCREEN;
}
```

また、user min aspect ratio overrideは`USER_MIN_ASPECT_RATIO_APP_DEFAULT`やcustom ratioと区別される。公式文書の「Users explicitly opting in to the app's default behavior」は、userがapp default側を選んだ場合に、あらゆるウィンドウサイズへ変更可能とする処理経路から外れる例外として解釈できる。

解釈:
- user settingが未設定またはfullscreenの場合は、AOSPの`userPreferenceCompatibleWithNonResizability()`はtrueを返し、あらゆるウィンドウサイズへ変更可能とする処理経路を許容する。
- user が app default behavior を明示選択した場合は、この path から外れる可能性がある。実機テストでは device の aspect ratio settings の選択肢と `dumpsys` / windowing behavior を併せて確認する。

<a id="small-screen-exception"></a>

##### 小画面の例外

`DisplayContent#isLargeScreen()` は `smallestScreenWidthDp >= 600` を large screen とする。Android 16 の default ignore は `isLargeScreen()` が true の場合だけ有効になる。

解釈:
- `sw < 600dp` の phone / small screen では base behavior の large screen gate を満たさない。
- `screenOrientation`、`resizeableActivity=false`、`minAspectRatio` / `maxAspectRatio` の扱いは従来 policy に近い。
- ただし DeviceConfig が `all` を指定する場合など、OEM / device policy が別途影響する可能性はあるため、公式 Behavior Change の targetSdkVersion 36 gate と端末固有 policy を分離して確認する。

<a id="oem--device-configuration-override"></a>

##### OEM・端末設定による上書き

再確認時点の公式 `#exceptions` section に OEM override 文言はなかったが、AOSP には DeviceConfig による override がある。

`WindowManagerConstants`:

```text
KEY_IGNORE_ACTIVITY_ORIENTATION_REQUEST =
        "ignore_activity_orientation_request";
KEY_IGNORE_ACTIVITY_ORIENTATION_REQUEST_SCREENS =
        "ignore_activity_orientation_request_screens";
KEY_OPT_OUT_IGNORE_ACTIVITY_ORIENTATION_REQUEST_LIST =
        "opt_out_ignore_activity_orientation_request_list";
```

```text
allScreens |= ("all".equalsIgnoreCase(whichScreens));
boolean largeScreens = allScreens || ("large".equalsIgnoreCase(whichScreens));
mIgnoreActivityOrientationRequestSmallScreen = allScreens;
mIgnoreActivityOrientationRequestLargeScreen = largeScreens;
```

```text
boolean isPackageOptOutIgnoreActivityOrientationRequest(String packageName) {
    return mOptOutIgnoreActivityOrientationRequestPackages != null
            && mOptOutIgnoreActivityOrientationRequestPackages.contains(packageName);
}
```

`ActivityRecord#canBeUniversalResizeable()` は compat change だけでなく config も評価する。

```text
final boolean configEnabled = (isLargeScreen
        ? wms.mConstants.mIgnoreActivityOrientationRequestLargeScreen
        : wms.mConstants.mIgnoreActivityOrientationRequestSmallScreen)
        && !wms.mConstants.isPackageOptOutIgnoreActivityOrientationRequest(
                appInfo.packageName);
```

解釈:
- OEM / device configuration は base behavior を強制または抑止し得る追加経路である。
- 公式 Behavior Change の「targetSdkVersion 36 で default enabled」とは別に、端末の DeviceConfig / package opt-out list により挙動が変わり得る。
- 顧客向け説明では「Android 16 / targetSdkVersion 36 の標準挙動」と「OEM / device configuration による端末差」を分ける。

<a id="temporary-opt-out-との関係"></a>

##### 一時的な適用除外との関係

`ActivityRecord#isUniversalResizeable()` は `AppCompatResizeOverrides#allowRestrictedResizability()` が true なら false を返す。

```text
if (mAppCompatController.getResizeOverrides().allowRestrictedResizability()) {
    return false;
}
```

`AppCompatResizeOverrides` は application level property を先に確認し、true でなければ activity level property を確認する。

解釈:
- temporary opt-out は公式 `Exceptions` 節ではなく `Opt out temporarily` 節の条件である。
- ただし実装上は、あらゆるウィンドウサイズへ変更可能とする処理経路を抑止するため、例外条件と同じくbase behaviorを避ける効果を持つ。
- API 37 以降は公式文書上この opt-out は使えなくなる予定であり、恒久対策ではない。

<a id="base-behavior-で無視される制約と例外時の扱い"></a>

##### 基本となる挙動で無視される制約と、例外時の扱い

| 制約 / API | Base behavior 適用時 | 例外時の扱い |
| --- | --- | --- |
| `android:screenOrientation` | 固定方向の制約として採用されない | 従来policy / device policyに従う |
| `Activity#setRequestedOrientation()` | 要求した画面の向きが最終的な制約として採用されない | 従来policy / device policyに従う |
| `Activity#getRequestedOrientation()` | 要求値と、システムが実際に採用した画面の向き・アプリに割り当てられたウィンドウ領域が乖離し得る | 従来policyでは要求値と最終的な制約が近くなる可能性 |
| `android:resizeableActivity="false"` | `isUniversalResizeable()` により non-resizable 前提が崩れる | non-resizable / compatibility mode が残る可能性 |
| `android:minAspectRatio` / `android:maxAspectRatio` | aspect ratio policy が 0 扱いになり制限として効かない | manifest / user / device policy により制限される可能性 |
| Pillarboxing / compatibility mode | 公式文書上 pillarboxing は使われず full display window を満たす | compatibility mode / pillarboxing が戻る可能性 |

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式 `#exceptions` section は game、user aspect ratio setting、`sw600dp` 未満を例外として列挙している。
- 公式 page は apps targeting Android 16 or higher 向け Behavior Changes であり、Android 16 / API 36 以上 target が前提である。
- `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 は `@EnabledAfter(VANILLA_ICE_CREAM)` の compat change である。
- `DisplayContent#isLargeScreen()` は `smallestScreenWidthDp >= 600` を large screen とする。
- `ActivityRecord#canBeUniversalResizeable()` は `ApplicationInfo.CATEGORY_GAME` なら false を返す。
- `WindowManagerConstants` には DeviceConfig key と package opt-out list がある。
- `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` は temporary opt-out として application / activity property から読まれる。

<a id="observations"></a>

##### 観察

- 公式 `#exceptions` section の OEM override statement は再確認時点では見つからなかった。
- OEM / DeviceConfig override の AOSP evidence は存在するため、端末差の説明としては重要である。
- user aspect ratio settingの実装は`AppCompatAspectRatioOverrides`にあり、user preferenceが、あらゆるウィンドウサイズへ変更可能とする判定の一部になる。
- Android 15 tag にも準備コードはあるが、Android 16 tag の `DisplayContent#getIgnoreOrientationRequest()` が large screen default behavior の重要な差分である。

<a id="hypotheses"></a>

##### 仮説

- userがaspect ratio settingsでapp default behaviorを選ぶと、`USER_MIN_ASPECT_RATIO_APP_DEFAULT`系のuser preferenceにより、あらゆるウィンドウサイズへ変更可能とする処理経路から外れ、従来のcompatibility mode / aspect ratio policyに近い表示になる。
- OEM / DeviceConfig の `ignore_activity_orientation_request_screens=all` は small screen にも影響し得るが、これは公式 targetSdkVersion 36 の標準 base behavior とは別の端末 policy として扱うべきである。
- game だが category が未設定の app は、公式が意図する game exception に入らない可能性がある。

<a id="conclusions"></a>

##### 調査上の結論

- 本項目の主分類は `TARGET_SDK_36_CONDITIONAL`。ただし適用には Android 16 以上、`sw >= 600dp`、non-game、user exception なし、temporary opt-out なし、OEM / device config による抑止なしという条件がある。
- 公式 `Exceptions` の 3 例外は AOSP evidence と整合する。
- OEM override は公式 `#exceptions` section の current text にはないが、AOSP DeviceConfig evidence として確認できる。report では公式文書差分として記録し、顧客説明では端末差の可能性として扱う。
- 顧客向けには「Android 16 へ OS アップデートしただけの影響」と「targetSdkVersion 36 化した時の影響」と「例外条件 / 端末固有設定」を混ぜない。

### 調査情報と参照

<a id="基本情報metadata"></a>

#### 基本情報

<a id="調査対象-android-バージョンandroid-versions"></a>

##### 調査対象 Android バージョン

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

注記:
- `frameworks-base` checkout は clean。指定 tag `android-15.0.0_r36` / `android-16.0.0_r4` はどちらも存在する。
- AOSP evidence は local checkout の作業ツリーではなく、`git show <tag>:<path>` と `git diff android-15.0.0_r36 android-16.0.0_r4 -- <path>` で明示 tag を参照した。

<a id="behavior-change-文書behavior-change-source"></a>

##### Behavior Change 文書

文書:
- https://developer.android.com/about/versions/16/behavior-changes-16#exceptions

セクション:
- Exceptions

Parent section:
- Adaptive layouts

カテゴリ:
- Device form factors

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-03

<a id="信頼度confidence"></a>

##### 信頼度

- High

理由:
- 公式文書、公式 compat framework changes、AOSP ChangeId、targetSdkVersion gate、large screen gate、game exception、user aspect ratio setting gate、DeviceConfig override、temporary opt-out property が一致している。
- OEM override については AOSP evidence は確認できるが、再確認時点の公式 `#exceptions` section には依頼文の OEM statement が掲載されていなかったため、公式文書 statement と AOSP/device configuration evidence を分けて扱う。

### 所有者の判断

<a id="human-decision"></a>


最終優先度:
- 未判断

最終 severity（Final Severity）:
- 未判断

リリース可否:
- 未判断

顧客説明の優先度:
- 未判断

所有者のメモ:
- 最終優先度、severity、release readiness、顧客 communication priority は repository owner が判断する。

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date-1"></a>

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

<a id="human-decision-1"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/target/device-form-factors/exceptions-adaptive-layouts-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

注記:

<a id="公式文書との差分documentation-drift"></a>

#### 公式文書との差分

確認時点の公式 `#exceptions` section は、例外として game、user aspect ratio setting、`sw600dp` 未満の 3 つを列挙していた。

依頼文に含まれる `OEMs can provide overrides to the Android 16 behavior through device configurations.` は、現在の公式 `#exceptions` section では見つからなかった。AOSP には DeviceConfig override の証跡があるため、summary では公式 section の statement と端末実装差の evidence を分けて扱う。

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 35 | targetSdkVersion 36 起因の base behavior は既定適用対象外 |
| Android 16 / targetSdkVersion 36 / `sw >= 600dp` / non-game / no user exception / no opt-out | orientation / resizability / aspect ratio restrictions は無視 |
| Android 16 / targetSdkVersion 36 / `sw < 600dp` | large screen gate を満たさないため例外 |
| Android 16 / targetSdkVersion 36 / game app | `ApplicationInfo.CATEGORY_GAME` により例外 |
| Android 16 / targetSdkVersion 36 / user aspect ratio setting exception | user が app default behavior を選ぶと例外になり得る |
| Android 16 / targetSdkVersion 36 / OEM override enabled | DeviceConfig により端末ごとの差があり得る |
| Android 16 / targetSdkVersion 36 / OEM package opt-out | config path から外れる |
| Android 16 / targetSdkVersion 36 / Activity opt-out | 該当 activity は一時的に従来挙動 |
| Android 16 / targetSdkVersion 36 / Application opt-out | package 全体で一時的に従来挙動 |
| Android 15 / targetSdkVersion 36 | Android 16 の large screen default ignore 差分はないため、同一挙動とは結論しない |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 条件 | 期待挙動 / 確認点 |
| --- | --- | --- | --- |
| Android 15 | 35 | baseline | 従来挙動 |
| Android 16 | 35 | OS update only | targetSdkVersion 36 起因の base behavior は既定適用対象外 |
| Android 16 | 36 | `sw >= 600dp` / non-game / no exception | restrictions は無視 |
| Android 16 | 36 | `sw < 600dp` | large screen gate を満たさない |
| Android 16 | 36 | `android:appCategory="game"` | game exception |
| Android 16 | 36 | user aspect ratio app default | user setting exception を確認 |
| Android 16 | 36 | OEM override enabled / disabled | DeviceConfig / package opt-out の差を確認 |
| Android 16 | 36 | Activity opt-out | 該当 activity は一時的に従来挙動 |
| Android 16 | 36 | Application opt-out | package 全体で一時的に従来挙動 |

追加テスト:
- Android 15 / targetSdkVersion 36 が検証可能な場合の比較。
- game app category あり / なし。
- `screenOrientation` / `setRequestedOrientation()` / `getRequestedOrientation()` の exception 有無による差。
- `resizeableActivity=false`、`minAspectRatio`、`maxAspectRatio` 指定あり / なし。
- full-screen と multi-window。
- pillarboxing / compatibility mode の有無。
- visual regression / screenshot testing。

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

Android 16 へ OS アップデートしただけで、targetSdkVersion 35 以下のアプリにこの変更が既定適用されるとは説明しません。
targetSdkVersion 36 以上に上げると、Android 16 端末の large screen では orientation / resizability / aspect ratio restrictions が無視されますが、game、user aspect ratio setting、`sw600dp` 未満、temporary opt-out、端末固有 DeviceConfig では挙動が変わります。
公式の例外条件と OEM / device configuration による端末差は分けて説明してください。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-16#exceptions
- Compat framework: `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415、Android 16 / API 36 以上 target で enabled。
- AOSP files: `ActivityInfo.java`、`ApplicationInfo.java`、`PackageParser.java`、`WindowManager.java`、`DisplayContent.java`、`ActivityRecord.java`、`AppCompatAspectRatioOverrides.java`、`AppCompatResizeOverrides.java`、`WindowManagerConstants.java`。
- AOSP source context: manifest category / display size / user setting / DeviceConfig / opt-out property -> `ActivityRecord#isUniversalResizeable()`。
- 差分解釈: Android 16 tagでlarge screen default ignore経路が追加。例外条件では、あらゆるウィンドウサイズへ変更可能とする処理経路から外れる。
- Gate conclusion: Android 16 以上 + targetSdkVersion 36 以上 + `sw >= 600dp` + non-game + user exception なし + opt-out なし + OEM package opt-out なし。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](exceptions-adaptive-layouts.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
