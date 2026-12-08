

# Per-app overrides 調査レポート

## 結論と対応

virtual device ownerは管理する一部仮想デバイスでアプリの向き、縦横比、リサイズ制約を上書きできる。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium-High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- companion app streaming / virtual device projection / external display use case の有無を棚卸しする。
- `screenOrientation`、`resizeableActivity=false`、minAspectRatio / maxAspectRatio、custom display metrics assumptions を棚卸しする。
- portrait-only / phone-only layout を large screen / landscape / desktop-class bounds で確認する。

### 主な未確認・制約

- Android 15にも関連APIとフラグが存在し、実際の有効化状態は製品ビルドや所有者実装に依存する。AOSPの一般実装だけで、PC・VR・車載・Chromebook等の個別挙動を保証しない。
- 製品flag/投影UI・Windows/VR/車載/Chromebookでの実表示は未観測。References節自体は追加runtime変更を意味しない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16上、信頼されたownerが管理するselect virtual devices。 vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。

### OS更新・targetSdkVersion・Compat条件

vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- companion app streaming / virtual device projection / external display use case の有無を棚卸しする。
- `screenOrientation`、`resizeableActivity=false`、minAspectRatio / maxAspectRatio、custom display metrics assumptions を棚卸しする。
- portrait-only / phone-only layout を large screen / landscape / desktop-class bounds で確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android 15 r36にもVirtualDisplayConfigの制約無視設定と、信頼された仮想ディスプレイへ適用するDisplayManager／WindowManagerの経路がある。有効なフラグとowner設定の下では、固定方向・縦横比・リサイズ制約を無視できる。コードの存在だけで製品版の提供開始時期は確定しない。
- 比較先・旧target（35）の期待挙動: Android 16 r4／targetSdkVersion 35でも、ownerが制約無視を要求し、フラグ・trusted virtual display等の条件を満たす投影先で、固定方向などの実効policyが変わる。通常の物理画面へ無条件に適用される変更ではなく、per-appのorientation property例外もある。
- 比較先・新target（36）の期待挙動: Android 16 r4／targetSdkVersion 36でも35と同じ仮想ディスプレイ条件を使う。target36の大画面規則とは別のowner／display経路であり、target36化だけで投影や制約無視を開始しない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- Android 15にも関連APIとフラグが存在し、実際の有効化状態は製品ビルドや所有者実装に依存する。AOSPの一般実装だけで、PC・VR・車載・Chromebook等の個別挙動を保証しない。
- 製品flag/投影UI・Windows/VR/車載/Chromebookでの実表示は未観測。References節自体は追加runtime変更を意味しない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Per-app overrides](https://developer.android.com/about/versions/16/behavior-changes-all#per-app_overrides)
- 検証対象の説明: virtual device ownerは管理する一部仮想デバイスでアプリの向き、縦横比、リサイズ制約を上書きできる。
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

Android 15にも関連APIとフラグが存在し、実際の有効化状態は製品ビルドや所有者実装に依存する。AOSPの一般実装だけで、PC・VR・車載・Chromebook等の個別挙動を保証しない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

virtual device ownerは管理する一部仮想デバイスでアプリの向き、縦横比、リサイズ制約を上書きできる。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。 信頼度はMedium-High。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [Per-app overrides 調査レポートの要約](../../../summaries/all/device-form-factors/virtual-device-owner-overrides-per-app-overrides-summary.md)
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

Android 16 の Per-app overrides では、trusted / privileged virtual device owner が管理する select virtual devices 上で、app settings を override できる。代表例は、external display へ app を投影するときに orientation、aspect ratio、resizability restrictions を無視することである。

これは targetSdkVersion 36 化の影響ではなく、Android 16 上で virtual device owner projection 経路に乗った場合の条件付き影響である。local physical display の通常実行では、本件の per-app / per-display override は原則適用されない。

影響を受けやすいのは、portrait-only、固定方向、`resizeableActivity=false`、min/max aspect ratioなどに依存するアプリである。対応としては、制限指定を前提にせず、large screen / external display / arbitrary window sizeに耐えるadaptive layoutとQAが必要になる。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium-High

#### 最初に確認する対応候補

- companion app streaming / virtual device projection / external display use case の有無を棚卸しする。

- `screenOrientation`、`resizeableActivity=false`、minAspectRatio / maxAspectRatio、custom display metrics assumptions を棚卸しする。

- portrait-only / phone-only layout を large screen / landscape / desktop-class bounds で確認する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- Android 15にも関連APIとフラグが存在し、実際の有効化状態は製品ビルドや所有者実装に依存する。AOSPの一般実装だけで、PC・VR・車載・Chromebook等の個別挙動を保証しない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `OS_UPDATE_ALL_APPS`

追加条件（Additional conditions）:
- Android 16 上で app が virtual device owner 管理下の virtual device / virtual display に投影されること。
- virtual device owner が select virtual device / trusted virtual display に対して activity size restrictions ignore を有効にすること。
- appが固定方向、aspect ratio、サイズ変更可否の制約に依存している場合にUI impactが出やすい。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで適用されるか | Conditional Yes | 公式 all apps ページの項目。AOSP gate は targetSdkVersion ではなく virtual display / trusted display / aconfig flag / owner 権限。 |
| targetSdkVersion 36 以上が必要か | No | `VirtualDisplayConfig`、`DisplayManagerService`、WindowManager app-compat 経路に targetSdkVersion 36 gate は見つからない。 |
| local physical display の通常実行に影響するか | No | `DisplayWindowSettings` は display uniqueId と `Display.TYPE_VIRTUAL` に override を保存する。 |
| ordinary app が任意に override できるか | No | `CREATE_VIRTUAL_DEVICE` は `internal|role`、`ADD_TRUSTED_DISPLAY` は `signature|role`。該当 API は `@SystemApi` / `@FlaggedApi`。 |
| Compat Change ID が直接関係するか | No direct Change ID | 関連する orientation / aspect ratio / resizability compat changes はあるが、本件の virtual device owner per-display override 自体の direct toggle は確認できない。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [x] OS update / all apps on Android 16 regardless of targetSdkVersion
- [ ] targetSdkVersion >= 36 on Android 16+
- [ ] targetSdkVersion >= 36, with additional runtime conditions
- [ ] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] Unknown / needs more evidence

必要な実行時条件:
- Androidバージョン: Android 16。
- targetSdkVersion: 条件なし。35 と 36 で同じ projection 条件が適用される見込み。
- 端末・形態: virtual device owner が作成・管理する selected virtual device / trusted virtual display。remote / external display、large screen、PC、VR、car infotainment、Chromebook などが該当し得る。
- 権限・API・コンポーネント条件: `CREATE_VIRTUAL_DEVICE` を持つ virtual device owner、trusted display のための `ADD_TRUSTED_DISPLAY`、`VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(true)` 相当。
- アプリ・プロセス状態の条件: app が local physical display ではなく virtual display 上に起動・投影されていること。

Compat framework:
- Change ID: 本件の per-app / per-display override 自体を直接 toggle する Change ID は確認できない。
- Related changes:
  - `UNIVERSAL_RESIZABLE_BY_DEFAULT` / Change ID 357141415: targetSdkVersion 36+ large screen behavior。Per-app overrides とは別項目。
  - `OVERRIDE_ANY_ORIENTATION_TO_USER`、`OVERRIDE_MIN_ASPECT_RATIO`、`FORCE_RESIZE_APP` など: app-compat testing / package override 用で、本件の virtual device owner path とは分ける。
- 既定状態: N/A for direct compat change。
- テスト時の切替可否: direct compat change は確認できない。virtual display config / trusted display / product feature flag / privileged owner 実装に依存する。

Aconfig:
- `com.android.window.flags.vdm_force_app_universal_resizable_api`
- description: "Whether the API for forcing apps to be universal resizable on virtual display is available"

<a id="変更内容what-changed"></a>

#### 変更内容

##### 変更点

- `VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(boolean)`は、virtual displayがappの固定方向、aspect ratio、サイズ変更可否の制約を無視するかを指定できる。
- `DisplayManagerService` は、この request が true でも display が trusted でなければ無視する。trusted display の場合だけ WindowManager に display-level override を設定する。
- WindowManager は display uniqueId / display type に紐付けて `mIgnoreActivitySizeRestrictions` を保持する。
- AppCompat policyはそのdisplay flagを見て、eligible virtual display上のactivityからの画面の向きの要求を`SCREEN_ORIENTATION_USER`相当に扱い、aspect ratio / fullscreen override条件にも含める。
- virtual device owner API は owner UID / permission / role で制限され、ordinary app が任意に同じ override を使う前提ではない。

<a id="適用条件applicability"></a>

##### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

###### OS アップデート時の挙動

- Android 16 に OS アップデートしただけで適用されるか: Conditional Yes。
- targetSdkVersion に依存しない根拠: AOSP の該当 path は targetSdkVersion 36 gate ではなく、virtual display config、trusted display、owner permission、aconfig flag、display setting を条件にする。
- Android 15 以前での挙動: `android-15.0.0_r36` にも関連 API / flag は存在する。Android 16 公式 behavior change としての公開挙動とは分け、Android 15 device / product build では feature enablement と実機挙動を別途確認する。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

###### targetSdkVersion 36 以上での挙動

- targetSdkVersion 36 以上で適用されるか: No。targetSdkVersion 36 は本件の必要条件ではない。
- Android 16 以外で targetSdkVersion 36 にした場合の挙動: Android 15 上で targetSdkVersion 36 にしても、本件の Android 16 all apps behavior change としては扱わない。
- opt-out / temporary override の有無: `PROPERTY_COMPAT_ALLOW_ORIENTATION_OVERRIDE` など関連 app-compat property が一部 policy に影響するが、virtual device owner override の一般的・完全な app-side opt-out としては扱わない。

<a id="その他の条件other-conditions"></a>

###### その他の条件

- 端末・形態: selected virtual device / trusted virtual display / external display / large screen。
- Permission: `CREATE_VIRTUAL_DEVICE`、trusted display では `ADD_TRUSTED_DISPLAY`。
- API usage: `VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(true)`。
- Manifest attribute: `screenOrientation`、`resizeableActivity`、minAspectRatio / maxAspectRatio などが影響対象。
- Component boundary: virtual device owner / platform services / WindowManager app-compat policy の境界。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

<a id="os--targetsdkversion-matrix"></a>

##### OS・targetSdkVersionによる比較

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / local physical display | 本件の per-display projection override は原則適用されない。 |
| Android 16 / targetSdkVersion 36 / local physical display | targetSdkVersion 35 と同じ。本件だけでは local display に影響しない。 |
| Android 16 / targetSdkVersion 35 / projected by virtual device owner | selected trusted virtual display で override が有効なら、orientation / aspect ratio / resizability restrictions が無視され得る。 |
| Android 16 / targetSdkVersion 36 / projected by virtual device owner | targetSdkVersion 35 と同じ。本件の主要 gate は targetSdkVersion 36 ではない。 |
| Android 15 / targetSdkVersion 36 / same app behavior if technically comparable | 公式 Android 16 behavior としては扱わない。関連 API / flag がある build では product config / flag / 実機挙動を別途確認する。 |

<a id="owner--display-matrix"></a>

##### 所有者とディスプレイの条件別比較

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / trusted or privileged virtual device owner | `CREATE_VIRTUAL_DEVICE` / trusted display 権限と owner UID 条件を満たす場合、managed virtual display を作成・管理できる。 |
| Android 16 / ordinary app without virtual device owner privilege | 同じ override を任意に使う前提ではない。 |
| Android 16 / selected virtual device with per-app overrides enabled | orientation / aspect ratio / resizability restrictions が無視され得る。 |
| Android 16 / virtual device without overrides | 通常の display / app-compat policy に従う。 |
| Android 16 / app projected to PC display | desktop-like bounds / input modality で UI regression を確認する。 |
| Android 16 / app projected to VR device display | VR display の aspect ratio / density / input path に応じた確認が必要。 |
| Android 16 / app projected to car infotainment display | landscape / wide screen で portrait UI が崩れる可能性がある。 |
| Android 16 / app projected to Chromebook / large display | large screen / window resize / keyboard / mouse の確認が必要。 |

<a id="restriction-matrix"></a>

##### 制限の条件別比較

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / orientation restriction ignored | activityが要求した画面の向きはeligible virtual displayで`SCREEN_ORIENTATION_USER`相当に扱われ得る。 |
| Android 16 / orientation restriction respected | override disabled / non-trusted display / non-projection path では通常 policy に従う。 |
| Android 16 / aspect ratio restriction ignored | display ignore condition が fullscreen / aspect ratio override 条件になる。 |
| Android 16 / aspect ratio restriction respected | override がない display では manifest / app-compat policy に従う。 |
| Android 16 / resizability restriction ignored | `resizeableActivity=false` 前提が崩れ、large / external display に合わせて扱われ得る。 |
| Android 16 / resizability restriction respected | override がない display では通常の resizability policy に従う。 |
| Android 16 / portrait-only app projected to landscape large display | clipping、stretched layout、orientation-specific UI bug、camera preview issue を確認する。 |
| Android 16 / app with `resizeableActivity=false` | selected virtual display では unresizable 前提が無視され得る。 |
| Android 16 / app with fixed minAspectRatio / maxAspectRatio | selected virtual display では aspect ratio 制限が無視され得る。 |
| Android 16 / app already adaptive to large screens | 影響は低いが projection bounds / input / density の regression test は必要。 |
| Android 16 / app designed only for phone portrait | 高リスク。large screen / landscape / external input で要検証。 |
| Android 16 / WindowMetrics / configuration changes under projection | virtual display の bounds / density / orientation に応じた WindowMetrics / resources qualifier を前提に検証する。 |

<a id="migration-matrix"></a>

##### 移行方法の比較

| シナリオ | 期待挙動 |
| --- | --- |
| app migrates to adaptive layouts | per-display override / projection 環境でも UI regression risk が下がる。 |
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

- virtual device owner projection 経路で使われないアプリ。
- local physical display でのみ通常実行されるアプリ。
- orientation / aspect ratio / resizability restrictions に依存しないアプリ。
- large screen / arbitrary window size / keyboard / mouse に対応済みの adaptive app。

<a id="顧客向け説明customer-facing-explanation"></a>

#### 顧客向け説明

Android 16 の Per-app overrides は、Android 16 に OS アップデートしたすべての通常起動で画面制限が無視されるという意味ではありません。影響が出るのは、trusted / privileged virtual device owner が app を virtual device 上で実行し、remote / external display に投影する場合です。

その投影環境では、virtual device ownerがselect virtual devices上でapp settingsをoverrideでき、画面の向き、aspect ratio、サイズ変更可否の制約が無視される可能性があります。したがって、portrait-only、固定方向、`resizeableActivity=false`、min/max aspect ratioを前提にしたUIは、large screen / landscape / desktop-class boundsで崩れる可能性があります。

targetSdkVersion 36 へ上げたこと自体が本件の直接条件ではありません。Android 16 / targetSdkVersion 35 のままでも、projection 条件を満たせば影響し得ます。対応は manifest restriction への依存を減らし、WindowMetrics / adaptive layout / external display QA で UI を成立させることです。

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
- selected virtual device per-app override enabled / disabled。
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

- companion app streaming / virtual device projection / external display use case の有無を棚卸しする。
- `screenOrientation`、`resizeableActivity=false`、minAspectRatio / maxAspectRatio、custom display metrics assumptions を棚卸しする。
- portrait-only / phone-only layout を large screen / landscape / desktop-class bounds で確認する。
- WindowMetrics / size class / adaptive navigation / responsive layout へ移行する。
- camera / media / map / game / document / form など display size に敏感な workflow を projection 環境で手動確認する。
- SDK / libraryが固定方向や固定aspect ratioを前提にしていないか確認する。
- virtual device owner / privileged companion app と連携する場合、どの virtual display に override が有効かを仕様として確認する。

#### Evidence gaps / 注意点

- `android-15.0.0_r36` にも関連 API / flag が存在するため、AOSP tag diff だけで Android 16 新規挙動と断定しない。
- Android 16 production build での aconfig flag default、OEM / product build、virtual device owner 実装により実際の投影 behavior は差が出る可能性がある。
- Companion app streaming の正しい参照先は `https://source.android.com/docs/core/permissions/app-streaming`。参照先 path を取り違えないように注意が必要。
- PC / VR / car / Chromebook は公式文書上の例であり、AOSP framework evidence と product-specific implementation evidence は分けて扱う。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文要旨statements"></a>

##### 原文要旨

公式文書は Per-app overrides として以下を述べている。

- Android 16 / API level 36 を実行する device では、virtual device owners が自分で管理する select virtual devices 上で app settings を override できる。
- app layout を改善する例として、virtual device owner は external display へ app を投影するときに orientation、aspect ratio、resizability restrictions を無視できる。

##### 公式本文との差分確認

調査開始時点で公式 URL の該当セクションを再確認した。依頼に含まれる Original statements と公式本文の主旨は一致している。

<a id="解釈interpretation"></a>

##### 解釈

Per-app overrides は、app 自身が manifest で宣言した orientation / aspect ratio / resizability restrictions を常に守れるという前提を、virtual device owner projection 環境では置けないことを示す項目である。

ただし、この項目は「すべての Android 16 通常起動で manifest restriction が無視される」という意味ではない。AOSP 実装上は virtual display config、trusted display、WindowManager display setting、app-compat policy がつながる条件付き経路である。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="aosp-checkout-hygiene"></a>

##### AOSPチェックアウトの状態確認

- `frameworks-base` working tree: clean。
- `android-15.0.0_r36` tag: present。
- `android-16.0.0_r4` tag: present。
- Evidence は local working tree の未コミット差分ではなく、tag comparison と `android-16.0.0_r4` source を基準に確認した。

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `frameworks-base/core/java/android/hardware/display/VirtualDisplayConfig.java`
- `frameworks-base/services/core/java/com/android/server/display/DisplayManagerService.java`
- `frameworks-base/services/core/java/com/android/server/wm/DisplayWindowSettings.java`
- `frameworks-base/services/core/java/com/android/server/wm/DisplayContent.java`
- `frameworks-base/services/core/java/com/android/server/wm/AppCompatOrientationPolicy.java`
- `frameworks-base/services/core/java/com/android/server/wm/AppCompatAspectRatioOverrides.java`
- `frameworks-base/services/core/java/com/android/server/wm/AppCompatUtils.java`
- `frameworks-base/core/java/android/companion/virtual/VirtualDeviceManager.java`
- `frameworks-base/services/companion/java/com/android/server/companion/virtual/VirtualDeviceImpl.java`
- `frameworks-base/services/companion/java/com/android/server/companion/virtual/VirtualDeviceManagerService.java`
- `frameworks-base/core/res/AndroidManifest.xml`
- `frameworks-base/core/java/android/window/flags/large_screen_experiences_app_compat.aconfig`
- `frameworks-base/core/api/system-current.txt`
- `frameworks-base/services/tests/wmtests/src/com/android/server/wm/AppCompatAspectRatioOverridesTest.java`
- `frameworks-base/services/tests/wmtests/src/com/android/server/wm/SizeCompatTests.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15 の基準挙動（baseline） | Android 16 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `VirtualDisplayConfig#isIgnoreActivitySizeRestrictions()` / Builder method | `android-15.0.0_r36`にもflagged SystemApiとして存在 | `android-16.0.0_r4`でも固定方向 / aspect ratio / サイズ変更可否の制約を無視することを表すSystemApi | Per-app overridesの入口。公式文書の"ignore orientation, aspect ratio, and resizability restrictions"と一致する。 |
| `DisplayManagerService#createVirtualDisplayInternal` | trusted virtual display permission path は存在 | trusted flag がない場合は request を無視し、trusted の場合だけ WindowManager に設定 | select virtual devices / trusted display gate の実装根拠。 |
| `DisplayWindowSettings#setIgnoreActivitySizeRestrictionsOnDisplayLocked` | display override setting として存在 | display uniqueId / `Display.TYPE_VIRTUAL` に setting を保存 | app 単位ではなく display 単位の override である根拠。 |
| `DisplayContent#isDisplayIgnoreActivitySizeRestrictions()` | display setting を参照 | app-compat policy が参照する display property | local physical display と selected virtual display を分ける根拠。 |
| `AppCompatOrientationPolicy#overrideOrientationIfNeeded` | eligible displayで画面の向きの要求を`SCREEN_ORIENTATION_USER`に変換 | Android 16 targetでも同経路 | screenOrientationがvirtual display owner overrideで無視される根拠。 |
| `AppCompatAspectRatioOverrides#hasFullscreenOverride` | display ignore condition を fullscreen override 条件に含む | Android 16 target でも同経路 | aspect ratio / resizability restriction が無視される根拠。 |
| `AppCompatUtils#isDisplayIgnoreActivitySizeRestrictions` | aconfig flag + display setting gate | targetSdkVersion 36 ではなく flag / display 条件 | targetSdkVersion gate がない根拠。 |
| `VirtualDeviceManager#createVirtualDevice` | `CREATE_VIRTUAL_DEVICE` permission required | Android 16 でも system / role 前提 | ordinary app が任意に virtual device owner になれない根拠。 |
| `VirtualDeviceImpl#createVirtualDisplay` | owner UID check と owned display tracking | Android 16 でも caller owner / display ownership を検査 | virtual device owner が管理する display に限定される根拠。 |
| `AndroidManifest.xml` permissions | `CREATE_VIRTUAL_DEVICE` / `ADD_TRUSTED_DISPLAY` は public runtime permission ではない | `CREATE_VIRTUAL_DEVICE` は `internal|role`、`ADD_TRUSTED_DISPLAY` は `signature|role` | trusted / privileged owner 条件の根拠。 |

<a id="主要証跡key-evidence"></a>

##### 主要証跡

<a id="virtual-display-config"></a>

###### 仮想ディスプレイの設定

`VirtualDisplayConfig#isIgnoreActivitySizeRestrictions()`は、virtual displayがappの固定方向、aspect ratio、サイズ変更可否の制約を無視するかを返す。Builder methodは`@SystemApi` / `@FlaggedApi`で、trueにするには`DisplayManager#VIRTUAL_DISPLAY_FLAG_TRUSTED`が必要であり、そうでなければpropertyは無視される。

差分解釈:
- Android 15 tag にも同 API は存在する。Android 16 で完全新規の API surface ではなく、Android 16 公式文書で developer-facing behavior change として明示された項目と解釈する。

<a id="displaymanagerservice-trusted-display-gate"></a>

###### DisplayManagerServiceの信頼済みディスプレイ判定条件

`DisplayManagerService` は `virtualDisplayConfig.isIgnoreActivitySizeRestrictions()` が true でも、virtual display が `VIRTUAL_DISPLAY_FLAG_TRUSTED` を持たない場合は warning を出して request を無視する。trusted の場合のみ `WindowManagerInternal#setIgnoreActivitySizeRestrictionsOnDisplay(displayUniqueId, Display.TYPE_VIRTUAL, true)` を呼ぶ。

差分解釈:
- "select virtual devices" は、virtual device owner が管理するすべての display ではなく、trusted 条件と config 条件を満たした display に限定される。

<a id="windowmanager-display-level-state"></a>

###### WindowManagerのディスプレイ単位の状態

`DisplayWindowSettings`は`mIgnoreActivitySizeRestrictions`をdisplay override settingsに保存し、`DisplayContent`は作成時にこの値を読み込む。`DisplayContent#isDisplayIgnoreActivitySizeRestrictions()`は固定方向、aspect ratio、サイズ変更可否の制約を無視するdisplayかを返す。

差分解釈:
- local physical display 上の一般的な OS update behavior ではなく、display 単位の policy として適用される。

<a id="appcompat-orientation--aspect-ratio-path"></a>

###### AppCompatの画面向き・アスペクト比の処理経路

`AppCompatOrientationPolicy#overrideOrientationIfNeeded(...)`は、eligible virtual displayでactivityからの画面の向きの要求を無視し`SCREEN_ORIENTATION_USER`を返す。`AppCompatAspectRatioOverrides#hasFullscreenOverride()`はdisplay ignore conditionをfullscreen override条件に含める。`AppCompatUtils#isDisplayIgnoreActivitySizeRestrictions(...)`はaconfig flagとdisplay stateをgateにする。

差分解釈:
- `screenOrientation`、min/max aspect ratio、`resizeableActivity=false` に依存する app で UI impact が出る根拠となる。
- targetSdkVersion 36 gate は確認できない。

<a id="virtual-device-owner-privilege-and-ownership"></a>

###### 仮想デバイス所有者の特権と所有関係

`VirtualDeviceManager#createVirtualDevice` は `CREATE_VIRTUAL_DEVICE` permission を要求し、doc はこの permission が specific roles を持つ system apps にのみ利用可能と説明する。`VirtualDeviceImpl#createVirtualDisplay` は `checkCallerIsDeviceOwner()` を実行し、created display を virtual device の owned display として管理する。`AndroidManifest.xml` では `CREATE_VIRTUAL_DEVICE` が `internal|role`、`ADD_TRUSTED_DISPLAY` が `signature|role` である。

差分解釈:
- ordinary app が任意に同じ override を使う挙動ではない。

<a id="cts--unit-test-evidence"></a>

###### CTS・ユニットテストによる根拠

`AppCompatAspectRatioOverridesTest` は `FLAG_VDM_FORCE_APP_UNIVERSAL_RESIZABLE_API` を有効化した上で、display ignore activity size restrictions が true の場合に fullscreen override が true になること、false では true にならないこと、orientation override opt-out property false の場合には override されないことを検証している。

`SizeCompatTests` は `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` により activity / application level で restricted resizability opt-out が扱われることを検証している。

差分解釈:
- AOSP test は display ignore flag が app-compat aspect ratio / resizability policy に影響することを裏付ける。

<a id="compat-framework-evidence"></a>

##### 互換性フレームワークの根拠

公式 compat framework changes では、本件と隣接する以下の Change ID を確認した。

- `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415: targetSdkVersion 36+ の large screen behavior。app orientation、resizability、aspect ratio constraints を large screens で無視する。これは本件の virtual device owner projection path とは別項目。
- `OVERRIDE_ANY_ORIENTATION_TO_USER` / 310816437: disabled for all apps。package overrideによりactivityが要求した画面の向きを`SCREEN_ORIENTATION_USER`にできる。
- `OVERRIDE_MIN_ASPECT_RATIO` / 174042980: disabled for all apps。manifest minimum aspect ratio を override する gate。
- `FORCE_RESIZE_APP` / 174042936: disabled for all apps。package を resizable に force する。
- `FORCE_NON_RESIZE_APP` / 181146395: disabled for all apps。

本件の `VirtualDisplayConfig#setIgnoreActivitySizeRestrictions` / virtual device owner per-display override 自体を直接 toggle する compat Change ID は確認できない。

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式文書は Per-app overrides を Android 16 all apps / Device form factors の項目として掲載している。
- 公式文書は Android 16 / API level 36 で virtual device owner が select virtual devices 上の app settings を override できると述べる。
- 公式文書は例として、external display projection 時に orientation、aspect ratio、resizability restrictions を無視できると述べる。
- AOSPでは`VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(boolean)`が固定方向、aspect ratio、サイズ変更可否の制約を無視することを表す。
- AOSP ではこの request は trusted virtual display でない場合に無視される。
- AOSP では display uniqueId / type に紐付く WindowManager setting として `mIgnoreActivitySizeRestrictions` が保存される。
- AOSP では AppCompat orientation / aspect ratio policy がこの display setting を参照する。
- AOSP では `CREATE_VIRTUAL_DEVICE` が `internal|role`、`ADD_TRUSTED_DISPLAY` が `signature|role`。
- targetSdkVersion 36 gate は本件の主要 code path から確認できない。

<a id="observations"></a>

##### 観察

- "Per-app overrides" という公式見出しだが、AOSP 実装の中心は app package 単位だけではなく display-level setting である。影響は selected virtual device / display に限定される。
- 関連 API / flag は Android 15 tag にも存在するため、strict diff では完全新規追加ではない。
- Android 16 behavior change として顧客に説明すべき点は、projection 環境では app-declared restrictions を維持できない可能性があること。
- targetSdkVersion 36+ の `UNIVERSAL_RESIZABLE_BY_DEFAULT` は似た説明になるが、large screen targetSdk change であり、本件とは gate が異なる。

<a id="hypotheses"></a>

##### 仮説

- Android 16 production / OEM / companion app streaming implementationでこのoverrideが有効になると、従来はletterbox / 固定方向 / 固定aspect ratioで守られていたphone UIが、external display上で広いboundsに展開される可能性がある。
- PC、VR、car infotainment、Chromebook などの投影先では、display density、input modality、window bounds の違いにより UI regression が製品ごとに異なる可能性がある。
- app compatibility property による一部 opt-out は存在するが、virtual device owner projection に対する包括的な app-side 回避策としては扱えない。

<a id="conclusions"></a>

##### 調査上の結論

- Primary classification は `OS_UPDATE_ALL_APPS`。ただし runtime condition として Android 16、trusted / privileged virtual device owner、selected trusted virtual display、override enabled が必要。
- targetSdkVersion 36 化の影響として説明してはいけない。Android 16 / targetSdkVersion 35 でも projection 条件を満たせば影響し得る。
- local physical display の通常実行影響として説明してはいけない。
- 顧客向けには、app-declared orientation / aspect ratio / resizability restrictions に依存せず、adaptive layout / WindowMetrics / large screen QA で対応する必要があると説明する。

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
- https://developer.android.com/about/versions/16/behavior-changes-all#per-app_overrides

Page:
- Behavior changes: all apps

カテゴリ:
- Device form factors

Parent section:
- Virtual device owner overrides

セクション:
- Per-app overrides

Related section:
- https://developer.android.com/about/versions/16/behavior-changes-all#virtual-device-owner-overrides

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-06

<a id="信頼度confidence"></a>

##### 信頼度

- Medium-High

理由:
- 公式文書が Android 16 all apps ページで Per-app overrides を明記している。
- AOSP `android-16.0.0_r4` で `VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(boolean)`、trusted virtual display gate、WindowManager display setting、orientation / aspect ratio / resizability override 経路、virtual device owner 権限制御を確認した。
- targetSdkVersion 36 gate が該当 code path にないことを確認した。
- ただし関連 API / aconfig flag は `android-15.0.0_r36` にも存在するため、From/To tag 差分だけで「Android 16 で完全新規追加」とは言えない。Android 16 公式 behavior change としての developer-facing impact は確認できるが、Android 15 build での feature enablement は別途 product config / 実機確認が必要。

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

[関連要約](../../../summaries/all/device-form-factors/virtual-device-owner-overrides-per-app-overrides-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change:
- Per-app overrides

Parent:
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
| Android 16 / targetSdkVersion 35 / local physical display | 本件の per-display projection override は原則影響なし。 |
| Android 16 / targetSdkVersion 36 / local physical display | targetSdkVersion 35 と同じ。 |
| Android 16 / targetSdkVersion 35 / projected by virtual device owner | selected trusted virtual display で override 有効なら制限が無視され得る。 |
| Android 16 / targetSdkVersion 36 / projected by virtual device owner | targetSdkVersion 35 と同じ。本件は targetSdkVersion 36 固有ではない。 |
| Android 16 / trusted or privileged virtual device owner | selected trusted virtual display に override を適用可能。 |
| Android 16 / ordinary app without virtual device owner privilege | 同じ override を任意には使えない。 |
| Android 16 / selected virtual device with per-app overrides enabled | orientation / aspect ratio / resizability restrictions が無視され得る。 |
| Android 16 / virtual device without overrides | 通常 policy に従う。 |
| Android 16 / orientation restriction ignored | 固定方向の前提が崩れる可能性あり。 |
| Android 16 / aspect ratio restriction ignored | min/max aspect ratio 前提が崩れる可能性あり。 |
| Android 16 / resizability restriction ignored | `resizeableActivity=false` 前提が崩れる可能性あり。 |
| Android 15 / targetSdkVersion 36 | Android 16 公式 behavior change としては扱わず、比較用 baseline。 |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 OS / 実行条件 | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 15 / local display | 35 | baseline。 |
| Android 16 / local display | 35 | 本件の per-display projection override は原則なし。 |
| Android 16 / local display | 36 | targetSdkVersion 35 と同じ。 |
| Android 16 / virtual device owner projection | 35 | selected trusted virtual display で override 有効なら制限が無視され得る。 |
| Android 16 / virtual device owner projection | 36 | targetSdkVersion 35 と同じ。 |

追加テスト:

| 観点 | 確認内容 |
| --- | --- |
| owner condition | trusted / privileged virtual device owner の有無。 |
| display condition | selected virtual display override enabled / disabled。 |
| manifest restrictions | `screenOrientation`、`resizeableActivity=true/false`、min/max aspect ratio。 |
| projection target | PC、VR、car infotainment、Chromebook、large display。 |
| UI | portrait-only activity を landscape / large display に投影。 |
| metrics | WindowMetrics / Configuration / DisplayInfo / resources qualifier の変化。 |
| workflows | camera preview、media playback、map、game、form、document editing。 |
| regression | clipping、letterboxing、stretching、pillarboxing、touch target、input modality。 |

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

この変更は、Android 16 へ OS アップデートしたすべての通常起動で画面制限が無視されるという意味ではありません。影響が出るのは、trusted / privileged virtual device owner が app を virtual device 上で実行し、remote / external display に投影する場合です。

その投影環境では、virtual device owner が select virtual devices 上で app settings を override できるため、orientation、aspect ratio、resizability restrictions が無視される可能性があります。targetSdkVersion 36 へ上げたこと自体が直接条件ではありません。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-all#per-app_overrides
- Parent documentation: https://developer.android.com/about/versions/16/behavior-changes-all#virtual-device-owner-overrides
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
  - `frameworks-base/services/companion/java/com/android/server/companion/virtual/VirtualDeviceManagerService.java`
  - `frameworks-base/core/res/AndroidManifest.xml`
  - `frameworks-base/core/java/android/window/flags/large_screen_experiences_app_compat.aconfig`
- AOSP source context:
  - virtual display config が activity size restrictions ignore を表す。
  - DisplayManagerService が trusted display の場合だけ WindowManager に設定を伝える。
  - WindowManager が display setting として保持し、orientation / aspect ratio / resizability policy で参照する。
  - virtual device owner API は owner UID / internal-role permission / trusted display permission で制限される。
- 差分解釈:
  - 関連 API / flag は Android 15 tag にも存在するため、完全新規 API とは扱わない。
  - Android 16 公式 all apps behavior change として、projection 環境の app setting override impact を説明する。
- Gate conclusion:
  - Android 16、trusted / privileged virtual device owner、selected trusted virtual display、override enabled が主 gate。targetSdkVersion 36 は主 gate ではない。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](virtual-device-owner-overrides-per-app-overrides.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
