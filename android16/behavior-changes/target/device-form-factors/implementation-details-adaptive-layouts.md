

# Implementation details 調査レポート

## 結論と対応

大画面でmanifest/runtimeの向き、resize、aspect ratio制約が無視される対象属性/APIを列挙する。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- `screenOrientation` / `setRequestedOrientation()` による UI 制御を前提にせず、window bounds と size class に応じて layout を切り替える。
- `resizeableActivity=false` と aspect ratio manifest 指定に依存した互換表示をやめ、multi-window / split screen / desktop windowing を通常の表示状態として扱う。
- `getRequestedOrientation()`の戻り値から、システムが採用した画面の向きやアプリに割り当てられたウィンドウ領域を推定しない。実際のConfiguration / WindowMetricsを確認する。

### 主な未確認・制約

- getRequestedOrientation()が「無視される」とする説明を、戻り値が常に書き換えられる意味へ読み替えない。原調査では戻り値・実際の向き・ウィンドウ領域を分け、端末とアプリの構成による差を確認する必要があるとしている。
- 宣言値/getter値の保持と実効window policyは別。画面崩れ・状態喪失はアプリ依存であり実機未実施。target37のopt-out廃止は17側の別証拠として扱う。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16/target36以上/sw600dp以上、関連policyと例外条件。 357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

### OS更新・targetSdkVersion・Compat条件

357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- `screenOrientation` / `setRequestedOrientation()` による UI 制御を前提にせず、window bounds と size class に応じて layout を切り替える。
- `resizeableActivity=false` と aspect ratio manifest 指定に依存した互換表示をやめ、multi-window / split screen / desktop windowing を通常の表示状態として扱う。
- `getRequestedOrientation()`の戻り値から、システムが採用した画面の向きやアプリに割り当てられたウィンドウ領域を推定しない。実際のConfiguration / WindowMetricsを確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36にもisUniversalResizeable()、実効比率の解除、固定方向要求のpolicy判定がある。宣言値やAPIで指定した値の保持と、画面へ適用する実効policyは別に扱われる。target35の標準条件では357141415は既定無効。
- 比較先・旧target（35）の期待挙動: Android16／targetSdkVersion 35はtarget36ゲートだけではuniversal-resizableにならない。別overrideがなければ従来の制約指定を使うが、getterの値だけで実表示の有効性を判断しない。
- 比較先・新target（36）の期待挙動: Android16／targetSdkVersion 36で大画面の適用条件を満たすと、isUniversalResizeable()経由で固定方向・実効比率・リサイズ判定が変わる。screenOrientation等の宣言値やgetterが必ず消去・書換えされるという意味ではない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- getRequestedOrientation()が「無視される」とする説明を、戻り値が常に書き換えられる意味へ読み替えない。原調査では戻り値・実際の向き・ウィンドウ領域を分け、端末とアプリの構成による差を確認する必要があるとしている。
- 宣言値/getter値の保持と実効window policyは別。画面崩れ・状態喪失はアプリ依存であり実機未実施。target37のopt-out廃止は17側の別証拠として扱う。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Implementation details](https://developer.android.com/about/versions/16/behavior-changes-16#implementation-details)
- 検証対象の説明: 大画面でmanifest/runtimeの向き、resize、aspect ratio制約が無視される対象属性/APIを列挙する。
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

比較元で確認した挙動: Android15 r36にもisUniversalResizeable()、実効比率の解除、固定方向要求のpolicy判定がある。宣言値やAPIで指定した値の保持と、画面へ適用する実効policyは別に扱われる。target35の標準条件では357141415は既定無効。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。」であり、分類 `TARGET_SDK_36_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

getRequestedOrientation()が「無視される」とする説明を、戻り値が常に書き換えられる意味へ読み替えない。原調査では戻り値・実際の向き・ウィンドウ領域を分け、端末とアプリの構成による差を確認する必要があるとしている。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

大画面でmanifest/runtimeの向き、resize、aspect ratio制約が無視される対象属性/APIを列挙する。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [Implementation details 調査レポートの要約](../../../summaries/target/device-form-factors/implementation-details-adaptive-layouts-summary.md)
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

Android 16の`Implementation details`節は、large screenでadaptive layout behaviorが有効になったときに、どのmanifest attribute / runtime APIが最終的な制約として採用されなくなるかを列挙している。対象は`screenOrientation`、`resizeableActivity`、`minAspectRatio`、`maxAspectRatio`、`setRequestedOrientation()`、`getRequestedOrientation()`である。

AOSP evidenceでは、これらの値はmanifest parsingやruntime API callで`ActivityInfo` / `ActivityRecord`に保持されるが、Android 16 / targetSdkVersion 36 / `sw >= 600dp` / non-game / opt-outなし / user exceptionなしの条件では、WindowManager側の「あらゆるウィンドウサイズへ変更可能とするpolicy」により、画面の向き・サイズ変更可否・アスペクト比の最終的な制約として採用されなくなる。

Android 16 へ OS アップデートしただけの targetSdkVersion 35 以下アプリとは分けて説明する。temporary opt-out は Android 16 では可能だが一時策であり、API 37 以降を見据えた adaptive layout 対応が必要である。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

#### 最初に確認する対応候補

- `screenOrientation` / `setRequestedOrientation()` による UI 制御を前提にせず、window bounds と size class に応じて layout を切り替える。

- `resizeableActivity=false` と aspect ratio manifest 指定に依存した互換表示をやめ、multi-window / split screen / desktop windowing を通常の表示状態として扱う。

- `getRequestedOrientation()`の戻り値から、システムが採用した画面の向きやアプリに割り当てられたウィンドウ領域を推定しない。実際のConfiguration / WindowMetricsを確認する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- getRequestedOrientation()が「無視される」とする説明を、戻り値が常に書き換えられる意味へ読み替えない。原調査では戻り値・実際の向き・ウィンドウ領域を分け、端末とアプリの構成による差を確認する必要があるとしている。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `TARGET_SDK_36_CONDITIONAL`

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下の全アプリに適用されるか | No | `UNIVERSAL_RESIZABLE_BY_DEFAULT` は Android 16 / API 36 以上 target で default enabled |
| targetSdkVersion 36 以上が必要か | Yes | AOSP `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 は `@EnabledAfter(VANILLA_ICE_CREAM)` |
| `screenOrientation` / `setRequestedOrientation()`が効かなくなる根拠 | Yes | `ActivityRecord#getOverrideOrientation()`が制限対象となる固定方向を`SCREEN_ORIENTATION_UNSPECIFIED`に置換 |
| `resizeableActivity=false` が効かなくなる根拠 | Yes | `ActivityRecord#isResizeable()` が `isUniversalResizeable()` を含む |
| `minAspectRatio` / `maxAspectRatio`が効かなくなる根拠 | Yes | `AppCompatAspectRatioPolicy#getMinAspectRatio()` / `getMaxAspectRatio()`が、あらゆるウィンドウサイズへ変更可能と判定された場合に0を返す |
| Temporary opt-out | Yes | `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` を application / activity property として PackageManager 経由で読む |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [ ] OS update / all apps on Android 16 regardless of targetSdkVersion
- [ ] targetSdkVersion >= 36 on Android 16+
- [x] targetSdkVersion >= 36, with additional runtime conditions
- [ ] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] Unknown / needs more evidence

必要な実行時条件:
- Androidバージョン: Android 16 以上。
- targetSdkVersion: 36 以上。
- 端末・形態: display `smallestScreenWidthDp >= 600`。
- Windowing mode: 公式文書上はlarge screenのfull-screen / multi-window両方。AOSPでは、あらゆるウィンドウサイズへ変更可能とする判定がwindow policyとaspect ratio policyに接続される。
- App category: `ApplicationInfo.CATEGORY_GAME` ではない。
- ユーザー設定: user aspect ratio setting が app default / 非 resizable と互換な例外状態ではない。
- Opt-out: `android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` が application / activity に指定されていない。

Compat framework:
- Change ID: 357141415
- 変更名: `UNIVERSAL_RESIZABLE_BY_DEFAULT`
- 既定状態: 公式 compat page では Android 16 / API level 36 以上を target するアプリで enabled。
- AOSP annotation: `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.VANILLA_ICE_CREAM)`。
- Force-enable / force-disable: `@Overridable`。公式文書は app compatibility framework で `UNIVERSAL_RESIZABLE_BY_DEFAULT` を enabled にしてテスト可能と説明している。

<a id="変更内容what-changed"></a>

#### 変更内容

- Android 16 tagでは、`DisplayContent#getIgnoreOrientationRequest()`にlarge screen（`sw >= 600dp`）で画面の向きの要求を既定で無視する分岐が追加された。
- `ActivityRecord#isUniversalResizeable()`はlarge screen、compat change、game exception、temporary opt-out、user aspect ratio settingを評価し、固定方向・アスペクト比・サイズ変更可否の制約をまとめて無視する判定になる。
- `ActivityRecord#getOverrideOrientation()`は制限対象となる固定方向を`SCREEN_ORIENTATION_UNSPECIFIED`に置き換える。
- `ActivityInfo.isFixedOrientationPortrait()` / `isFixedOrientationLandscape()`は公式文書に列挙された`portrait`、`reversePortrait`、`sensorPortrait`、`userPortrait`、`landscape`、`reverseLandscape`、`sensorLandscape`、`userLandscape`を固定方向として判定する。
- `ActivityRecord#setRequestedOrientation()`は要求した画面の向きを受け取るが、解決後の画面の向きが要求と異なり、制限対象となる固定方向の場合、target sdk 36として固定方向の要求を無視するログ経路がある。
- `ActivityRecord#isResizeable()` は `isUniversalResizeable()` を含むため、`resizeableActivity=false` の `RESIZE_MODE_UNRESIZEABLE` 前提が崩れる。
- `AppCompatAspectRatioPolicy#getMinAspectRatio()` / `getMaxAspectRatio()`は、activityがあらゆるウィンドウサイズへ変更可能と判定された場合に、manifest由来のmin/max aspect ratioを0として扱う。

<a id="適用条件applicability"></a>

#### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

##### OS アップデート時の挙動

- Android 16 に OS アップデートしただけで targetSdkVersion 35 以下の全アプリに適用されるか: No。
- Android 16 / targetSdkVersion 35: `UNIVERSAL_RESIZABLE_BY_DEFAULT` は default enabled ではない。従来の orientation、resizability、aspect ratio、compatibility mode / pillarboxing の扱いが残る想定。
- ただし OEM / device config の `ignore_activity_orientation_request` 系設定、ユーザー aspect ratio settings、既存 app compat override は別条件として存在するため、個別端末の挙動は device policy を確認する。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

##### targetSdkVersion 36 以上での挙動

- Android 16 / targetSdkVersion 36 / `sw >= 600dp` / gameではない / opt-outなし / user exceptionなし: 公式文書に列挙されたattributes / APIsは、画面の向き・サイズ変更可否・アスペクト比の最終的な制約として採用されない。
- `screenOrientation`と`setRequestedOrientation()`はvalueが保持されても、large screen policy上は固定方向の指定として採用されない。
- `getRequestedOrientation()`は要求値を返す経路が残るため、戻り値と、システムが実際に採用した画面の向き・アプリに割り当てられたウィンドウ領域を混同しない。
- `resizeableActivity=false`、`minAspectRatio`、`maxAspectRatio`はparsingされても、あらゆるウィンドウサイズへ変更可能とする条件下ではwindow boundsの制限として効かない。

##### Android 15 / targetSdkVersion 36

- `android-15.0.0_r36` にも `UNIVERSAL_RESIZABLE_BY_DEFAULT`、opt-out property、`ActivityRecord#isUniversalResizeable()` の準備コードは存在する。
- ただし、`android-16.0.0_r4`では`DisplayContent#getIgnoreOrientationRequest()`に「large screenでは既定で画面の向きの要求を無視する」分岐が追加されている。Android 15 tagには同等のdefault large screen分岐は確認できなかった。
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

##### OS / targetSdkVersion

| Device OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 16 | 35 | `UNIVERSAL_RESIZABLE_BY_DEFAULT` は default enabled ではない。Android 16 へ OS アップデートしただけでは本 Behavior Change の既定適用対象にしない |
| Android 16 | 36 | `sw >= 600dp`、gameではない、opt-outなし、user exceptionなしなら列挙されたattributes / APIsは最終的な制約として採用されない |
| Android 15 | 36 | Android 15 tag に compat 準備コードはあるが、Android 16 の large screen default ignore 差分はない。公式 Behavior Change と同一扱いにせず、実機で比較確認 |

##### Android 16 / targetSdkVersion 36 詳細

| 条件 | 期待挙動 |
| --- | --- |
| `sw >= 600dp` / opt-outなし | `screenOrientation`、`resizeableActivity=false`、min/max aspect ratio、runtimeからの画面の向きの要求は最終的な制約として採用されない |
| `sw >= 600dp` / Activity-level opt-out あり | 該当 activity では restricted resizability を許可し、従来の compatibility mode 側へ戻る |
| `sw >= 600dp` / Application-level opt-out あり | package 全体で opt-out。AOSP は application level を先に評価 |
| `sw < 600dp` | large screen gate を満たさないため、本 Behavior Change の適用対象外 |
| full-screen | 公式文書上、列挙 attributes / APIs は ignored。pillarboxing 前提ではなく window 全体を使う |
| multi-window | 公式文書上、列挙 attributes / APIs は ignored。resize / bounds change へ対応する必要がある |
| `screenOrientation=portrait` | portraitへの固定値として判定されるが、あらゆるウィンドウサイズへ変更可能とする条件下では画面の向きを固定する指定にならない |
| `screenOrientation=landscape` | landscapeへの固定値として判定されるが、あらゆるウィンドウサイズへ変更可能とする条件下では画面の向きを固定する指定にならない |
| `screenOrientation=sensorPortrait` / `sensorLandscape` | portrait / landscapeへの固定方向として判定されるが、最終的な制約として採用されない |
| `setRequestedOrientation()`呼び出しあり | 要求値は渡るが、制限対象となる固定方向は最終的な制約として採用されない |
| `resizeableActivity=false` | `isUniversalResizeable()` により resizable 扱いになり得る |
| `minAspectRatio` / `maxAspectRatio`指定あり | あらゆるウィンドウサイズへ変更可能と判定された場合、aspect ratio policyが0扱いにする |
| game app | `ApplicationInfo.CATEGORY_GAME`により、あらゆるウィンドウサイズへ変更可能とする判定の対象外 |
| user aspect ratio setting exception | user preferenceがサイズ変更不可と互換な場合、あらゆるウィンドウサイズへ変更可能とする判定から外れる |

<a id="影響対象affected-app-types"></a>

#### 影響対象

- `android:screenOrientation` に依存するアプリ。
- portrait / landscape / reverse / sensor / user orientation 固定に依存するアプリ。
- `Activity#setRequestedOrientation()` を runtime に呼ぶアプリ。
- `Activity#getRequestedOrientation()`の戻り値に依存するアプリ。戻り値と、システムが実際に採用した画面の向き・アプリに割り当てられたウィンドウ領域を分けて確認する必要がある。
- `resizeableActivity=false` に依存するアプリ。
- `minAspectRatio` / `maxAspectRatio` に依存するアプリ。
- pillarboxing / compatibility mode に依存するアプリ。
- full-screen 前提の固定 orientation UI を持つアプリ。
- multi-window / split screen / desktop windowing 対応が不十分なアプリ。
- games。AOSP 上は `ApplicationInfo.CATEGORY_GAME` で例外。
- temporary opt-out 済みアプリ。Android 16 target では一時回避可能だが、API 37 以降を見据える必要がある。
- Compose UI アプリと View UI アプリ。window bounds / activity policy の問題なので UI toolkit に関係なく対象。

### 対応と検証

<a id="テスト観点test-considerations"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 36。
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較。
- `sw >= 600dp` と `sw < 600dp` の比較。
- full-screen と multi-window。
- split screen と desktop windowing。
- `screenOrientation=portrait` / `reversePortrait` / `sensorPortrait` / `userPortrait`。
- `screenOrientation=landscape` / `reverseLandscape` / `sensorLandscape` / `userLandscape`。
- `setRequestedOrientation()`呼び出し後に、システムが実際に採用した画面の向き、適用したConfiguration、アプリに割り当てたウィンドウ領域。
- `getRequestedOrientation()`の戻り値と、システムが最終的に採用した画面の向きの制約との差。
- `resizeableActivity=false` 指定あり / なし。
- `minAspectRatio` / `maxAspectRatio` 指定あり / なし。
- Activity-level opt-out と Application-level opt-out。
- game app category。
- user aspect ratio settings。
- pillarboxing / compatibility mode の有無。
- Activity recreation と UI state preservation。
- visual regression / screenshot testing。

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- `screenOrientation` / `setRequestedOrientation()` による UI 制御を前提にせず、window bounds と size class に応じて layout を切り替える。
- `resizeableActivity=false` と aspect ratio manifest 指定に依存した互換表示をやめ、multi-window / split screen / desktop windowing を通常の表示状態として扱う。
- `getRequestedOrientation()`の戻り値から、システムが採用した画面の向きやアプリに割り当てられたウィンドウ領域を推定しない。実際のConfiguration / WindowMetricsを確認する。
- 一時的に移行期間が必要な activity だけ `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を検討する。ただし API 37 以降を見据えて恒久対応を並行する。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

検証対象 statement:

```text
The following manifest attributes and runtime APIs are ignored across large screen devices in full-screen and multi-window modes: screenOrientation, resizableActivity, minAspectRatio, maxAspectRatio, setRequestedOrientation(), getRequestedOrientation().
```

```text
The following values for screenOrientation, setRequestedOrientation(), and getRequestedOrientation() are ignored: portrait, reversePortrait, sensorPortrait, userPortrait, landscape, reverseLandscape, sensorLandscape, userLandscape.
```

```text
Regarding display resizability, android:resizeableActivity="false", android:minAspectRatio, and android:maxAspectRatio have no effect.
```

```text
For apps targeting Android 16 (API level 36), app orientation, resizability, and aspect ratio constraints are ignored on large screens by default.
```

```text
Every app that isn't fully ready can temporarily override this behavior by opting out, which results in the previous behavior of being placed in compatibility mode.
```

<a id="最新本文との差分documentation-drift"></a>

##### 最新本文との差分

調査開始時に公式 URL の `#implementation-details` セクションを再確認した。ユーザー提示の Original statements / Applicability details と、確認時点の公式本文に実質差分はなかった。

<a id="解釈interpretation"></a>

##### 解釈

この節はAdaptive layoutsの具体的な実装詳細として、どのattribute / API / orientation valueがlarge screen上で最終的な制約として採用されなくなるかを説明している。AOSP evidenceでは、値のparsing / retentionと、WindowManager policyが最終的な制約として採用するかどうかを分けて読む必要がある。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `core/java/android/content/pm/ActivityInfo.java`
- `core/java/android/content/pm/PackageParser.java`
- `core/java/android/app/Activity.java`
- `core/java/android/view/WindowManager.java`
- `core/java/android/window/flags/windowing_frontend.aconfig`
- `services/core/java/com/android/server/wm/ActivityClientController.java`
- `services/core/java/com/android/server/wm/DisplayContent.java`
- `services/core/java/com/android/server/wm/DisplayArea.java`
- `services/core/java/com/android/server/wm/ActivityRecord.java`
- `services/core/java/com/android/server/wm/AppCompatResizeOverrides.java`
- `services/core/java/com/android/server/wm/AppCompatAspectRatioPolicy.java`
- `services/core/java/com/android/server/wm/AppCompatAspectRatioOverrides.java`
- `core/api/current.txt`
- `core/api/test-current.txt`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15の基準動作 | Android 16の調査対象動作 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` | Change ID 357141415、`@EnabledAfter(VANILLA_ICE_CREAM)` が存在 | 同じ | targetSdkVersion 36 gate と compat override の根拠 |
| `DisplayContent#getIgnoreOrientationRequest()` | large screen default ignore分岐なし | `mHasSetIgnoreOrientationRequest`がfalseかつflag enabledの場合、`isLargeScreen()`ならtrue | Android 16でlarge screenが既定で画面の向きの要求を無視する差分 |
| `DisplayContent#isLargeScreen()` / `WindowManager.LARGE_SCREEN_SMALLEST_SCREEN_WIDTH_DP` | threshold は 600 | threshold は 600 | `sw >= 600dp` 判定 |
| `PackageParser` / `screenOrientation` | manifest valueを`ActivityInfo.screenOrientation`に入れる | 同じ | parsingされることと、最終的な制約として採用されないことを分ける根拠 |
| `PackageParser` / `resizeableActivity` | manifest value から `resizeMode` を設定 | 同じ | `resizeableActivity=false` の入力経路 |
| `PackageParser` / `minAspectRatio` / `maxAspectRatio` | activity / application value を `ActivityInfo` に設定 | 同じ | min/max aspect ratio の入力経路 |
| `ActivityInfo.isFixedOrientationPortrait/Landscape()` | 公式列挙値を fixed portrait / landscape として判定 | 同じ | ignored orientation values の AOSP 対応 |
| `Activity#setRequestedOrientation()` -> `ActivityClientController#setRequestedOrientation()` | runtime API call を server に送る | 同じ | runtime API 入力経路 |
| `ActivityRecord#setRequestedOrientation()` | `setOrientation()`後、制限対象となる固定方向が解決値と異なる場合にtarget sdk 36として無視ログ | 同じ | `setRequestedOrientation()`の要求が最終的な制約として採用されないこと |
| `ActivityRecord#getOverrideOrientation()` | 制限対象となる固定方向をunspecifiedにできる | 同じ。Android 16 default large screen gateで到達しやすくなる | `screenOrientation` / 要求した画面の向きが最終的な制約として採用されないこと |
| `ActivityRecord#getRequestedOrientation()` | 要求値を返す | 同じ | `getRequestedOrientation()`は戻り値と最終的な制約を分けて解釈する根拠 |
| `ActivityRecord#isResizeable()` | `isUniversalResizeable()`を含む | 同じ | `resizeableActivity=false`による制約が無効になる経路 |
| `AppCompatAspectRatioPolicy#getMinAspectRatio()` / `getMaxAspectRatio()` | あらゆるウィンドウサイズへ変更可能と判定された場合は0 | 同じ | `minAspectRatio` / `maxAspectRatio`無効化 |
| `AppCompatResizeOverrides#allowRestrictedResizability()` | property を application / activity level で読む | 同じ | temporary opt-out |
| `WindowManager.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` | property 定義あり | property 定義あり、SDK 37 removal TODO あり | opt-out と future removal evidence |
| `AppCompatAspectRatioOverrides#userPreferenceCompatibleWithNonResizability()` | user aspect ratio code を評価 | 同じ | user aspect ratio setting exception |
| `core/api/current.txt` / `test-current.txt` | `UNIVERSAL_RESIZABLE_BY_DEFAULT` は public current ではなく test-current | 同じ | public API surface 上の新規一般 API ではなく compat/test API |

必須記入項目（Required context）:
- 入口 / 呼出元: manifest parsing -> `PackageParser` -> `ActivityInfo`、runtime API -> `Activity#setRequestedOrientation()` -> `ActivityClientController` -> `ActivityRecord#setRequestedOrientation()`、bounds / aspect ratio resolution -> `AppCompatAspectRatioPolicy`。
- 関連クラス・サービスの責務: WindowManager / ActivityTaskManager は activity の orientation、window bounds、resizeability、size compat、aspect ratio policy、letterbox / compatibility mode を解決する。
- Baseline behavior: Android 15 tag には compat change と一部準備コードはあるが、large screen で default ignore する `DisplayContent#getIgnoreOrientationRequest()` 差分はない。
- 調査対象の挙動: Android 16 tagではlarge screen displayが既定で画面の向きの要求を無視し、それがあらゆるウィンドウサイズへ変更可能とする判定に接続される。
- Diff kind: added behavior（large screen default ignore）、changed condition（targetSdkVersion 36 compat gate）、removed behavior（列挙されたmanifest attributes / runtime APIsが最終的な制約として適用される挙動）。
- Excluded code paths: PiP aspect ratio、camera compat、test-only classes、desktop decoration rendering は、本 Behavior Change の主要 gate ではないため主根拠から除外した。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| `DisplayContent#getIgnoreOrientationRequest()`にlarge screen default分岐追加 | Added behavior | Android 16で`sw >= 600dp`が既定で画面の向きの要求を無視する根拠 | High |
| `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` は `@EnabledAfter(VANILLA_ICE_CREAM)` | Changed condition / targetSdk gate | targetSdkVersion 36 以上が必要 | High |
| `PackageParser`は`screenOrientation` / `resizeableActivity` / `minAspectRatio` / `maxAspectRatio`を従来通り読む | No parsing removal | ignoredはparsingされないという意味ではなく、最終的な制約として採用されないという意味 | High |
| `ActivityInfo.isFixedOrientationPortrait/Landscape()`が公式列挙値を固定方向と判定 | Existing value mapping | 公式のignored valuesとAOSPの固定方向判定が対応 | High |
| `ActivityRecord#getOverrideOrientation()`が制限対象となる固定方向をunspecifiedに変換 | Removed behavior | `screenOrientation` / `setRequestedOrientation()`が最終的な制約として採用されないこと | High |
| `ActivityRecord#isResizeable()`が`isUniversalResizeable()`を含む | Removed behavior | `resizeableActivity=false`による制約が無効になること | High |
| `AppCompatAspectRatioPolicy`があらゆるウィンドウサイズへ変更可能と判定された場合にmin/max aspect ratioを0扱い | Removed behavior | `minAspectRatio` / `maxAspectRatio`が最終的な制約として採用されないこと | High |
| `ActivityRecord#getRequestedOrientation()`は要求値を返す | Nuance | 公式のignoredは戻り値そのものではなく、最終的な画面の向きの制約として採用されないことを意味すると解釈 | Medium |
| `WindowManager.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` に SDK 37 removal TODO | Future scope | opt-out が一時的という公式説明と整合 | Medium |

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式文書は、large screen devices の full-screen / multi-window modes で `screenOrientation`、`resizeableActivity`、`minAspectRatio`、`maxAspectRatio`、`setRequestedOrientation()`、`getRequestedOrientation()` が ignored と説明している。
- 公式文書は、portrait / reversePortrait / sensorPortrait / userPortrait / landscape / reverseLandscape / sensorLandscape / userLandscape が ignored values と説明している。
- 公式 compat page は `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 を、Android 16 / API 36 以上を target するアプリで default enabled と説明している。
- AOSP `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` は `@EnabledAfter(VANILLA_ICE_CREAM)`、`@Overridable`、`@TestApi`。
- AOSP `PackageParser` は対象 manifest attributes を `ActivityInfo` に読み込む。
- AOSP `DisplayContent#getIgnoreOrientationRequest()` は Android 16 tag で large screen default ignore 分岐を持つ。
- AOSP `AppCompatResizeOverrides` は `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` を application level、次に activity level で確認する。

<a id="observations"></a>

##### 観察

- ignoredは「manifest / API valueが一切記録されない」という意味ではなく、「large screen policy上で最終的な制約として採用されない」という意味で読むべきである。
- `getRequestedOrientation()`は要求値を返す経路が残るため、戻り値と、システムが実際に採用した画面の向き・アプリに割り当てられたウィンドウ領域との差をテストで確認する必要がある。
- Android 15 tag にも compat change と一部準備コードはあるが、Android 16 tag では large screen default ignore 経路が追加されている。
- `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` は hidden property であり、public `current.txt` の新規一般 API ではない。

<a id="hypotheses"></a>

##### 仮説

- 公式文書の `getRequestedOrientation()` ignored は、アプリが期待する orientation lock の効果が無視されるという互換性説明であり、戻り値 API が常に別値を返すという意味ではない可能性が高い。
- full-screen / multi-window の差は、アプリの bounds / relaunch / configuration handling によって顕在化の仕方が変わる。
- OEM device config や user aspect ratio settings により、同じ Android 16 / targetSdkVersion 36 でも個別端末の表示が変わる可能性がある。

<a id="conclusions"></a>

##### 調査上の結論

- 本件は `TARGET_SDK_36_CONDITIONAL`。ただし targetSdkVersion 36 だけでなく、Android 16 以上、large screen `sw >= 600dp`、game ではないこと、temporary opt-out なし、user aspect ratio exception なしという追加条件がある。
- Android 16 へ OS アップデートしただけの targetSdkVersion 35 以下アプリに、本 Behavior Change を既定適用として説明しない。
- 公式文書に列挙されたmanifest attributes / runtime APIsは、Android 16 / targetSdkVersion 36 / large screen条件下で、画面の向き・サイズ変更可否・アスペクト比の最終的な制約として採用されない。
- 顧客対応では、API valueの保持有無ではなく、アプリに実際に割り当てられたウィンドウ領域、システムが採用した画面の向き、pillarboxing、compatibility modeの差分を検証する。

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
- https://developer.android.com/about/versions/16/behavior-changes-16#implementation-details

セクション:
- Implementation details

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
- 公式文書、公式 compat framework changes、AOSP ChangeId、targetSdkVersion gate、large screen gate、manifest parsing、runtime API path、orientation / resizeability / aspect ratio policy が一致している。
- `getRequestedOrientation()`は公式文書でignoredと列挙されるが、AOSPでは要求値を返す経路が残るため、reportでは「戻り値そのもの」ではなく「最終的な画面の向きの制約として採用されない」と分けて記述する。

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

[関連要約](../../../summaries/target/device-form-factors/implementation-details-adaptive-layouts-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

注記:

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 35 | 本 Behavior Change の既定適用対象外 |
| Android 16 / targetSdkVersion 36 / `sw >= 600dp` / opt-outなし | listed attributes / APIsは、画面の向き・サイズ変更可否・アスペクト比の最終的な制約として採用されない |
| Android 16 / targetSdkVersion 36 / `sw < 600dp` | large screen 条件を満たさないため対象外 |
| Android 16 / targetSdkVersion 36 / full-screen | `screenOrientation`、`resizeableActivity=false`、min/max aspect ratioなどは最終的な制約として採用されない |
| Android 16 / targetSdkVersion 36 / multi-window | non-resizable / aspect ratio 前提ではなく bounds change に対応 |
| Android 16 / targetSdkVersion 36 / Activity or Application opt-out | Android 16 では従来の compatibility mode 側へ一時的に戻せる |
| Android 16 / targetSdkVersion 36 / game app | `ApplicationInfo.CATEGORY_GAME` により対象外 |
| Android 16 / targetSdkVersion 36 / user aspect ratio setting exception | user preferenceにより、あらゆるウィンドウサイズへ変更可能とする判定から外れる |
| Android 15 / targetSdkVersion 36 | Android 16 の large screen default ignore 差分はないため、同一挙動とは結論しない |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 条件 | 期待挙動 / 確認点 |
| --- | --- | --- | --- |
| Android 15 | 35 | baseline | 従来挙動 |
| Android 16 | 35 | OS update only | 本 Behavior Change の既定適用対象外 |
| Android 16 | 36 | `sw >= 600dp` / opt-outなし | attributes / APIsは最終的な制約として採用されない |
| Android 16 | 36 | `sw >= 600dp` / Activity opt-out | 該当 activity は一時的に従来挙動 |
| Android 16 | 36 | `sw >= 600dp` / Application opt-out | package 全体で一時的に従来挙動 |
| Android 16 | 36 | `sw < 600dp` | 対象外 |
| Android 16 | 36 | full-screen | 固定方向 / aspect ratioの前提を確認 |
| Android 16 | 36 | multi-window | resize / bounds change を確認 |
| Android 16 | 36 | game category | 対象外 |
| Android 16 | 36 | user aspect ratio setting exception | user preferenceにより、あらゆるウィンドウサイズへ変更可能とする判定から外れる |

追加テスト:
- Android 15 / targetSdkVersion 36 が検証可能な場合の比較。
- `screenOrientation=portrait` / `reversePortrait` / `sensorPortrait` / `userPortrait`。
- `screenOrientation=landscape` / `reverseLandscape` / `sensorLandscape` / `userLandscape`。
- `setRequestedOrientation()`呼び出し後に、システムが実際に採用した画面の向き、適用したConfiguration、アプリに割り当てたウィンドウ領域。
- `getRequestedOrientation()`の戻り値と、システムが最終的に採用した画面の向きの制約との差。
- `resizeableActivity=false`、`minAspectRatio`、`maxAspectRatio` 指定あり / なし。
- pillarboxing / compatibility mode の有無。
- visual regression / screenshot testing。

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

Android 16 へ OS アップデートしただけで、targetSdkVersion 35 以下のアプリにこの変更が既定適用されるとは説明しません。
targetSdkVersion 36以上に上げると、Android 16端末のlarge screenでは`screenOrientation`、`resizeableActivity=false`、`minAspectRatio`、`maxAspectRatio`、`setRequestedOrientation()`が最終的な制約として効かなくなります。
`getRequestedOrientation()` の戻り値だけで実際の orientation / bounds を判断せず、実際の configuration と window metrics で確認してください。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-16#implementation-details
- Compat framework: `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415、Android 16 / API 36 以上 target で enabled。
- AOSP files: `ActivityInfo.java`、`PackageParser.java`、`Activity.java`、`ActivityClientController.java`、`DisplayContent.java`、`ActivityRecord.java`、`AppCompatResizeOverrides.java`、`AppCompatAspectRatioPolicy.java`。
- AOSP source context: manifest/runtime input -> `ActivityInfo` / `ActivityRecord` -> `DisplayContent#getIgnoreOrientationRequest()` -> `ActivityRecord#isUniversalResizeable()` -> orientation / resizeability / aspect ratio policy。
- 差分解釈: Android 16 tagでlarge screen default ignore経路が追加。manifest / API valuesは保持され得るが、最終的な制約として採用されない。
- Gate conclusion: Android 16 以上 + targetSdkVersion 36 以上 + `sw >= 600dp` + non-game + opt-out なし + user exception なし。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](implementation-details-adaptive-layouts.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
