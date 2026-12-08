<a id="virtual-device-owner-overrides-調査レポート"></a>

# 仮想デバイス所有者による設定の上書き 調査レポート

## 結論と対応

信頼・権限を持つvirtual device ownerが端末上のアプリを外部表示へ投影し設定を上書きできる。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium-High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- app が companion app streaming / virtual device projection / external display use case に入るか棚卸しする。
- `screenOrientation`、`resizeableActivity=false`、min/max aspect ratio、custom display metrics assumptions を棚卸しする。
- portrait-only / phone-only layout を large screen / landscape / desktop-class bounds で確認する。

### 主な未確認・制約

- 当初調査ではAOSPのframework・servicesを中心に確認しており、製品ビルドのフラグ既定値やPixel・OEMの投影UIまでは確定していない。Android 15にも関連APIがあるため、コードの存在だけで導入時点を断定しない。
- 製品flag/投影UI・Windows/VR/車載/Chromebookでの実表示は未観測。References節自体は追加runtime変更を意味しない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16上のowner管理仮想デバイス。target36専用とは書かれていない。 vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。

### OS更新・targetSdkVersion・Compat条件

vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- app が companion app streaming / virtual device projection / external display use case に入るか棚卸しする。
- `screenOrientation`、`resizeableActivity=false`、min/max aspect ratio、custom display metrics assumptions を棚卸しする。
- portrait-only / phone-only layout を large screen / landscape / desktop-class bounds で確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android 15 r36にもVirtualDisplayConfigの制約無視設定と、信頼された仮想ディスプレイへ適用するDisplayManager／WindowManagerの経路がある。有効なフラグとowner設定の下では、固定方向・縦横比・リサイズ制約を無視できる。コードの存在だけで製品版の提供開始時期は確定しない。
- 比較先・旧target（35）の期待挙動: Android 16 r4／targetSdkVersion 35でも、ownerが制約無視を要求し、フラグ・trusted virtual display等の条件を満たす投影先で、固定方向などの実効policyが変わる。通常の物理画面へ無条件に適用される変更ではなく、per-appのorientation property例外もある。
- 比較先・新target（36）の期待挙動: Android 16 r4／targetSdkVersion 36でも35と同じ仮想ディスプレイ条件を使う。target36の大画面規則とは別のowner／display経路であり、target36化だけで投影や制約無視を開始しない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 当初調査ではAOSPのframework・servicesを中心に確認しており、製品ビルドのフラグ既定値やPixel・OEMの投影UIまでは確定していない。Android 15にも関連APIがあるため、コードの存在だけで導入時点を断定しない。
- 製品flag/投影UI・Windows/VR/車載/Chromebookでの実表示は未観測。References節自体は追加runtime変更を意味しない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Virtual device owner overrides](https://developer.android.com/about/versions/16/behavior-changes-all#virtual-device-owner-overrides)
- 検証対象の説明: 信頼・権限を持つvirtual device ownerが端末上のアプリを外部表示へ投影し設定を上書きできる。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/android/hardware/display/VirtualDisplayConfig.java` — `isIgnoreActivitySizeRestrictions|setIgnoreActivitySizeRestrictions|VIRTUAL_DISPLAY_FLAG_TRUSTED`。privileged/flagged owner APIとtrusted display条件。
- `platform/frameworks/base` / `services/core/java/com/android/server/display/DisplayManagerService.java` — `virtualDisplayConfig.isIgnoreActivitySizeRestrictions|setIgnoreActivitySizeRestrictionsOnDisplay`。信頼されるvirtual displayへだけsize制約無視を設定。
- `platform/frameworks/base` / `services/core/java/com/android/server/wm/AppCompatUtils.java` — `isDisplayIgnoreActivitySizeRestrictions|isChangeEnabled`。display override下ではper-app compat overridesをバイパス。
- `platform/frameworks/base` / `services/core/java/com/android/server/wm/AppCompatOrientationPolicy.java` — `shouldIgnoreActivitySizeRestrictionsForDisplay|SCREEN_ORIENTATION_USER`。投影先のorientation overrideを実行する。
- `platform/frameworks/base` / `services/core/java/com/android/server/wm/AppCompatAspectRatioOverrides.java` — `shouldIgnoreActivitySizeRestrictionsForDisplay|hasFullscreenOverride`。orientation property例外、aspect/fullscreen経路との接続。

### 差分解釈

基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。

比較元で確認した挙動: Android 15 r36にもVirtualDisplayConfigの制約無視設定と、信頼された仮想ディスプレイへ適用するDisplayManager／WindowManagerの経路がある。有効なフラグとowner設定の下では、固定方向・縦横比・リサイズ制約を無視できる。コードの存在だけで製品版の提供開始時期は確定しない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

当初調査ではAOSPのframework・servicesを中心に確認しており、製品ビルドのフラグ既定値やPixel・OEMの投影UIまでは確定していない。Android 15にも関連APIがあるため、コードの存在だけで導入時点を断定しない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

信頼・権限を持つvirtual device ownerが端末上のアプリを外部表示へ投影し設定を上書きできる。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。 信頼度はMedium-High。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [仮想デバイス所有者による設定の上書き 調査レポートの要約](../../../summaries/all/device-form-factors/virtual-device-owner-overrides-summary.md)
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
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/java/android/hardware/display/VirtualDisplayConfig.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- services/core/java/com/android/server/display/DisplayManagerService.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- services/core/java/com/android/server/wm/AppCompatUtils.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- services/core/java/com/android/server/wm/AppCompatOrientationPolicy.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- services/core/java/com/android/server/wm/AppCompatAspectRatioOverrides.java
```

## 所有者の判断

最終優先度:
- Critical / High / Medium / Low

顧客通知要否（Customer Communication）:
- Required / Recommended / Not required

Release readiness 判断:
- Blocker / Non-blocker / Needs more testing / N/A

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: Medium-High → Medium-High。
- 今回の差分解釈: 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 では、trusted / privileged virtual device owner が管理する select virtual device 上でアプリを実行し、PC、VR device、car infotainment、Chromebook などの remote / external display に投影する場合に、アプリの orientation、aspect ratio、resizability 制限を virtual device owner 側で無視できる。

この変更は targetSdkVersion 36 化の影響ではなく、Android 16 OS 上で virtual device owner projection 経路に乗る場合の条件付き影響である。通常の phone local display 実行では、本件の override は適用されない。

影響が出るのは、portrait-only、固定方向、`resizeableActivity=false`、min/max aspect ratioなどに依存し、large screen / external display / landscape windowに適応していないアプリである。顧客向けには「OS更新だけ」「targetSdkVersion 36化」「virtual device owner projection時だけ」「large screen UI impact」を分けて説明する必要がある。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium-High

#### 最初に確認する対応候補

- app が companion app streaming / virtual device projection / external display use case に入るか棚卸しする。

- `screenOrientation`、`resizeableActivity=false`、min/max aspect ratio、custom display metrics assumptions を棚卸しする。

- portrait-only / phone-only layout を large screen / landscape / desktop-class bounds で確認する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 当初調査ではAOSPのframework・servicesを中心に確認しており、製品ビルドのフラグ既定値やPixel・OEMの投影UIまでは確定していない。Android 15にも関連APIがあるため、コードの存在だけで導入時点を断定しない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `OS_UPDATE_ALL_APPS`

追加条件（Additional conditions）:
- Android 16 上で、trusted / privileged virtual device owner が作成・管理する virtual device / trusted virtual display にアプリが投影されること。
- virtual display が `VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(true)` 相当の設定で作成され、かつ trusted display であること。
- 影響は local physical display の通常実行ではなく、virtual device owner による projection / external display / large screen 実行に限定される。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで適用されるか | Conditional Yes | 公式 all apps ページの変更。AOSP では virtual display / trusted display / aconfig flag を条件にし、targetSdkVersion 36 gate は見つからない。 |
| targetSdkVersion 36 以上が必要か | No | `VirtualDisplayConfig`、`DisplayManagerService`、WindowManager app-compat 経路に targetSdkVersion 36 条件は見つからない。 |
| local phone display の通常実行に影響するか | No | override は display uniqueId / `Display.TYPE_VIRTUAL` に対する `DisplayWindowSettings` として設定される。 |
| ordinary app が任意に同じ override を使えるか | No | `CREATE_VIRTUAL_DEVICE` は `internal|role`、`ADD_TRUSTED_DISPLAY` は `signature|role`。API は `@SystemApi` / `@FlaggedApi`。 |
| Compat Change ID が関係するか | Indirect only | 公式 compat framework には関連する orientation / aspect ratio Change ID があるが、本件の virtual display owner override 自体を直接 toggle する Change ID は確認できない。 |

<a id="適用条件applicability"></a>

#### 適用条件

<a id="適用される条件applies-when"></a>

##### 適用される条件

- Androidバージョン: Android 16。
- Page type: all apps。
- targetSdkVersion: 35 / 36 の差は本件の主要 gate ではない。
- Device / display condition: app が virtual device owner 管理下の virtual display / remote display に projected される。
- Owner condition: caller が virtual device owner であり、通常アプリではない。
- Display condition: select virtual device / virtual display に `ignoreActivitySizeRestrictions` が有効化され、trusted display 条件を満たす。
- UI condition: app が orientation / aspect ratio / resizability restrictions に依存している場合、large screen / external display 上で layout impact が出やすい。

<a id="適用されないまたは低リスクの条件non-impact--lower-impact"></a>

##### 適用されない、または低リスクの条件

- local physical display 上で通常実行されるアプリ。
- virtual device owner projection 経路に乗らないアプリ。
- app が adaptive layout / arbitrary window size / large screen に対応済みの場合。
- virtual device owner が override を適用しない virtual device。
- ordinary app が通常の `VirtualDisplay` を使うだけで trusted virtual device owner として動作していない場合。

<a id="compat--flag--api-surface"></a>

##### 互換性設定・フラグ・API定義

- Direct compat Change ID: 本件の virtual device owner override 自体を直接 toggle する compat framework Change ID は確認できない。
- Related compat entries:
  - `UNIVERSAL_RESIZABLE_BY_DEFAULT` は targetSdkVersion 36+ の large screen behavior であり、本件とは別項目。
  - `OVERRIDE_ANY_ORIENTATION_TO_USER`、`OVERRIDE_MIN_ASPECT_RATIO` などは per-app app-compat testing / override 用で、本件の virtual display owner path と混同しない。
- Aconfig:
  - `com.android.window.flags.vdm_force_app_universal_resizable_api`
  - description: virtual display上でappをあらゆるウィンドウサイズへ変更可能な状態に強制するAPI availability。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

<a id="os--targetsdkversion-matrix"></a>

##### OS・targetSdkVersionによる比較

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / local physical display | 本件の virtual display override は原則適用されない。 |
| Android 16 / targetSdkVersion 36 / local physical display | targetSdkVersion 35 と同じ。本件だけでは local display に影響しない。 |
| Android 16 / targetSdkVersion 35 / projected by virtual device owner | selected trusted virtual display で override が有効なら、orientation / aspect ratio / resizability restrictions が無視され得る。 |
| Android 16 / targetSdkVersion 36 / projected by virtual device owner | targetSdkVersion 35 と同じ。本件の主要 gate は targetSdkVersion 36 ではない。 |
| Android 15 / targetSdkVersion 36 / same app behavior if technically comparable | 公式 Android 16 behavior としては扱わない。関連 API / flag が存在する build では別途 product config / flag / device behavior を検証する。 |

<a id="projection--owner--display-matrix"></a>

##### 投影・所有者・ディスプレイの条件別比較

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / app projected to PC display | virtual device owner が override を適用すると large / desktop-like bounds で UI 影響が出得る。 |
| Android 16 / app projected to VR device display | VR remote display の bounds / aspect ratio に合わせて制限が無視され得る。製品実装差は別途確認。 |
| Android 16 / app projected to car infotainment display | landscape / wide display で portrait-only UI が崩れる可能性がある。 |
| Android 16 / app projected to Chromebook / large display | large screen layout と arbitrary window size の検証が必要。 |
| Android 16 / trusted or privileged virtual device owner | virtual device / trusted virtual display を作成し、条件を満たせば override を適用可能。 |
| Android 16 / ordinary app without virtual device owner privilege | `CREATE_VIRTUAL_DEVICE` / `ADD_TRUSTED_DISPLAY` 権限がなく、同じ前提では利用不可。 |
| Android 16 / selected virtual device with overrides enabled | orientation / aspect ratio / resizability restriction が無視され得る。 |
| Android 16 / virtual device without overrides | app-declared restrictions は通常の display policy / app compat policy に従う。 |

<a id="restriction-matrix"></a>

##### 制限の条件別比較

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / orientation restriction ignored | `AppCompatOrientationPolicy`がeligible virtual displayでactivityからの画面の向きの要求を`SCREEN_ORIENTATION_USER`相当に扱う。 |
| Android 16 / orientation restriction respected | override disabled / non-eligible display / app opt-out 条件では通常 policy に従う。 |
| Android 16 / aspect ratio restriction ignored | display-level ignore setting が fullscreen / aspect ratio override 条件に入る。 |
| Android 16 / aspect ratio restriction respected | override がない display では manifest / app compat policy に従う。 |
| Android 16 / resizability restriction ignored | display-level ignore setting により unresizable 前提が無視され得る。 |
| Android 16 / resizability restriction respected | override がない display では通常の resizability policy に従う。 |
| Android 16 / portrait-only app projected to landscape large display | phone portrait 専用 UI の clipping、stretch、layout density / orientation bug を確認する必要がある。 |
| Android 16 / app with `resizeableActivity=false` | selected virtual display では制限が無視され得る。 |
| Android 16 / app with fixed minAspectRatio / maxAspectRatio | selected virtual display では aspect ratio 制限が無視され得る。 |
| Android 16 / app already adaptive to large screens | UI 影響は低い。WindowMetrics / configuration 変化の regression test は推奨。 |
| Android 16 / app designed only for phone portrait | 高リスク。large screen / landscape / external input で要検証。 |
| Android 16 / WindowMetrics / configuration changes under projection | virtual display bounds / density / orientation に応じた WindowMetrics / resources qualifier を前提に検証する。 |

<a id="migration-matrix"></a>

##### 移行方法の比較

| シナリオ | 期待挙動 |
| --- | --- |
| app migrates to adaptive layouts | projection / large screen / arbitrary aspect ratio の UX risk が下がる。 |
| app continues relying on orientation / aspect ratio / resizability restrictions | Android 16 projection flow で期待が破られる可能性が残る。 |

<a id="影響対象affected-apps"></a>

#### 影響対象

影響を受けやすいアプリ:

- companion app streaming / virtual device projection で利用されるアプリ。
- phone portrait 専用 UI のアプリ。
- 固定方向を前提にするアプリ。
- aspect ratio 制限を前提にするアプリ。
- `resizeableActivity=false` や resizability 制限を持つアプリ。
- large screen / external display / desktop mode / Chromebook / car display / VR display で利用され得るアプリ。
- camera / media / map / game / productivity / document editing など、window size / orientation / input modality に敏感なアプリ。
- custom layout measurement / display metrics / WindowMetrics assumptions を持つアプリ。
- multi-window / freeform / large screen adaptive 対応が不十分なアプリ。
- adaptive layout / responsive UI へ移行すべきアプリ。
- virtual device owner / privileged companion app と連携するアプリ。

低リスクまたは影響外になりやすいアプリ:

- projection flow で使われないアプリ。
- local phone display だけで通常実行されるアプリ。
- arbitrary window size / orientation / aspect ratio に対応済みの adaptive app。
- virtual device owner が override を適用しない環境だけを対象にするアプリ。

<a id="顧客向け説明customer-facing-explanation"></a>

#### 顧客向け説明

この変更は、Android 16 に OS アップデートしたすべての通常起動で即座に画面制限が無視される、という意味ではありません。影響が出るのは、trusted / privileged virtual device owner がアプリを virtual device 上で実行し、PC、VR device、car infotainment、Chromebook などの remote / external display に投影する場合です。

その projection 環境では、virtual device owner が select virtual device 上で orientation、aspect ratio、resizability の制限を無視できるため、portrait-only や fixed-size 前提の UI が large screen / landscape / arbitrary window size で表示される可能性があります。

targetSdkVersion 36 へ上げたこと自体が本件の直接条件ではありません。Android 16 / targetSdkVersion 35 のままでも、projection 条件を満たせば影響し得ます。対応としては、orientation lock や aspect ratio restriction を最終防衛線にせず、WindowMetrics / adaptive layout / large screen QA で UI を成立させる必要があります。

### 対応と検証

<a id="テスト観点test-points"></a>

#### 検証観点

必須確認:

- Android 15 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 36。
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較。
- local physical display 実行。
- virtual device owner による projection 実行。
- trusted / privileged virtual device owner の有無。
- selected virtual device override enabled / disabled。
- orientation restriction respected / ignored。
- aspect ratio restriction respected / ignored。
- resizability restriction respected / ignored。
- portrait-only activity projected to landscape display。
- `screenOrientation` manifest combinations。
- `resizeableActivity=true/false`。
- minAspectRatio / maxAspectRatio combinations。
- large display / desktop-class window / car display / VR display / Chromebook display。
- WindowMetrics / Configuration / DisplayInfo / resources qualifier changes。
- foldable / tablet / external display layout comparison。
- keyboard / mouse / touch / controller input under projection。
- camera preview / media playback / map / game / form / document workflows。
- screenshot / screen recording comparison。
- layout clipping / letterboxing / stretching / pillarboxing / touch target regression。
- graceful adaptive layout fallback。
- logs / `dumpsys activity` / `dumpsys window` / WM tracing / Perfetto trace。
- automated UI tests and manual large-screen QA。

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- app が companion app streaming / virtual device projection / external display use case に入るか棚卸しする。
- `screenOrientation`、`resizeableActivity=false`、min/max aspect ratio、custom display metrics assumptions を棚卸しする。
- portrait-only / phone-only layout を large screen / landscape / desktop-class bounds で確認する。
- WindowMetrics / size class / responsive layout / adaptive navigation へ移行する。
- camera / media / map / game / document / form など display size に敏感な workflow を projection 環境で手動確認する。
- SDK / libraryが固定方向や固定aspect ratioを前提にしていないか確認する。
- virtual device owner / privileged companion app と連携する場合、どの virtual display に override が有効か契約・仕様として確認する。

#### Evidence gaps / 注意点

- `android-15.0.0_r36` にも関連 API / flag が存在するため、AOSP tag diff だけで Android 16 新規挙動と断定しない。
- Android 16 production build での aconfig flag default、OEM / product build、virtual device owner 実装により実際の投影 behavior は差が出る可能性がある。
- PC / VR / car / Chromebook は公式文書上の例であり、AOSP framework evidence と product-specific implementation evidence は分けて扱う。
- 本調査では AOSP framework / services を中心に確認した。Pixel / OEM companion app streaming 実装の具体的 UX は別途実機確認が必要。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文要旨statements"></a>

##### 原文要旨

公式文書は以下を述べている。

- Android 16 には、virtual device owner によって display へ projected されるアプリ向けの変更が含まれる。
- virtual device owner は virtual device を作成・管理する trusted / privileged app である。
- virtual device owner は local device、たとえば phone 上にあり、virtual device 上でアプリを実行して remote device の display、たとえば personal computer、VR device、car infotainment system に投影する。
- Android 16 / API level 36 では、virtual device owner は自分が管理する select virtual devices 上で app settings を override できる。
- 例として、external display へ app を投影する際に、orientation、aspect ratio、resizability restrictions を無視できる。
- Android 16 behavior は car displays や Chromebooks など large screen form factors 上の UI、特に small portrait display 向け layout に影響し得る。
- adaptive layouts への対応を参照するよう案内している。

##### 公式本文との差分確認

調査開始時点で公式 URL の該当セクションを再確認した。依頼に含まれる Original statements / Applicability details と公式本文の主旨は一致している。

<a id="解釈interpretation"></a>

##### 解釈

この項目は、通常の app launch や local phone display の挙動変更ではない。virtual device owner が投影対象の virtual display を作成・管理し、その display に対して activity size restrictions を無視する設定を適用した場合に、アプリ側の manifest / app compatibility restrictions が projection 上で期待どおり尊重されない可能性がある、という変更である。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="aosp-checkout-hygiene"></a>

##### AOSPチェックアウトの状態確認

- `frameworks-base` working tree: clean。
- `android-15.0.0_r36` tag: present。
- `android-16.0.0_r4` tag: present。
- Evidence は local working tree の未コミット差分ではなく、tag comparison と `android-16.0.0_r4` source を基準に確認した。

<a id="source-context-reviewed"></a>

##### 確認したソース文脈

<a id="virtual-display-api--trusted-display-gate"></a>

###### 仮想ディスプレイAPIと信頼済みディスプレイの判定条件

Files / symbols:
- `frameworks-base/core/java/android/hardware/display/VirtualDisplayConfig.java`
- `VirtualDisplayConfig#isIgnoreActivitySizeRestrictions()`
- `VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(boolean)`

Relevant behavior:
- `isIgnoreActivitySizeRestrictions()`はdisplayが固定方向、aspect ratio、サイズ変更可否の制約を無視するかを返す。
- API は `@SystemApi` かつ `@FlaggedApi(com.android.window.flags.Flags.FLAG_VDM_FORCE_APP_UNIVERSAL_RESIZABLE_API)`。
- Builder method の doc は、true にするには `DisplayManager#VIRTUAL_DISPLAY_FLAG_TRUSTED` が必要で、trusted でない display では property が無視されると説明している。

差分解釈:
- この API / flag は Android 15 tag にも存在する。したがって From/To diff だけでは完全新規追加ではない。
- しかし Android 16 all apps 公式文書では、virtual device owner projection 時の app settings override として顧客向け behavior change が明示された。

<a id="displaymanagerservice-enforcement"></a>

###### DisplayManagerServiceによる制約の適用

Files / symbols:
- `frameworks-base/services/core/java/com/android/server/display/DisplayManagerService.java`
- virtual display creation path

Relevant behavior:
- `virtualDisplayConfig.isIgnoreActivitySizeRestrictions()` が true の場合、display が `VIRTUAL_DISPLAY_FLAG_TRUSTED` を持たなければ warning を出して request を無視する。
- trusted display の場合だけ `WindowManagerInternal#setIgnoreActivitySizeRestrictionsOnDisplay(displayUniqueId, Display.TYPE_VIRTUAL, true)` を呼ぶ。

差分解釈:
- override は app package ではなく display uniqueId / virtual display type に紐付く。
- 「select virtual devices」の実装上の意味は、virtual device owner が作成したすべての virtual display ではなく、該当 config と trusted 条件を満たした display だけに設定されること。

<a id="windowmanager-display-setting"></a>

###### WindowManagerのディスプレイ設定

Files / symbols:
- `frameworks-base/services/core/java/com/android/server/wm/WindowManagerInternal.java`
- `WindowManagerInternal#setIgnoreActivitySizeRestrictionsOnDisplay(...)`
- `frameworks-base/services/core/java/com/android/server/wm/WindowManagerService.java`
- `frameworks-base/services/core/java/com/android/server/wm/DisplayWindowSettings.java`
- `frameworks-base/services/core/java/com/android/server/wm/DisplayContent.java`

Relevant behavior:
- `DisplayWindowSettings#setIgnoreActivitySizeRestrictionsOnDisplayLocked(...)` は `SettingsEntry#mIgnoreActivitySizeRestrictions` を display override settings に保存する。
- `DisplayContent`は作成時に`mIgnoreActivitySizeRestrictions`を読み込み、`isDisplayIgnoreActivitySizeRestrictions()`で固定方向、aspect ratio、サイズ変更可否の制約を無視するdisplayかを返す。
- `DisplayContent` の comment は、この値が `VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions` から設定され得ると説明している。

差分解釈:
- local physical display への一般的な OS update 影響ではなく、display 単位の WindowManager policy として適用される。

<a id="orientation--aspect-ratio--resizability-override-path"></a>

###### 画面向き・アスペクト比・サイズ変更可否の上書き経路

Files / symbols:
- `frameworks-base/services/core/java/com/android/server/wm/AppCompatOrientationPolicy.java`
- `frameworks-base/services/core/java/com/android/server/wm/AppCompatAspectRatioOverrides.java`
- `frameworks-base/services/core/java/com/android/server/wm/AppCompatUtils.java`

Relevant behavior:
- `AppCompatOrientationPolicy#overrideOrientationIfNeeded(...)`はeligible virtual displayではactivityからの画面の向きの要求を無視し、`SCREEN_ORIENTATION_USER`を返す。
- `AppCompatAspectRatioOverrides#hasFullscreenOverride()` は `shouldIgnoreActivitySizeRestrictionsForDisplay()` を fullscreen override 条件に含める。
- `AppCompatUtils#isDisplayIgnoreActivitySizeRestrictions(...)` は aconfig flag と `DisplayContent#isDisplayIgnoreActivitySizeRestrictions()` の両方を gate にする。
- `AppCompatUtils#isChangeEnabled(...)` は display が restrictions を無視する場合、package-level compat change を適用しないようにしている。

差分解釈:
- official statement の「orientation, aspect ratio, resizability restrictions can be ignored」を支える主要な WM app-compat 経路である。
- targetSdkVersion 36 gate ではなく、display policy gate と aconfig flag gate が中心である。

<a id="virtual-device-owner--projection-path"></a>

###### 仮想デバイス所有者と投影の処理経路

Files / symbols:
- `frameworks-base/core/java/android/companion/virtual/VirtualDeviceManager.java`
- `VirtualDeviceManager.VirtualDevice`
- `frameworks-base/services/companion/java/com/android/server/companion/virtual/VirtualDeviceImpl.java`
- `VirtualDeviceImpl#createVirtualDisplay(...)`
- `VirtualDeviceImpl#launchPendingIntent(...)`

Relevant behavior:
- `VirtualDeviceManager.VirtualDevice` の doc は、virtual device が own virtual displays / audio / sensors などを持てること、creator が virtual display output を別 device に stream し、remote device からの input / sensor events を inject できることを説明している。
- `VirtualDeviceImpl#createVirtualDisplay(...)` は `checkCallerIsDeviceOwner()` を通した caller だけが実行でき、作成した display を `mVirtualDisplays` に登録する。
- `launchPendingIntent(displayId, ...)` は display がこの virtual device に属することを検査し、activity intent の場合は `ActivityOptions#setLaunchDisplayId` 経由で virtual display に起動する。
- `checkCallerIsDeviceOwner()` は calling UID が owner UID と一致しなければ `SecurityException` を投げる。

差分解釈:
- 「virtual device owner が app を virtual device 上で実行し、remote display に project する」という公式説明と整合する。
- ordinary app が任意の display に同じ override を適用できるわけではない。

<a id="permission--privilege-evidence"></a>

###### 権限・特権の根拠

Files / symbols:
- `frameworks-base/core/res/AndroidManifest.xml`
- `android.permission.CREATE_VIRTUAL_DEVICE`
- `android.permission.ADD_TRUSTED_DISPLAY`

Relevant behavior:
- `CREATE_VIRTUAL_DEVICE` は `internal|role`。
- `ADD_TRUSTED_DISPLAY` は `signature|role`。
- `VirtualDeviceManager.VirtualDevice` constructor は `@RequiresPermission(android.Manifest.permission.CREATE_VIRTUAL_DEVICE)`。
- trusted display を作成するには `ADD_TRUSTED_DISPLAY` が関係する。

差分解釈:
- 公式の "trusted or privileged app" という virtual device owner 定義を裏付ける。
- third-party ordinary app が Play 配布だけでこの override を自由に使う前提は置けない。

<a id="app-compatibility-properties"></a>

###### アプリ互換性のプロパティ

Files / symbols:
- `frameworks-base/core/java/android/view/WindowManager.java`
- `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY`

Relevant behavior:
- Android 16 / API level 36以降の「画面の向きの要求を無視するdisplay設定」上で、package / activityが固定方向、min/max aspect ratio、サイズ変更不可を宣言・要求できるかに関係するpropertyがある。

差分解釈:
- これは virtual device owner override そのものではなく、large screen / app compatibility override ecosystem の一部である。
- 顧客説明では、本件の virtual projection 条件と targetSdkVersion 36+ large screen changes を混同しない。

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式文書は Android 16 all apps ページの Device form factors に本項目を掲載している。
- 公式文書は virtual device owner を trusted / privileged app と説明している。
- 公式文書は Android 16 / API level 36 で virtual device owner が select virtual devices 上の app settings を override できると述べている。
- AOSPには`VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(boolean)`があり、固定方向、aspect ratio、サイズ変更可否の制約を無視するdisplay propertyとして定義されている。
- AOSP ではこの property は `@SystemApi` / `@FlaggedApi` であり、trusted display 条件を満たさない場合は DisplayManagerService が request を無視する。
- AOSP では `CREATE_VIRTUAL_DEVICE` が `internal|role`、`ADD_TRUSTED_DISPLAY` が `signature|role`。
- WindowManager は display setting として `mIgnoreActivitySizeRestrictions` を保持し、AppCompat policy が orientation / aspect ratio / resizability restriction を無視する判定に使う。
- targetSdkVersion 36 gate は本件の主要 code path から確認できない。

<a id="observations"></a>

##### 観察

- 影響範囲は「all apps」ではあるが、すべての通常起動アプリに常時適用されるわけではない。virtual device owner projection という強い条件がある。
- `android-15.0.0_r36` でも関連 API / flag は存在するため、From/To diff だけで単純な新規実装とは言い切れない。
- Android 16 公式文書は、Android 16 上の app projection behavior と developer-facing UI impact を behavior change として扱っている。
- large screen / external display で portrait-only UI、fixed aspect ratio UI、unresizable UI が露出しやすくなる。

<a id="hypotheses"></a>

##### 仮説

- Android 16 production builds では、virtual device owner / companion app streaming / OEM privileged projection flows がこの API を使うことで、従来 letterbox / restricted bounds だった一部アプリが external display 上でより大きい window / landscape / arbitrary aspect ratio として起動される可能性がある。
- PC、VR、car infotainment、Chromebook などの product-specific projection implementation は AOSP framework と OEM / privileged app 実装の組み合わせであり、実際の見え方は製品ごとに異なる可能性がある。
- app 側の `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` 等は一部 opt-out / compatibility control に関係し得るが、本件だけで universal な回避策とは扱えない。

<a id="conclusions"></a>

##### 調査上の結論

- Primary classification は `OS_UPDATE_ALL_APPS`。ただし runtime condition として virtual device owner projection / selected trusted virtual display / override enabled が必要。
- targetSdkVersion 36 化の影響として説明してはいけない。Android 16 / targetSdkVersion 35 でも projection 条件を満たせば同様に影響し得る。
- local physical display の通常実行影響として説明してはいけない。
- 顧客向けには、projection / companion app streaming / external display / large screen / car / Chromebook / VR で使われるアプリに対し、orientation、aspect ratio、resizability 制限へ依存しない adaptive layout 対応を推奨する。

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

以前のtargetSdkVersion:
- 35

対象targetSdkVersion:
- 36

<a id="behavior-change-文書behavior-change-source"></a>

##### Behavior Change 文書

文書:
- https://developer.android.com/about/versions/16/behavior-changes-all#virtual-device-owner-overrides

Page:
- Behavior changes: all apps

カテゴリ:
- Device form factors

セクション:
- Virtual device owner overrides

Subsections:
- Per-app overrides
- Common breaking changes
- References

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-05

<a id="信頼度confidence"></a>

##### 信頼度

- Medium-High

理由:
- 公式文書が all apps ページで Android 16 の変更として明記している。
- AOSP `android-16.0.0_r4` で virtual display config、trusted display gate、WindowManager display setting、orientation / aspect ratio / resizability override 経路を確認した。
- targetSdkVersion 36 gate が該当経路にないことを確認した。
- ただし `VirtualDisplayConfig#setIgnoreActivitySizeRestrictions()` と aconfig flag は `android-15.0.0_r36` 側にも存在するため、From/To tag 差分だけで「Android 16 で完全新規追加」とは言えない。公式 Android 16 behavior change としての顧客影響は確認できるが、Android 15 tag 内の feature-flagged / product-enabled 状態は別途実機・build config 確認が必要。

### 所有者の判断

<a id="human-decision-placeholder"></a>


最終優先度:
- Critical / High / Medium / Low

顧客通知要否（Customer Communication）:
- Required / Recommended / Not required

Release readiness 判断:
- Blocker / Non-blocker / Needs more testing / N/A

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。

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

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/all/device-form-factors/virtual-device-owner-overrides-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change:
- Virtual device owner overrides

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

注記:

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 影響 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / local physical display | 本件の projection override は原則影響なし。 |
| Android 16 / targetSdkVersion 36 / local physical display | targetSdkVersion 35 と同じ。 |
| Android 16 / targetSdkVersion 35 / projected by virtual device owner | override 有効なら orientation / aspect ratio / resizability 制限が無視され得る。 |
| Android 16 / targetSdkVersion 36 / projected by virtual device owner | targetSdkVersion 35 と同じ。本件は targetSdkVersion 36 固有ではない。 |
| Android 16 / trusted or privileged virtual device owner | selected trusted virtual display に override を適用可能。 |
| Android 16 / ordinary app without virtual device owner privilege | 同じ override を任意には使えない。 |
| Android 16 / orientation restriction ignored | 固定方向の前提が崩れる可能性あり。 |
| Android 16 / aspect ratio restriction ignored | min/max aspect ratio 前提が崩れる可能性あり。 |
| Android 16 / resizability restriction ignored | `resizeableActivity=false` 前提が崩れる可能性あり。 |
| Android 15 / targetSdkVersion 36 | Android 16 公式 behavior change としては扱わず、比較用 baseline。 |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 OS / 実行条件 | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 15 / local display | 35 | baseline。 |
| Android 16 / local display | 35 | 本件の projection override は原則なし。 |
| Android 16 / local display | 36 | targetSdkVersion 35 と同じ。 |
| Android 16 / virtual device owner projection | 35 | override 有効なら制限が無視され得る。 |
| Android 16 / virtual device owner projection | 36 | targetSdkVersion 35 と同じ。 |

追加テスト:

| 観点 | 確認内容 |
| --- | --- |
| owner condition | trusted / privileged virtual device owner の有無。 |
| display condition | selected virtual display override enabled / disabled。 |
| manifest restrictions | `screenOrientation`、`resizeableActivity=true/false`、min/max aspect ratio。 |
| UI | portrait-only activity を landscape / large display に投影。 |
| metrics | WindowMetrics / Configuration / DisplayInfo / resources qualifier の変化。 |
| workflows | camera preview、media playback、map、game、form、document editing。 |
| regression | clipping、letterboxing、stretching、pillarboxing、touch target、input modality。 |

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-all#virtual-device-owner-overrides
- Official compat framework reference: https://developer.android.com/about/versions/16/reference/compat-framework-changes
- AOSP files:
  - `frameworks-base/core/java/android/hardware/display/VirtualDisplayConfig.java`
  - `frameworks-base/services/core/java/com/android/server/display/DisplayManagerService.java`
  - `frameworks-base/services/core/java/com/android/server/wm/DisplayWindowSettings.java`
  - `frameworks-base/services/core/java/com/android/server/wm/DisplayContent.java`
  - `frameworks-base/services/core/java/com/android/server/wm/AppCompatOrientationPolicy.java`
  - `frameworks-base/services/core/java/com/android/server/wm/AppCompatAspectRatioOverrides.java`
  - `frameworks-base/services/core/java/com/android/server/wm/AppCompatUtils.java`
  - `frameworks-base/core/java/android/companion/virtual/VirtualDeviceManager.java`
  - `frameworks-base/services/companion/java/com/android/server/companion/virtual/VirtualDeviceImpl.java`
  - `frameworks-base/core/res/AndroidManifest.xml`
- AOSP source context:
  - virtual display config が activity size restrictions ignore を表す。
  - DisplayManagerService が trusted display の場合だけ WindowManager に設定を伝える。
  - WindowManager が display setting として保持し、orientation / aspect ratio / resizability policy で参照する。
  - virtual device owner API は owner UID / internal-role permission / trusted display permission で制限される。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](virtual-device-owner-overrides.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
