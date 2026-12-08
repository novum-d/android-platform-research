

# Common breaking changes 調査レポート

## 結論と対応

固定縦画面/比率前提は伸長や画面外配置を招き、回転による再生成では状態保存が必要になる。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 固定方向を前提にせず、window boundsとsize classに応じてlayoutを切り替える。
- fixed aspect ratio の canvas / media / preview 領域は、content aspect ratio と container aspect ratio を分離し、余白や crop policy を明示する。
- absolute position / off-screen animation は window bounds 依存で再計算し、tablet / foldable / desktop windowing の screenshot regression を追加する。

### 主な未確認・制約

- 画面再生成や状態消失の影響は、configChanges・UI構成・状態管理の実装に依存する。原調査の影響予測はOEM設定やユーザー設定の差を含むため、特定アプリでの発生確認と同一視しない。
- 宣言値/getter値の保持と実効window policyは別。画面崩れ・状態喪失はアプリ依存であり実機未実施。target37のopt-out廃止は17側の別証拠として扱う。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16/target36以上/sw600dp以上で制約無視が有効。 357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

### OS更新・targetSdkVersion・Compat条件

357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 固定方向を前提にせず、window boundsとsize classに応じてlayoutを切り替える。
- fixed aspect ratio の canvas / media / preview 領域は、content aspect ratio と container aspect ratio を分離し、余白や crop policy を明示する。
- absolute position / off-screen animation は window bounds 依存で再計算し、tablet / foldable / desktop windowing の screenshot regression を追加する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36にも大画面で制約を無視できる準備実装とActivityのサイズ・方向変更処理がある。target35の標準条件では357141415は既定無効だが、別overrideやフラグ状態次第で表示条件が変わる。固定レイアウトの崩れや状態喪失を実測したものではない。
- 比較先・旧target（35）の期待挙動: Android16／targetSdkVersion 35は本target36ゲートでは表示制約を無視しない。ただし通常の回転・window変更や別overrideは既存の仕組みとして起こり得るため、target35ならレイアウト・状態保存の検証が不要とはしない。
- 比較先・新target（36）の期待挙動: Android16／targetSdkVersion 36で大画面の制約無視が適用されると、固定比率・固定配置前提の表示に崩れが生じ得る。回転等でActivityが再生成される場合の状態保持はアプリ実装に依存し、OSが無条件にデータを削除する変更ではない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 画面再生成や状態消失の影響は、configChanges・UI構成・状態管理の実装に依存する。原調査の影響予測はOEM設定やユーザー設定の差を含むため、特定アプリでの発生確認と同一視しない。
- 宣言値/getter値の保持と実効window policyは別。画面崩れ・状態喪失はアプリ依存であり実機未実施。target37のopt-out廃止は17側の別証拠として扱う。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Common breaking changes](https://developer.android.com/about/versions/16/behavior-changes-16#common-breaking)
- 検証対象の説明: 固定縦画面/比率前提は伸長や画面外配置を招き、回転による再生成では状態保存が必要になる。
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

比較元で確認した挙動: Android15 r36にも大画面で制約を無視できる準備実装とActivityのサイズ・方向変更処理がある。target35の標準条件では357141415は既定無効だが、別overrideやフラグ状態次第で表示条件が変わる。固定レイアウトの崩れや状態喪失を実測したものではない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。」であり、分類 `TARGET_SDK_36_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

画面再生成や状態消失の影響は、configChanges・UI構成・状態管理の実装に依存する。原調査の影響予測はOEM設定やユーザー設定の差を含むため、特定アプリでの発生確認と同一視しない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

固定縦画面/比率前提は伸長や画面外配置を招き、回転による再生成では状態保存が必要になる。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [Common breaking changes 調査レポートの要約](../../../summaries/target/device-form-factors/common-breaking-changes-adaptive-layouts-summary.md)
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

### 結論と対応

Android 16 では、targetSdkVersion 36 以上のアプリが `sw >= 600dp` の large screen で実行される場合、orientation、resizability、aspect ratio の制約が既定で無視される。この結果、portrait 固定・小画面前提・固定 aspect ratio 前提の UI は、window 全体に stretch されたり、animation / component が想定外の位置に出たりする可能性がある。

この `Common breaking changes` 節は、platform が直接 UI を壊す専用処理を追加したというより、上位の adaptive layout behavior によってアプリの固定前提が崩れるリスクを説明している。state loss についても、platform がアプリ状態を消すというより、device rotation / bounds change / multi-window resize による Activity recreation 増加に対して、アプリが状態保存を実装していない場合に発生する。

顧客向けには「Android 16 へ OS アップデートしただけの影響」と「targetSdkVersion 36 化した時の large screen 影響」を分けて説明する。temporary opt-out は Android 16 では使えるが一時策であり、恒久対応は adaptive layout、state preservation、visual regression testing である。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

#### 最初に確認する対応候補

- 固定方向を前提にせず、window boundsとsize classに応じてlayoutを切り替える。

- fixed aspect ratio の canvas / media / preview 領域は、content aspect ratio と container aspect ratio を分離し、余白や crop policy を明示する。

- absolute position / off-screen animation は window bounds 依存で再計算し、tablet / foldable / desktop windowing の screenshot regression を追加する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 画面再生成や状態消失の影響は、configChanges・UI構成・状態管理の実装に依存する。原調査の影響予測はOEM設定やユーザー設定の差を含むため、特定アプリでの発生確認と同一視しない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `TARGET_SDK_36_CONDITIONAL`

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下の全アプリに適用されるか | No | 上位 behavior の `UNIVERSAL_RESIZABLE_BY_DEFAULT` は targetSdkVersion 36 以上で default enabled |
| targetSdkVersion 36 以上が必要か | Yes | AOSP `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 は `@EnabledAfter(VANILLA_ICE_CREAM)` |
| large screen条件が必要か | Yes | Android 16の`DisplayContent#getIgnoreOrientationRequest()`は`sw >= 600dp`で画面の向きの要求を既定で無視する |
| UI 破壊・state loss は platform の直接動作か | Partly / No | platform は制約無視・configuration change・relaunch 経路を提供する。stretched layout、off-screen component、state loss は主にアプリ実装の前提が崩れるリスク |
| Compat framework でテストできるか | Yes | 公式 compat page は `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 を Android 16 target で enabled と説明 |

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
- App category: `ApplicationInfo.CATEGORY_GAME` ではない。
- ユーザー設定: user aspect ratio setting が app default / 非 resizable と互換な例外状態ではない。
- Opt-out: `android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` が application / activity に指定されていない。
- App implementation risk: small portrait-only layout、fixed aspect ratio、absolute positioning、off-screen animation、state preservation 不足、configuration / bounds change 未対応がある場合に顕在化しやすい。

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
- `AppCompatAspectRatioPolicy#getMinAspectRatio()` / `getMaxAspectRatio()`は、あらゆるウィンドウサイズへ変更可能と判定された場合にmin/max aspect ratioを0として扱う。
- `ActivityRecord#ensureActivityConfiguration()` / `updateReportedConfigurationAndSend()` は configuration / display / bounds 変更を評価し、必要なら `relaunchActivityLocked()` を呼ぶ。device rotation や resize が増えれば、アプリが処理すべき configuration / recreation ケースも増える。
- AOSP は app UI の stretched layout や state loss を直接作るのではなく、制約無視と再構成機会を増やす。UI 崩れと state loss は、固定 layout・固定座標・状態保存不足の app implementation risk として説明する。

<a id="適用条件applicability"></a>

#### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

##### OS アップデート時の挙動

- Android 16 に OS アップデートしただけで targetSdkVersion 35 以下の全アプリに適用されるか: No。
- Android 16 / targetSdkVersion 35: `UNIVERSAL_RESIZABLE_BY_DEFAULT` は default enabled ではない。従来の orientation、resizability、aspect ratio、compatibility mode / pillarboxing の扱いが残る想定。
- ただし OEM / device config の `ignore_activity_orientation_request` 系設定、ユーザー aspect ratio settings、既存 app compat override は別条件として存在するため、個別端末の挙動は device policy を確認する。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

##### targetSdkVersion 36 以上での挙動

- Android 16 / targetSdkVersion 36 / `sw >= 600dp` / game ではない / opt-out なし / user exception なし: orientation、resizability、aspect ratio constraints は無視される。
- その結果、small portrait layout、fixed aspect ratio layout、off-screen animation、fixed-position component は visual issue を起こす可能性がある。
- device rotation / bounds change / multi-window resize により configuration change や Activity recreation の機会が増える。状態保存が不十分な場合、form input、scroll position、navigation state、media playback state などが失われる可能性がある。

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
| Android 16 | 36 | `sw >= 600dp`、game ではない、opt-out なし、user exception なしなら orientation / resizability / aspect ratio constraints を無視。UI / state preservation risk が増える |
| Android 15 | 36 | Android 15 tag に compat 準備コードはあるが、Android 16 の large screen default ignore 差分はない。公式 Behavior Change と同一扱いにせず、実機で比較確認 |

##### Android 16 / targetSdkVersion 36 詳細

| 条件 | 期待挙動 |
| --- | --- |
| `sw >= 600dp` / opt-outなし | 固定方向、サイズ変更不可、min/max aspect ratioの制約は無視され、window全体を使用。small portrait layoutはstretch risk |
| `sw >= 600dp` / Activity-level opt-out あり | 該当 activity では restricted resizability を許可し、従来の compatibility mode 側へ戻る |
| `sw >= 600dp` / Application-level opt-out あり | package 全体で opt-out。AOSP は application level を先に評価 |
| `sw < 600dp` | large screen gate を満たさないため、本 Behavior Change の適用対象外 |
| game app | `ApplicationInfo.CATEGORY_GAME`により、あらゆるウィンドウサイズへ変更可能とする判定の対象外 |
| user aspect ratio setting exception | user preferenceがサイズ変更不可と互換な場合、あらゆるウィンドウサイズへ変更可能とする判定から外れる |
| multi-window | constraints ignored により resize / bounds change へ対応する必要がある |
| full-screen | pillarboxing 前提ではなく window 全体を使う |
| split screen | window bounds 変化により fixed-size / absolute-position UI の崩れを確認する |
| desktop windowing | free resize / windowing mode resize による relaunch または config callback を確認する |
| device rotation | rotation により configuration change / recreation が増える可能性がある |
| Activity recreation with saved state | state restoration が正しく実装されていれば user state loss は抑制可能 |
| Activity recreation without saved state | navigation state、form input、scroll position、media state などの loss risk |

<a id="影響対象affected-app-types"></a>

#### 影響対象

- small layout locked in portrait orientation 前提のアプリ: large screen で横長 / 大画面 bounds に stretch されやすい。
- portrait / landscape固定に依存するアプリ: 固定方向が最終的な制約にならず、想定外の画面の向き・ウィンドウ領域で表示される。
- fixed aspect ratio 前提の UI を持つアプリ: canvas、media、preview、custom view の scaling / crop / letterbox policy を明示する必要がある。
- `resizeableActivity=false` に依存するアプリ: large screen で non-resizable 前提が崩れ、multi-window / desktop windowing / split screen で再レイアウトが必要になる。
- `minAspectRatio` / `maxAspectRatio` に依存するアプリ: aspect ratio による bounds 制限が効かず、固定アスペクト比 UI が崩れる可能性がある。
- pillarboxing / compatibility mode に依存するアプリ: compatibility mode に置かれる前提の余白、背景、入力領域、animation 範囲が崩れる可能性がある。
- off-screen animation / fixed-position component を持つアプリ: window bounds 全体使用により、開始位置・終了位置・可視範囲が想定とずれる可能性がある。
- Activity recreation 時の state preservation が不十分なアプリ: form input、navigation state、scroll position、media playback state を失う可能性がある。
- configuration change / bounds change を十分に扱っていないアプリ: `onConfigurationChanged`、relaunch、resource reload のテストが必要。
- `setRequestedOrientation()` を runtime に呼ぶアプリ: large screen で orientation lock として効かない。
- `getRequestedOrientation()`の戻り値に依存するアプリ: 要求値と、システムが実際に採用した画面の向き・アプリに割り当てられたウィンドウ領域を混同しない。
- large screen / tablet / foldable / desktop windowing 対応が不十分なアプリ: stretch、off-screen component、固定寸法、状態消失が出やすい。
- ゲーム: AOSP 上は `ApplicationInfo.CATEGORY_GAME` で例外。`android:appCategory` の設定確認が必要。
- temporary opt-out 済みアプリ: Android 16 target では一時回避可能。ただし API 37 以降を見据えた恒久対応が必要。
- Compose UI アプリと View UI アプリ: window bounds / lifecycle の問題なので UI toolkit に関係なく対象。Compose では `rememberSaveable` なども含めて確認する。

### 対応と検証

<a id="テスト観点test-considerations"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 36。
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較。
- `sw >= 600dp` と `sw < 600dp` の比較。
- portrait / landscape / reverse / sensor / user orientation 指定。
- `setRequestedOrientation()` 呼び出し後の挙動。
- `getRequestedOrientation()` の戻り値。
- `resizeableActivity=false` 指定あり / なし。
- `minAspectRatio` / `maxAspectRatio` 指定あり / なし。
- full-screen と multi-window。
- split screen と desktop windowing。
- device rotation。
- Activity recreation 回数。
- `onSaveInstanceState` / ViewModel / SavedStateHandle / Compose `rememberSaveable` などの state preservation。
- stretched layout。
- off-screen animation / component。
- fixed-size container / absolute-position UI。
- navigation state / form input / scroll position / media playback state の保持。
- Activity-level opt-out と Application-level opt-out。
- game app category。
- user aspect ratio settings。
- visual regression / screenshot testing。

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- 固定方向を前提にせず、window boundsとsize classに応じてlayoutを切り替える。
- fixed aspect ratio の canvas / media / preview 領域は、content aspect ratio と container aspect ratio を分離し、余白や crop policy を明示する。
- absolute position / off-screen animation は window bounds 依存で再計算し、tablet / foldable / desktop windowing の screenshot regression を追加する。
- Activity recreation を前提に、navigation state、form input、scroll position、media playback state を `onSaveInstanceState`、ViewModel、SavedStateHandle、Compose `rememberSaveable` 等で保持する。
- 一時的に移行期間が必要な activity だけ `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を検討する。ただし API 37 以降を見据えて恒久対応を並行する。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

検証対象 statement:

```text
Ignoring orientation, resizability, and aspect ratio restrictions might impact your app's UI on some devices, especially elements that were designed for small layouts locked in portrait orientation.
```

```text
issues like stretched layouts and off-screen animations and components.
```

```text
Any assumptions about aspect ratio or orientation can cause visual issues with your app.
```

```text
Allowing device rotation results in more activity re-creation, which can result in losing user state if not properly preserved.
```

<a id="最新本文との差分documentation-drift"></a>

##### 最新本文との差分

調査開始時に公式 URL の `#common-breaking` セクションを再確認した。ユーザー提示の Original statements / Applicability details と、確認時点の公式本文に実質差分はなかった。

<a id="解釈interpretation"></a>

##### 解釈

この節は `Adaptive layouts` の低レベル実装そのものではなく、`Ignore orientation, resizability, and aspect ratio restrictions` の結果として発生し得る UI / lifecycle risk を説明している。AOSP evidence では「制約が無視される platform gate」と「configuration change / relaunch 経路」を確認し、stretched layout や state loss はアプリ実装リスクとして分離する。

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
- `core/java/android/app/ActivityThread.java`
- `core/api/current.txt`
- `core/api/test-current.txt`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15の基準動作 | Android 16の調査対象動作 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` | Change ID 357141415、`@EnabledAfter(VANILLA_ICE_CREAM)` が存在 | 同じ | targetSdkVersion 36 gate と compat override の根拠 |
| `DisplayContent#getIgnoreOrientationRequest()` | large screen default ignore分岐なし | `mHasSetIgnoreOrientationRequest`がfalseかつflag enabledの場合、`isLargeScreen()`ならtrue | Android 16でlarge screenが既定で画面の向きの要求を無視する差分 |
| `DisplayContent#isLargeScreen()` / `WindowManager.LARGE_SCREEN_SMALLEST_SCREEN_WIDTH_DP` | threshold は 600 | threshold は 600 | `sw >= 600dp` 判定 |
| `ActivityRecord#isUniversalResizeable()` | 準備コードあり | large screen + ignore orientation + compat + opt-out + user setting を評価 | orientation / aspect ratio / resizability をまとめて無視する central gate |
| `ActivityRecord#canBeUniversalResizeable()` | `CATEGORY_GAME` を false にする | 同じ | game exception |
| `ActivityRecord#isResizeable()` | `isUniversalResizeable()` を含む | 同じ | `resizeableActivity=false` が実質無効になる経路 |
| `ActivityRecord#getOverrideOrientation()` | 制限対象となる固定方向をunspecifiedにできる | 同じ。Android 16 default large screen gateで到達しやすくなる | 固定方向が最終的な制約として採用されないこと |
| `AppCompatAspectRatioPolicy#getMinAspectRatio()` / `getMaxAspectRatio()` | あらゆるウィンドウサイズへ変更可能と判定された場合は0 | 同じ。Android 16 default large screen gateで到達しやすくなる | `minAspectRatio` / `maxAspectRatio`無効化 |
| `ActivityRecord#ensureActivityConfiguration()` / `updateReportedConfigurationAndSend()` | configuration 差分で relaunch / configuration callback を判断 | 同じ | rotation / resize / bounds change が activity recreation や config callback に接続される根拠 |
| `ActivityThread#scheduleRelaunchActivityIfPossible()` / `onConfigurationChanged()` | relaunch message と config callback を処理 | 同じ | app lifecycle / state preservation risk の platform context |
| `AppCompatResizeOverrides#allowRestrictedResizability()` | property を application / activity level で読む | 同じ | temporary opt-out |
| `WindowManager.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` | property 定義あり | property 定義あり、SDK 37 removal TODO あり | opt-out と future removal evidence |
| `AppCompatAspectRatioOverrides#userPreferenceCompatibleWithNonResizability()` | user aspect ratio code を評価 | 同じ | user aspect ratio setting exception |
| `core/api/current.txt` / `test-current.txt` | `UNIVERSAL_RESIZABLE_BY_DEFAULT` は public current ではなく test-current | 同じ | public API surface 上の新規一般 API ではなく compat/test API |

必須記入項目（Required context）:
- 入口 / 呼出元: activity launch / configuration resolution、`Activity#setRequestedOrientation()` -> `ActivityClientController#setRequestedOrientation()` -> `ActivityRecord#setRequestedOrientation()`、bounds resolution -> `AppCompatAspectRatioPolicy`、configuration update -> `ActivityRecord#ensureActivityConfiguration()` -> relaunch or config callback。
- 関連クラス・サービスの責務: WindowManager / ActivityTaskManager は activity の orientation、window bounds、resizeability、size compat、aspect ratio policy、configuration dispatch を解決する。
- Baseline behavior: Android 15 tag には compat change と一部準備コードはあるが、large screen で default ignore する `DisplayContent#getIgnoreOrientationRequest()` 差分はない。
- 調査対象の挙動: Android 16 tagではlarge screen displayが既定で画面の向きの要求を無視し、それがあらゆるウィンドウサイズへ変更可能とする判定に接続される。
- Diff kind: added behavior（large screen default ignore）、changed condition（targetSdkVersion 36 compat gate）、removed behavior（固定方向・サイズ変更不可・アスペクト比の制約が最終的に適用される挙動）、indirect risk（UI崩れ・state loss）。
- Excluded code paths: PiP aspect ratio、camera compat、test-only classes、desktop decoration rendering は、本 Behavior Change の主要 gate ではないため主根拠から除外した。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| `DisplayContent#getIgnoreOrientationRequest()`にlarge screen default分岐追加 | Added behavior | Android 16で`sw >= 600dp`が既定で画面の向きの要求を無視する根拠 | High |
| `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` は `@EnabledAfter(VANILLA_ICE_CREAM)` | Changed condition / targetSdk gate | targetSdkVersion 36 以上が必要 | High |
| `ActivityRecord#canBeUniversalResizeable()` が `ApplicationInfo.CATEGORY_GAME` を除外 | Exception | game app 例外 | High |
| `ActivityRecord#isUniversalResizeable()` が opt-out property を確認 | Exception / opt-out | temporary opt-out で従来挙動へ戻る | High |
| `AppCompatAspectRatioPolicy`があらゆるウィンドウサイズへ変更可能と判定された場合にmin/max aspect ratioを0扱い | Removed behavior | 固定アスペクト比の前提が崩れる根拠 | High |
| `ActivityRecord#getOverrideOrientation()`が制限対象となる固定方向をunspecifiedに変換 | Removed behavior | portrait locked small layout前提が崩れる根拠 | High |
| `ActivityRecord#ensureActivityConfiguration()` が configuration 差分で relaunch を判断 | Existing lifecycle behavior exposed more often | rotation / resize / bounds change 増加により state preservation risk が増える根拠 | Medium |
| stretched layout / off-screen component / state loss | App implementation risk | AOSP が直接 UI を壊すのではなく、制約無視・recreation にアプリが適応できない場合の結果 | Medium |
| `WindowManager.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` に SDK 37 removal TODO | Future scope | opt-out が一時的という公式説明と整合 | Medium |
| public `current.txt` に新規 public API なし、`test-current.txt` に compat ID | API surface | 一般 app API 追加ではなく platform behavior / compat change | High |

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式文書は、orientation / resizability / aspect ratio restrictions が無視されることで small portrait layout、stretched layout、off-screen animation / component、aspect ratio / orientation assumptions による visual issue が起き得ると説明している。
- 公式文書は、device rotation を許容することで Activity recreation が増え、状態保存が不十分な場合に user state を失う可能性があると説明している。
- 公式 compat page は `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 を、Android 16 / API 36 以上を target するアプリで default enabled と説明している。
- AOSP `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` は `@EnabledAfter(VANILLA_ICE_CREAM)`、`@Overridable`、`@TestApi`。
- AOSP `DisplayContent#getIgnoreOrientationRequest()` は Android 16 tag で large screen default ignore 分岐を持つ。
- AOSP `ActivityRecord#ensureActivityConfiguration()` は configuration 差分を評価し、必要なら `relaunchActivityLocked()` を呼ぶ。
- AOSP `AppCompatResizeOverrides` は `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` を application level、次に activity level で確認する。

<a id="observations"></a>

##### 観察

- `Common breaking changes` は低レベル API の追加・削除ではなく、上位の adaptive layout behavior による developer-facing risk の説明である。
- Android 15 tag にも compat change と一部準備コードはあるが、Android 16 tag では large screen default ignore 経路が追加されている。
- stretched layout / off-screen component は AOSP が直接生成するものではなく、アプリの layout が可変 bounds に適応できない場合の結果である。
- state loss は AOSP が直接 user state を削除するというより、relaunch / configuration change に対してアプリが state preservation を実装していない場合の結果である。

<a id="hypotheses"></a>

##### 仮説

- 固定座標 animation、画面外からの translation、固定幅 container、portrait-only navigation flow は、large screen で最も visual regression が出やすい。
- Activity recreation の増加は、`configChanges` 指定、UI toolkit、navigation architecture、state holder 実装により影響度が大きく変わる。
- OEM device config や user aspect ratio settings により、同じ Android 16 / targetSdkVersion 36 でも個別端末の表示が変わる可能性がある。

<a id="conclusions"></a>

##### 調査上の結論

- 本件は `TARGET_SDK_36_CONDITIONAL`。ただし targetSdkVersion 36 だけでなく、Android 16 以上、large screen `sw >= 600dp`、game ではないこと、temporary opt-out なし、user aspect ratio exception なしという追加条件がある。
- Android 16 へ OS アップデートしただけの targetSdkVersion 35 以下アプリに、本 Behavior Change を既定適用として説明しない。
- visual issue と state loss は、platform の制約無視・rotation / resize / recreation 増加に対して、アプリの固定前提や state preservation 不足が露出するリスクである。
- 顧客対応では、targetSdkVersion 36 化時に large screen / multi-window / desktop windowing / rotation の visual regression と state restoration を重点確認する。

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
- https://developer.android.com/about/versions/16/behavior-changes-16#common-breaking

セクション:
- Common breaking changes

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
- 公式文書、公式 compat framework changes、AOSP ChangeId、targetSdkVersion gate、large screen gate、orientation / resizability / aspect ratio 制約無視の実装経路は一致している。
- `Common breaking changes` に書かれた stretched layout、off-screen animations/components、state loss は AOSP の単一 API 変更ではなく、制約無視・rotation・resize・recreation によってアプリ側の固定前提が破綻するリスクとして整理できる。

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

[関連要約](../../../summaries/target/device-form-factors/common-breaking-changes-adaptive-layouts-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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

| シナリオ | 期待挙動 / リスク |
| --- | --- |
| Android 16 / targetSdkVersion 35 | 本 Behavior Change の既定適用対象外 |
| Android 16 / targetSdkVersion 36 / `sw >= 600dp` / opt-out なし | 制約無視。stretched layout、off-screen component、state preservation risk |
| Android 16 / targetSdkVersion 36 / `sw < 600dp` | large screen 条件を満たさないため対象外 |
| Android 16 / targetSdkVersion 36 / game app | `ApplicationInfo.CATEGORY_GAME` により対象外 |
| Android 16 / targetSdkVersion 36 / user aspect ratio setting exception | user preferenceにより、あらゆるウィンドウサイズへ変更可能とする判定から外れる |
| Android 16 / targetSdkVersion 36 / Activity or Application opt-out | Android 16 では従来の compatibility mode 側へ一時的に戻せる |
| Android 15 / targetSdkVersion 36 | Android 16 の large screen default ignore 差分はないため、同一挙動とは結論しない |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 条件 | 期待挙動 / 確認点 |
| --- | --- | --- | --- |
| Android 15 | 35 | baseline | 従来挙動 |
| Android 16 | 35 | OS update only | 本 Behavior Change の既定適用対象外 |
| Android 16 | 36 | `sw >= 600dp` / opt-out なし | 制約無視、UI stretch / state loss risk |
| Android 16 | 36 | `sw >= 600dp` / Activity opt-out | 該当 activity は一時的に従来挙動 |
| Android 16 | 36 | `sw >= 600dp` / Application opt-out | package 全体で一時的に従来挙動 |
| Android 16 | 36 | `sw < 600dp` | 対象外 |
| Android 16 | 36 | game category | 対象外 |
| Android 16 | 36 | user aspect ratio setting exception | user preferenceにより、あらゆるウィンドウサイズへ変更可能とする判定から外れる |
| Android 16 | 36 | device rotation | Activity recreation / saved state を確認 |
| Android 16 | 36 | split screen / desktop windowing | bounds change、animation、fixed-position UI を確認 |

追加テスト:
- Android 15 / targetSdkVersion 36 が検証可能な場合の比較。
- portrait / landscape / reverse / sensor / user orientation 指定。
- `setRequestedOrientation()` 呼び出し後の挙動。
- `getRequestedOrientation()` の戻り値。
- `resizeableActivity=false`、`minAspectRatio`、`maxAspectRatio` 指定あり / なし。
- `onSaveInstanceState` / ViewModel / SavedStateHandle / Compose `rememberSaveable`。
- navigation state / form input / scroll position / media playback state。
- stretched layout、off-screen animation / component、fixed-size container、absolute-position UI。
- visual regression / screenshot testing。

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

Android 16 へ OS アップデートしただけで、targetSdkVersion 35 以下のアプリにこの変更が既定適用されるとは説明しません。
targetSdkVersion 36 以上に上げると、Android 16 端末の large screen では固定 orientation、非 resizable、min/max aspect ratio、pillarboxing の前提が効かなくなり、UI が伸びる、部品や animation が画面外に出る、Activity recreation で状態を失う、といった問題が起きる可能性があります。
対象アプリは adaptive layout と state preservation を確認してください。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-16#common-breaking
- Compat framework: `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415、Android 16 / API 36 以上 target で enabled。
- AOSP files: `ActivityInfo.java`、`WindowManager.java`、`DisplayContent.java`、`ActivityRecord.java`、`AppCompatResizeOverrides.java`、`AppCompatAspectRatioPolicy.java`、`ActivityThread.java`。
- AOSP source context: `DisplayContent#getIgnoreOrientationRequest()` -> `ActivityRecord#isUniversalResizeable()` -> orientation / resizability / aspect ratio policy -> configuration update / relaunch path。
- 差分解釈: Android 16 tag で large screen default ignore 経路が追加。UI 崩れと state loss は、その結果として app assumptions が崩れるリスク。
- Gate conclusion: Android 16 以上 + targetSdkVersion 36 以上 + `sw >= 600dp` + non-game + opt-out なし + user exception なし。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](common-breaking-changes-adaptive-layouts.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
