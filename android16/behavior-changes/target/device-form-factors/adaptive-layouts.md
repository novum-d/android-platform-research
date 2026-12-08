<a id="adaptive-layouts-調査レポート"></a>

# 大画面に適応するレイアウト 調査レポート

## 結論と対応

target36以上の大画面では向き、resize、aspect ratio制限が既定で無視され、window全体へ適応する必要がある。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 固定方向を前提にせず、window boundsとsize classに応じてlayoutを切り替える。
- fixed aspect ratio の canvas / media / preview 領域は、content の aspect ratio と container の aspect ratio を分離し、余白や crop policy を明示する。
- `resizeableActivity=false` と aspect ratio manifest 指定に依存した互換表示をやめ、multi-window / split screen / desktop windowing を通常の表示状態として扱う。

### 主な未確認・制約

- 当初調査ではAndroid 15・targetSdkVersion 36をAndroid 16と同じ挙動とは結論していない。OEM設定・ユーザー設定による表示差と、API 37以降の適用除外無効化は、このAndroid 16の調査範囲と分けて扱う。
- 宣言値/getter値の保持と実効window policyは別。画面崩れ・状態喪失はアプリ依存であり実機未実施。target37のopt-out廃止は17側の別証拠として扱う。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16/target36以上、smallest width600dp以上。 357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

### OS更新・targetSdkVersion・Compat条件

357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 固定方向を前提にせず、window boundsとsize classに応じてlayoutを切り替える。
- fixed aspect ratio の canvas / media / preview 領域は、content の aspect ratio と container の aspect ratio を分離し、余白や crop policy を明示する。
- `resizeableActivity=false` と aspect ratio manifest 指定に依存した互換表示をやめ、multi-window / split screen / desktop windowing を通常の表示状態として扱う。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36にも357141415のtarget>35ゲートとuniversal-resizable処理がある。target35の通常のcompat既定値ではこの経路は有効にならないが、大画面・フラグ・compatまたは製品設定が有効なら固定方向・比率・リサイズ制約を無視できる準備実装が存在する。
- 比較先・旧target（35）の期待挙動: Android16 r4／targetSdkVersion 35では357141415は既定無効で、target36向けの標準経路はそれだけでは有効にならない。ただし製品設定や仮想ディスプレイownerによる別のoverrideはあり得るため、全端末で固定制約が必ず維持されるとはしない。
- 比較先・新target（36）の期待挙動: Android16 r4／targetSdkVersion 36でsw600dp以上、universalResizableByDefaultとdisplay設定等が有効なら、固定方向・実効min／max比率・非リサイズ指定を無視する。game、利用者の比率設定、一時opt-out等の例外を適用し、小画面へ一般化しない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 当初調査ではAndroid 15・targetSdkVersion 36をAndroid 16と同じ挙動とは結論していない。OEM設定・ユーザー設定による表示差と、API 37以降の適用除外無効化は、このAndroid 16の調査範囲と分けて扱う。
- 宣言値/getter値の保持と実効window policyは別。画面崩れ・状態喪失はアプリ依存であり実機未実施。target37のopt-out廃止は17側の別証拠として扱う。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Adaptive layouts](https://developer.android.com/about/versions/16/behavior-changes-16#adaptive-layouts)
- 検証対象の説明: target36以上の大画面では向き、resize、aspect ratio制限が既定で無視され、window全体へ適応する必要がある。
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

比較元で確認した挙動: Android15 r36にも357141415のtarget>35ゲートとuniversal-resizable処理がある。target35の通常のcompat既定値ではこの経路は有効にならないが、大画面・フラグ・compatまたは製品設定が有効なら固定方向・比率・リサイズ制約を無視できる準備実装が存在する。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。」であり、分類 `TARGET_SDK_36_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

当初調査ではAndroid 15・targetSdkVersion 36をAndroid 16と同じ挙動とは結論していない。OEM設定・ユーザー設定による表示差と、API 37以降の適用除外無効化は、このAndroid 16の調査範囲と分けて扱う。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

target36以上の大画面では向き、resize、aspect ratio制限が既定で無視され、window全体へ適応する必要がある。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [大画面に適応するレイアウト 調査レポートの要約](../../../summaries/target/device-form-factors/adaptive-layouts-summary.md)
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

Companion guide: [Manifest / API 挙動ガイド](../../case-guides/adaptive-layouts-manifest-api-behavior-guide.md)

Implementation examples: [Compose / Navigation 3 対応例](../../implementation-examples/adaptive-layouts-implementation-examples.md)

### 結論と対応

Android 16では、targetSdkVersion 36以上のアプリについて、large screen（`sw >= 600dp`）上で固定方向、サイズ変更可否、min/max aspect ratioの制約が既定で無視される。該当するアプリは画面全体のwindowを使い、従来のpillarboxing / compatibility modeによる固定アスペクト比表示を前提にできない。

これは「Android 16 へ OS アップデートしただけ」の影響ではなく、Android 16 端末上で targetSdkVersion 36 化した場合の影響として説明する必要がある。実質影響は、large screen、非 game、opt-out なし、user aspect ratio exception なし、かつ固定 orientation / 非 resizable / aspect ratio 制約に依存する UI で発生する。

temporary opt-out は `android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` で可能だが、公式文書と AOSP comment は API level 37 以降では使えなくなる予定を示している。恒久対応は adaptive layout 化、状態保存、回転・リサイズ・desktop windowing での visual regression 解消である。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

#### 最初に確認する対応候補

- 固定方向を前提にせず、window boundsとsize classに応じてlayoutを切り替える。

- fixed aspect ratio の canvas / media / preview 領域は、content の aspect ratio と container の aspect ratio を分離し、余白や crop policy を明示する。

- `resizeableActivity=false` と aspect ratio manifest 指定に依存した互換表示をやめ、multi-window / split screen / desktop windowing を通常の表示状態として扱う。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 当初調査ではAndroid 15・targetSdkVersion 36をAndroid 16と同じ挙動とは結論していない。OEM設定・ユーザー設定による表示差と、API 37以降の適用除外無効化は、このAndroid 16の調査範囲と分けて扱う。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `TARGET_SDK_36_CONDITIONAL`

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで targetSdkVersion 35 以下の全アプリに適用されるか | No | `UNIVERSAL_RESIZABLE_BY_DEFAULT` は targetSdkVersion 36 以上で default enabled。targetSdkVersion 35 では compat change default enabled ではない |
| targetSdkVersion 36 以上が必要か | Yes | AOSP: `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 が `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.VANILLA_ICE_CREAM)` |
| 追加条件があるか | Yes | Android 16以上、large screen `sw >= 600dp`、`universal_resizable_by_default` flag、displayが画面の向きの要求を無視する状態、gameではないこと、temporary opt-out / user aspect ratio exceptionがないこと |
| Compat Change ID が関係するか | Yes | `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415。公式 compat page では Android 16/API 36 以上 target で enabled |
| 一時 opt-out があるか | Yes | `android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を application または activity property として指定 |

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
- Androidバージョン: Android 16 以上として扱う。AOSP 調査は `android-16.0.0_r4` を target evidence とした。
- targetSdkVersion: 36 以上。
- 端末・形態: display の `Configuration.smallestScreenWidthDp >= 600`。
- App category: `ApplicationInfo.CATEGORY_GAME` は除外。
- App/user state: user aspect ratio settingsでapp default / サイズ変更不可と互換な選択がある場合は、あらゆるウィンドウサイズへ変更可能とする処理経路から外れる。
- Manifestのプロパティ: `android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` が application または activity にある場合は temporary opt-out。
- UI condition: 固定方向、`resizeableActivity=false`、`minAspectRatio` / `maxAspectRatio`、pillarboxing / compatibility mode、`setRequestedOrientation()`の効果に依存するUIで影響が顕在化する。

Compat framework:
- Change ID: 357141415
- 変更名: `UNIVERSAL_RESIZABLE_BY_DEFAULT`
- 既定状態: Android Developers compat page では Android 16 / API level 36 以上を target するアプリで enabled。
- AOSP annotation: `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.VANILLA_ICE_CREAM)`。Android 15 は `VANILLA_ICE_CREAM` / API 35 なので、targetSdkVersion 36 以上で default enabled と読める。
- Force-enable / force-disable: `@Overridable` の compat change であり、公式文書も app compatibility framework で `UNIVERSAL_RESIZABLE_BY_DEFAULT` を enabled にしてテスト可能と説明している。

分類信頼度:
- High

<a id="変更内容what-changed"></a>

#### 変更内容

- Android 16 tagでは、`DisplayContent#getIgnoreOrientationRequest()`が、明示overrideがなく`universal_resizable_by_default` flagが有効な場合、large screen（`sw >= 600dp`）で画面の向きの要求を既定で無視する。
- `ActivityRecord#isUniversalResizeable()`はlarge screenかつdisplayが画面の向きの要求を無視する場合に、`UNIVERSAL_RESIZABLE_BY_DEFAULT` compat changeとapp category、opt-out、user aspect ratio settingを評価する。
- あらゆるウィンドウサイズへ変更可能と判定されたactivityは、`isResizeable()`がtrueになり、`resizeableActivity=false`相当のサイズ変更不可という制約が実質的に効かなくなる。
- `ActivityRecord#getOverrideOrientation()`は制限対象となる固定方向を`SCREEN_ORIENTATION_UNSPECIFIED`に置き換える。manifestの`screenOrientation`とruntimeの`setRequestedOrientation()`は、制約が適用される条件では画面の向きを固定する指定として扱われない。
- `AppCompatAspectRatioPolicy#getMinAspectRatio()` / `getMaxAspectRatio()`は、activityがあらゆるウィンドウサイズへ変更可能と判定された場合に、manifestのmin/max aspect ratioを0として扱う。
- `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` は application / activity level の temporary opt-out として読み取られる。

<a id="適用条件applicability"></a>

#### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

##### OS アップデート時の挙動

- Android 16 に OS アップデートしただけで targetSdkVersion 35 以下の全アプリに適用されるか: No。
- Android 16 / targetSdkVersion 35: `UNIVERSAL_RESIZABLE_BY_DEFAULT` は default enabled ではない。従来の orientation、resizability、aspect ratio、compatibility mode / pillarboxing の扱いが残る想定。
- ただし OEM / device config の `ignore_activity_orientation_request` 系設定、ユーザー aspect ratio 設定、既存の app compat override は別条件として存在するため、個別端末での表示は device policy を確認する必要がある。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

##### targetSdkVersion 36 以上での挙動

- Android 16 / targetSdkVersion 36 / `sw >= 600dp` / gameではない / opt-outなし / user exceptionなし: 固定方向、サイズ変更不可、min/max aspect ratioの制約が無視され、appはavailable areaを満たす。
- `setRequestedOrientation()`を呼んでも固定方向の指定は適用されず、ログ上はtarget sdk 36により固定方向の要求を無視した旨の経路がある。
- `getRequestedOrientation()`は`super.getOverrideOrientation()`を返す実装で、公式文書の「ignored」は最終的なレイアウトや画面の向きの制約として採用されないという意味で読む。アプリが戻り値そのものをbusiness logicに使う場合は、端末上で期待値を確認する必要がある。

##### Android 15 / targetSdkVersion 36

- `android-15.0.0_r36` にも `UNIVERSAL_RESIZABLE_BY_DEFAULT` / opt-out property / `ActivityRecord#isUniversalResizeable()` の準備コードは存在する。
- ただし、`android-16.0.0_r4`では`DisplayContent#getIgnoreOrientationRequest()`に「large screenでは既定で画面の向きの要求を無視する」分岐が追加されている。Android 15 tagには同等のdefault large screen分岐は確認できなかった。
- よって Android 15 端末上の targetSdkVersion 36 は、Android 16 の公式 Behavior Change と同一とは結論しない。テスト可能な環境があれば、Android 16 / targetSdkVersion 36 との差分を実測する。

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
| Android 16 | 36 | `sw >= 600dp`、game ではない、opt-out なし、user exception なしなら orientation / resizability / aspect ratio constraints を無視 |
| Android 15 | 36 | Android 15 tag に compat 準備コードはあるが、Android 16 の large screen default ignore 差分はない。公式 Behavior Change と同一扱いにせず、実機で比較確認 |

##### Android 16 / targetSdkVersion 36 詳細

| 条件 | 期待挙動 |
| --- | --- |
| `sw >= 600dp` / opt-outなし | 固定方向、サイズ変更不可、min/max aspect ratioの制約は無視され、window全体を使用 |
| `sw >= 600dp` / Activity-level opt-out あり | 該当 activity では restricted resizability を許可し、従来の compatibility mode 側へ戻る |
| `sw >= 600dp` / Application-level opt-out あり | package 全体で opt-out。AOSP は application level を先に評価 |
| `sw < 600dp` | large screen gate を満たさないため、本 Behavior Change の適用対象外 |
| game app | `ApplicationInfo.CATEGORY_GAME`により、あらゆるウィンドウサイズへ変更可能とする判定の対象外 |
| user aspect ratio setting exception | user preferenceがサイズ変更不可と互換な場合、あらゆるウィンドウサイズへ変更可能とする判定から外れる |
| multi-window | 公式文書上は large screen devices の multi-window でも ignored。AOSP の resizable 判定により non-resizable 制約を避ける |
| full-screen | 公式文書上は full-screen でも ignored。pillarboxing 前提ではなく window 全体を使う |

<a id="影響対象affected-app-types"></a>

#### 影響対象

- portrait / landscape固定に依存するアプリ: large screenでは指定した画面の向きが最終的な制約にならず、横長/縦長windowにstretchされる。
- `resizeableActivity=false` に依存するアプリ: large screen で non-resizable 前提が崩れ、multi-window / desktop windowing / split screen で再レイアウトが必要になる。
- `minAspectRatio` / `maxAspectRatio` に依存するアプリ: aspect ratio による bounds 制限が効かず、固定アスペクト比 UI、camera preview 風 UI、ゲーム風 canvas UI が崩れる可能性がある。
- pillarboxing / compatibility mode に依存するアプリ: compatibility mode に置かれる前提で余白、背景、入力領域、animation 範囲を設計している場合に差分が出る。
- `setRequestedOrientation()` を runtime に呼ぶアプリ: large screen で orientation lock として効かない。Activity recreation / state preservation の想定を見直す。
- `getRequestedOrientation()`の戻り値に依存するアプリ: システムが実際に採用した画面の向きと、アプリが要求した画面の向きを混同しない。戻り値依存のlogicは実機確認が必要。
- large screen / tablet / foldable / desktop windowing 対応が不十分なアプリ: stretch、off-screen component、固定寸法、状態消失、入力 UI 崩れが出やすい。
- ゲーム: 公式・AOSP とも例外。ただし `android:appCategory` / `ApplicationInfo.CATEGORY_GAME` が正しく設定されているか確認する。
- temporary opt-out 済みアプリ: Android 16 target では一時回避可能。ただし API 37 以降を見据えた恒久対応が必要。
- Compose UI アプリと View UI アプリ: framework の windowing / bounds behavior なので UI toolkit に関係なく対象。Compose でも adaptive layout、state preservation、window size class 相当の検証が必要。

### 対応と検証

<a id="テスト観点test-considerations"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 36。
- Android 15 端末上の targetSdkVersion 36 が検証可能なら、Android 16 / targetSdkVersion 36 と比較する。
- `sw >= 600dp` と `sw < 600dp` の比較。
- portrait / landscape / reverse / sensor / user orientation 指定。
- `setRequestedOrientation()` 呼び出し後の orientation、configuration、recreation、layout bounds。
- `getRequestedOrientation()`の戻り値と、システムが実際に採用した画面の向き・アプリに割り当てられたウィンドウ領域との差。
- `resizeableActivity=false` 指定あり / なし。
- `minAspectRatio` / `maxAspectRatio` 指定あり / なし。
- full-screen と multi-window。
- split screen と desktop windowing。
- Activity-level opt-out と Application-level opt-out。
- game app category。
- user aspect ratio settings。
- Activity recreation と UI state preservation。
- stretched layout、off-screen animation / component、固定アスペクト比前提 UI の visual regression。

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- 固定方向を前提にせず、window boundsとsize classに応じてlayoutを切り替える。
- fixed aspect ratio の canvas / media / preview 領域は、content の aspect ratio と container の aspect ratio を分離し、余白や crop policy を明示する。
- `resizeableActivity=false` と aspect ratio manifest 指定に依存した互換表示をやめ、multi-window / split screen / desktop windowing を通常の表示状態として扱う。
- `setRequestedOrientation()` による UI 制御を見直し、必要なら component 単位の layout adaptation と state restoration に置き換える。
- 一時的に移行期間が必要な activity だけ `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を検討する。ただし API 37 以降を見据えて恒久対応を並行する。

代表例として、繰り返し項目は端末種別や orientation ではなく、現在利用できる app window の幅に追従させる。

```kotlin
LazyVerticalGrid(
    columns = GridCells.Adaptive(minSize = 280.dp),
) {
    items(items, key = Item::id) { item ->
        ItemCard(item = item, modifier = Modifier.fillMaxWidth())
    }
}
```

navigation bar / rail、Navigation 3 list-detail、media scaling、state restoration、form factor 別 screenshot test を含む移行例は[Adaptive layouts実装例](../../implementation-examples/adaptive-layouts-implementation-examples.md)を参照する。コードは完成品ではなく、対象アプリの既存architectureへ調整して組み込む。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

検証対象 statement:

```text
For apps targeting Android 16 (API level 36), orientation, resizability, and aspect ratio restrictions no longer apply on displays with smallest width >= 600dp.
```

```text
Apps fill the entire display window, regardless of aspect ratio or a user's preferred orientation, and pillarboxing isn't used.
```

```text
You can also test this behavior by using the app compatibility framework and enabling the UNIVERSAL_RESIZABLE_BY_DEFAULT compat flag.
```

```text
The following manifest attributes and runtime APIs are ignored across large screen devices in full-screen and multi-window modes: screenOrientation, resizableActivity, minAspectRatio, maxAspectRatio, setRequestedOrientation(), getRequestedOrientation().
```

```text
Regarding display resizability, android:resizeableActivity="false", android:minAspectRatio, and android:maxAspectRatio have no effect.
```

```text
Every app that isn't fully ready can temporarily override this behavior by opting out, which results in the previous behavior of being placed in compatibility mode.
```

```text
The Android 16 orientation, resizability, and aspect ratio restrictions don't apply in the following situations: Games, users explicitly opting in to the app's default behavior in aspect ratio settings of the device, screens that are smaller than sw600dp.
```

```text
The opt-out is temporary and won't apply when targeting API level 37 in a future Android release.
```

<a id="最新本文との差分documentation-drift"></a>

##### 最新本文との差分

調査開始時に公式 URL の `#adaptive-layouts` セクションを再確認した。ユーザー提示の Original statements / Applicability details と、確認時点の公式本文に実質差分はなかった。

<a id="解釈interpretation"></a>

##### 解釈

公式文書は、Android 16 / targetSdkVersion 36 以上の large screen 向け Behavior Change として説明している。したがって顧客向けには、targetSdkVersion 35 以下の既存アプリが Android 16 へ OS アップデートしただけで同じ制約無視を受ける、とは説明しない。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `core/java/android/content/pm/ActivityInfo.java`
- `core/java/android/view/WindowManager.java`
- `core/java/android/window/flags/windowing_frontend.aconfig`
- `services/core/java/com/android/server/wm/DisplayContent.java`
- `services/core/java/com/android/server/wm/DisplayArea.java`
- `services/core/java/com/android/server/wm/ActivityRecord.java`
- `services/core/java/com/android/server/wm/AppCompatResizeOverrides.java`
- `services/core/java/com/android/server/wm/AppCompatAspectRatioPolicy.java`
- `services/core/java/com/android/server/wm/AppCompatAspectRatioOverrides.java`
- `services/core/java/com/android/server/wm/ActivityClientController.java`
- `core/api/current.txt`
- `core/api/test-current.txt`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Baseline Android 15 | Target Android 16 | 関連性 |
| --- | --- | --- | --- |
| `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` | Change ID 357141415、`@EnabledAfter(VANILLA_ICE_CREAM)` が存在 | 同じ | targetSdkVersion 36 gate と compat override の根拠 |
| `DisplayContent#getIgnoreOrientationRequest()` | large screen default ignore分岐なし | `mHasSetIgnoreOrientationRequest`がfalseかつflag enabledの場合、`isLargeScreen()`ならtrue | Android 16でlarge screenが既定で画面の向きの要求を無視する差分 |
| `DisplayContent#isLargeScreen()` | 未確認 | `smallestScreenWidthDp >= WindowManager.LARGE_SCREEN_SMALLEST_SCREEN_WIDTH_DP` | `sw >= 600dp` 判定 |
| `WindowManager.LARGE_SCREEN_SMALLEST_SCREEN_WIDTH_DP` | 600 | 600 | large screen threshold |
| `ActivityRecord#isUniversalResizeable()` | 準備コードあり | large screen + ignore orientation + compat + opt-out + user setting を評価 | orientation / aspect ratio / resizability をまとめて無視する central gate |
| `ActivityRecord#canBeUniversalResizeable()` | `CATEGORY_GAME` を false にする | 同じ | game exception |
| `ActivityRecord#isResizeable()` | `isUniversalResizeable()` を含む | 同じ | `resizeableActivity=false` が実質無効になる経路 |
| `ActivityRecord#getOverrideOrientation()` | 制限対象となる固定方向をunspecifiedにできる | 同じ。Android 16 default large screen gateで到達しやすくなる | `screenOrientation` / `setRequestedOrientation()`が最終的な制約として採用されないこと |
| `AppCompatAspectRatioPolicy#getMinAspectRatio()` / `getMaxAspectRatio()` | あらゆるウィンドウサイズへ変更可能と判定された場合は0 | 同じ。Android 16 default large screen gateで到達しやすくなる | `minAspectRatio` / `maxAspectRatio`無効化 |
| `AppCompatResizeOverrides#allowRestrictedResizability()` | property を application / activity level で読む | 同じ | temporary opt-out |
| `WindowManager.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` | property 定義あり | property 定義あり、SDK 37 removal TODO あり | opt-out と future removal evidence |
| `AppCompatAspectRatioOverrides#userPreferenceCompatibleWithNonResizability()` | user aspect ratio code を評価 | 同じ | user aspect ratio setting exception |
| `core/api/current.txt` / `test-current.txt` | `UNIVERSAL_RESIZABLE_BY_DEFAULT` は public current ではなく test-current | 同じ | public API surface 上の新規一般 API ではなく compat/test API |

必須記入項目（Required context）:
- 入口 / 呼出元: activity launch / reparent / configuration resolution、`Activity#setRequestedOrientation()` -> `ActivityClientController#setRequestedOrientation()` -> `ActivityRecord#setRequestedOrientation()`、layout bounds resolution -> `AppCompatAspectRatioPolicy`。
- 関連クラス・サービスの責務: WindowManager/ActivityTaskManager は activity の orientation、windowing mode、size compat、letterbox bounds、aspect ratio constraints を解決する。
- Baseline behavior: Android 15 tag には compat change と一部準備コードはあるが、large screen で default ignore する `DisplayContent#getIgnoreOrientationRequest()` 差分はない。
- 調査対象の挙動: Android 16 tagではlarge screen displayが既定で画面の向きの要求を無視し、それがあらゆるウィンドウサイズへ変更可能とする判定に接続される。
- Diff kind: added behavior（large screen default ignore）、changed condition（targetSdkVersion 36 compat gate）、removed behavior（固定方向・サイズ変更不可・アスペクト比の制約が最終的に適用される挙動）。
- Excluded code paths: PiP aspect ratio、camera compat、test-only classes、desktop decoration rendering は、本 Behavior Change の主要 gate ではないため主根拠から除外した。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| `DisplayContent#getIgnoreOrientationRequest()`にlarge screen default分岐追加 | Added behavior | Android 16で`sw >= 600dp`が既定で画面の向きの要求を無視する根拠 | High |
| `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` は `@EnabledAfter(VANILLA_ICE_CREAM)` | Changed condition / targetSdk gate | targetSdkVersion 36 以上が必要 | High |
| `ActivityRecord#canBeUniversalResizeable()` が `ApplicationInfo.CATEGORY_GAME` を除外 | Exception | game app 例外 | High |
| `ActivityRecord#isUniversalResizeable()` が opt-out property を確認 | Exception / opt-out | temporary opt-out で従来挙動へ戻る | High |
| `AppCompatAspectRatioPolicy`があらゆるウィンドウサイズへ変更可能と判定された場合にmin/max aspect ratioを0扱い | Removed behavior | `minAspectRatio` / `maxAspectRatio`が最終的な制約として採用されないこと | High |
| `ActivityRecord#getOverrideOrientation()`が制限対象となる固定方向をunspecifiedに変換 | Removed behavior | manifest / runtimeの固定方向が最終的な制約として採用されないこと | High |
| `WindowManager.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` に SDK 37 removal TODO | Future scope | opt-out が一時的という公式説明と整合 | Medium |
| public `current.txt` に新規 public API なし、`test-current.txt` に compat ID | API surface | 一般 app API 追加ではなく platform behavior / compat change | High |

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式文書は Android 16 / API 36 target アプリの Behavior Change として、`sw >= 600dp` display で orientation、resizability、aspect ratio restrictions が適用されないと説明している。
- 公式 compat page は `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 を、Android 16 / API 36 以上を target するアプリで default enabled と説明している。
- AOSP `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` は `@EnabledAfter(VANILLA_ICE_CREAM)`、`@Overridable`、`@TestApi`。
- AOSP `DisplayContent#getIgnoreOrientationRequest()` は Android 16 tag で large screen default ignore 分岐を持つ。
- AOSP `ActivityRecord#canBeUniversalResizeable()` は game app を除外する。
- AOSP `AppCompatResizeOverrides` は `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` を application level、次に activity level で確認する。
- AOSP `WindowManager.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` には SDK 37 で削除する TODO がある。

<a id="observations"></a>

##### 観察

- Android 15 tag にも compat change と一部準備コードはあるが、Android 16 tag では large screen default ignore 経路が追加されている。
- `screenOrientation` / `setRequestedOrientation()`はAPI call自体が消えるのではなく、large screenであらゆるウィンドウサイズへ変更可能とする条件下では、最終的な画面の向きの制約として採用されなくなる。
- `getRequestedOrientation()` は AOSP 上では `super.getOverrideOrientation()` を返す経路が残るため、公式文書の「ignored」は戻り値の機械的な no-op というより、large screen layout policy 上の制約無視として解釈するのが妥当。
- `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` は hidden property であり、public `current.txt` の新規一般 API ではない。

<a id="hypotheses"></a>

##### 仮説

- OEM device config や user aspect ratio settings により、同じ Android 16 / targetSdkVersion 36 でも個別端末の表示が変わる可能性がある。
- Android 15 端末上の targetSdkVersion 36 は、compat change 準備コードの存在だけでは Android 16 large screen behavior と同一とは言えない。実機で target 36 アプリを install / run できる環境があれば追加確認が必要。
- API 37 で opt-out が無効化される実装 gate は Android 16 r4 scope では確認対象外で、Android 17 以降の tag で別途確認する必要がある。

<a id="conclusions"></a>

##### 調査上の結論

- 本件は `TARGET_SDK_36_CONDITIONAL`。ただし targetSdkVersion 36 だけでなく、Android 16 以上、large screen `sw >= 600dp`、game ではないこと、temporary opt-out なし、user aspect ratio exception なしという追加条件がある。
- Android 16 へ OS アップデートしただけの targetSdkVersion 35 以下アプリに、本 Behavior Change を既定適用として説明しない。
- 顧客対応では、targetSdkVersion 36 化時の large screen regression risk として、orientation lock、non-resizable、aspect ratio、pillarboxing 前提を棚卸しする。
- temporary opt-out は移行期間の回避策であり、最終対応は adaptive layout 化と large screen / multi-window / desktop windowing テストである。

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
- ローカル checkout の HEAD は `android-16.0.0_r4` そのものではないため、AOSP evidence は `git show <tag>:<path>` と `git diff android-15.0.0_r36 android-16.0.0_r4 -- <path>` で明示 tag を参照した。

<a id="behavior-change-文書behavior-change-source"></a>

##### Behavior Change 文書

文書:
- https://developer.android.com/about/versions/16/behavior-changes-16#adaptive-layouts

セクション:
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
- 公式文書、公開compat framework changes、AOSPのcompat ChangeId、targetSdkVersion gate、large screen gate、game exception、manifest property opt-out、min/max aspect ratioと画面の向きの要求を無視する経路が一致している。
- Android 15 tag にも `UNIVERSAL_RESIZABLE_BY_DEFAULT` の準備コードは存在するが、Android 16 tag 差分で `DisplayContent#getIgnoreOrientationRequest()` に large screen default ignore 経路が追加されているため、Android 15 端末上の targetSdkVersion 36 は Android 16 の公式 Behavior Change と同一扱いにしない。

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

[関連要約](../../../summaries/target/device-form-factors/adaptive-layouts-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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
| Android 16 / targetSdkVersion 35 | 本 Behavior Change の既定適用対象外。従来の orientation / aspect ratio / compatibility mode を維持する想定 |
| Android 16 / targetSdkVersion 36 / `sw >= 600dp` / opt-outなし | 固定方向、サイズ変更不可、min/max aspect ratioの制約が無視され、pillarboxingなしでwindow全体を使用 |
| Android 16 / targetSdkVersion 36 / `sw < 600dp` | large screen 条件を満たさないため対象外 |
| Android 16 / targetSdkVersion 36 / game app | `ApplicationInfo.CATEGORY_GAME` により対象外 |
| Android 16 / targetSdkVersion 36 / opt-out あり | Android 16 では従来の compatibility mode 側へ一時的に戻せる |
| Android 15 / targetSdkVersion 36 | Android 16 の large screen default ignore 差分はないため、同一挙動とは結論しない |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 OS（Device OS） | targetSdkVersion | 条件 | 期待挙動 |
| --- | --- | --- | --- |
| Android 15 | 35 | baseline | 従来挙動 |
| Android 16 | 35 | OS update only | 本 Behavior Change の既定適用対象外 |
| Android 16 | 36 | `sw >= 600dp` / opt-out なし | 制約無視、window 全体を使用 |
| Android 16 | 36 | `sw >= 600dp` / Activity opt-out | 該当 activity は一時的に従来挙動 |
| Android 16 | 36 | `sw >= 600dp` / Application opt-out | package 全体で一時的に従来挙動 |
| Android 16 | 36 | `sw < 600dp` | 対象外 |
| Android 16 | 36 | game category | 対象外 |

追加テスト:
- portrait / landscape / reverse / sensor / user orientation 指定。
- `setRequestedOrientation()` 呼び出し後の orientation、configuration、activity recreation。
- `getRequestedOrientation()`の戻り値と、アプリに実際に割り当てられたウィンドウ領域。
- `resizeableActivity=false`、`minAspectRatio`、`maxAspectRatio` 指定あり / なし。
- full-screen、multi-window、split screen、desktop windowing。
- user aspect ratio settings。
- stretched layout、off-screen component、固定アスペクト比 UI、入力欄、animation、state restoration。

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

Android 16 へ OS アップデートしただけで、targetSdkVersion 35 以下のアプリにこの変更が既定適用されるとは説明しません。
targetSdkVersion 36 以上に上げると、Android 16 端末の large screen では固定 orientation、非 resizable、min/max aspect ratio、pillarboxing の前提が効かなくなります。
対象アプリは tablet / foldable / desktop windowing / split screen で、画面全体に伸びたときの layout、state preservation、visual regression を確認してください。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-16#adaptive-layouts
- Compat framework: `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415、Android 16 / API 36 以上 target で enabled。
- AOSP files: `ActivityInfo.java`、`WindowManager.java`、`DisplayContent.java`、`ActivityRecord.java`、`AppCompatResizeOverrides.java`、`AppCompatAspectRatioPolicy.java`、`AppCompatAspectRatioOverrides.java`。
- AOSP source context: `DisplayContent#getIgnoreOrientationRequest()` -> `ActivityRecord#isUniversalResizeable()` -> orientation / resizability / aspect ratio policy。
- 差分解釈: Android 16 tag で large screen default ignore 経路が追加。compat gate は targetSdkVersion 36、game / opt-out / user setting は例外。
- Gate conclusion: Android 16 以上 + targetSdkVersion 36 以上 + `sw >= 600dp` + non-game + opt-out なし + user exception なし。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](adaptive-layouts.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
