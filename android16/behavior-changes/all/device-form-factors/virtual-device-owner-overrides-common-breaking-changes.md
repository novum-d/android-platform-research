

# Common breaking changes 調査レポート

## 結論と対応

縦長小画面を前提にしたレイアウトは車載・Chromebook等への投影で崩れる可能性がある。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium-High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- `screenOrientation`、`resizeableActivity=false`、min/max aspect ratio を UI correctness の主な防御策として扱わない。
- Window size class、`WindowMetrics`、resource qualifiers、responsive/adaptive layout で large screen / external display に対応する。
- camera preview / media / map / game canvas は aspect ratio と letterbox / crop / fit strategy を明示的に設計する。

### 主な未確認・制約

- 関連APIとフラグはAndroid 15タグにも存在するため、タグ差分だけで完全な新規導入と断定しない。投影先ごとの有効化状態と画面・入力の挙動は、OEMや製品実装を分けて確認する必要がある。
- 製品flag/投影UI・Windows/VR/車載/Chromebookでの実表示は未観測。References節自体は追加runtime変更を意味しない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16のvirtual-device owner overrideによる表示変更。 vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。

### OS更新・targetSdkVersion・Compat条件

vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- `screenOrientation`、`resizeableActivity=false`、min/max aspect ratio を UI correctness の主な防御策として扱わない。
- Window size class、`WindowMetrics`、resource qualifiers、responsive/adaptive layout で large screen / external display に対応する。
- camera preview / media / map / game canvas は aspect ratio と letterbox / crop / fit strategy を明示的に設計する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android 15 r36にもowner指定の仮想画面でサイズ制約を無視する経路があり、縦画面・固定比率・固定サイズ前提のレイアウトは、その表示条件で崩れる可能性がある。個別アプリの崩れ・状態喪失が発生したという観測はない。
- 比較先・旧target（35）の期待挙動: Android 16 r4／targetSdkVersion 35でも、実際にowner制約無視が有効な仮想画面へ表示した場合、アプリは変更後のサイズ・方向に追随する必要がある。レイアウト崩れはアプリの実装次第であり、全アプリへ必ず発生するとはしない。
- 比較先・新target（36）の期待挙動: Android 16 r4／targetSdkVersion 36でも35と同じ投影条件で評価する。target36の値だけでowner投影時の崩れを断定せず、同じ仮想画面の大きさ・方向・設定でレイアウトと状態保持を検証する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 関連APIとフラグはAndroid 15タグにも存在するため、タグ差分だけで完全な新規導入と断定しない。投影先ごとの有効化状態と画面・入力の挙動は、OEMや製品実装を分けて確認する必要がある。
- 製品flag/投影UI・Windows/VR/車載/Chromebookでの実表示は未観測。References節自体は追加runtime変更を意味しない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Common breaking changes](https://developer.android.com/about/versions/16/behavior-changes-all#common-breaking)
- 検証対象の説明: 縦長小画面を前提にしたレイアウトは車載・Chromebook等への投影で崩れる可能性がある。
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

比較元で確認した挙動: Android 15 r36にもowner指定の仮想画面でサイズ制約を無視する経路があり、縦画面・固定比率・固定サイズ前提のレイアウトは、その表示条件で崩れる可能性がある。個別アプリの崩れ・状態喪失が発生したという観測はない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

関連APIとフラグはAndroid 15タグにも存在するため、タグ差分だけで完全な新規導入と断定しない。投影先ごとの有効化状態と画面・入力の挙動は、OEMや製品実装を分けて確認する必要がある。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

縦長小画面を前提にしたレイアウトは車載・Chromebook等への投影で崩れる可能性がある。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。 信頼度はMedium-High。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [Common breaking changes 調査レポートの要約](../../../summaries/all/device-form-factors/virtual-device-owner-overrides-common-breaking-changes-summary.md)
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

以下は repository owner / human reviewer が決める項目であり、本調査では確定しない。

- 最終優先度:
- Final severity:
- 顧客説明の優先度:
- リリース可否:
- Required app-side migration:
- Required QA scope:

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

Android 16 の `Common breaking changes` は、virtual device owner projection により、phone portrait 前提の UI が large screen / external display 上で崩れる可能性を示す項目である。親項目の `Per-app overrides` により、trusted / privileged virtual device owner は selected virtual devices 上で orientation、aspect ratio、resizability restrictions を無視できる。

この変更は targetSdkVersion 36 化の影響ではなく、Android 16 上で virtual device owner projection 経路に乗った場合の条件付き影響である。local physical phone display で通常実行される場合には、本件の override は原則適用されない。

顧客向けには、以下を混ぜずに説明する必要がある。

| 観点 | 説明 |
| --- | --- |
| Android 16 OS update | projection 条件を満たす場合、targetSdkVersion を変えなくても影響し得る。 |
| targetSdkVersion 36 化 | 本件の必要条件ではない。targetSdkVersion 35 / 36 のどちらも projection 条件で影響し得る。 |
| virtual device owner projection | trusted / privileged owner が selected virtual display に override を適用する場合だけ問題になる。 |
| local physical display | 通常の phone display 実行では本件の selected virtual display override は適用されない。 |
| large screen UI impact | car display / Chromebook / PC / VR などで small portrait layout assumptions が露出する。 |

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium-High

#### 最初に確認する対応候補

- `screenOrientation`、`resizeableActivity=false`、min/max aspect ratio を UI correctness の主な防御策として扱わない。

- Window size class、`WindowMetrics`、resource qualifiers、responsive/adaptive layout で large screen / external display に対応する。

- camera preview / media / map / game canvas は aspect ratio と letterbox / crop / fit strategy を明示的に設計する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 関連APIとフラグはAndroid 15タグにも存在するため、タグ差分だけで完全な新規導入と断定しない。投影先ごとの有効化状態と画面・入力の挙動は、OEMや製品実装を分けて確認する必要がある。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `OS_UPDATE_ALL_APPS`

追加条件（Additional conditions）:
- Android 16 上で app が virtual device owner 管理下の virtual device / virtual display に投影されること。
- trusted / privileged virtual device owner が selected virtual device / trusted virtual display に対して activity size restrictions ignore を有効にすること。
- projection 先が car display、Chromebook、PC display、VR display などの large screen / external display であること。
- app UIがsmall portrait phone display、固定方向、固定aspect ratio、`resizeableActivity=false`、letterbox / pillarboxの前提などに依存している場合にUI impactが出やすい。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで適用されるか | Conditional Yes | 公式 all apps ページの項目。AOSP gate は targetSdkVersion ではなく virtual display / trusted display / virtual device owner / aconfig flag / display settings。 |
| targetSdkVersion 36 以上が必要か | No | `VirtualDisplayConfig`、`DisplayManagerService`、WindowManager app-compat 経路に targetSdkVersion 36 gate は見つからない。 |
| local physical phone display の通常実行に影響するか | No | `DisplayWindowSettings` は display uniqueId と `Display.TYPE_VIRTUAL` に override を保存する。 |
| large screen projection では影響し得るか | Yes | 公式文書は car displays / Chromebooks など large screen UI impact を明記。AOSP は orientation / aspect ratio / resizability restriction ignore path を持つ。 |
| ordinary app が任意に同じ override を使えるか | No | `CREATE_VIRTUAL_DEVICE` は `internal|role`、`ADD_TRUSTED_DISPLAY` は `signature|role`。該当 API は `@SystemApi` / `@FlaggedApi`。 |
| Compat Change ID が直接関係するか | No direct Change ID | 関連する orientation / aspect ratio / large screen compat changes はあるが、本件の virtual device owner projection path とは別。 |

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
- 端末・形態: trusted / privileged virtual device owner が作成・管理する selected virtual device / trusted virtual display。projection 先は car display、Chromebook、PC、VR、その他 external / large display が該当し得る。
- 権限・API・コンポーネント条件: `CREATE_VIRTUAL_DEVICE` を持つ virtual device owner、trusted display のための `ADD_TRUSTED_DISPLAY`、`VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(true)` 相当。
- App UI condition: small portrait phone display前提、固定方向、aspect ratioの制約、サイズ変更可否の制約、DisplayMetrics / WindowMetricsの固定前提があること。

Compat framework:
- Change ID: 本件の Common breaking changes / virtual device owner large-screen projection impact 自体を直接 toggle する Change ID は確認できない。
- Related changes:
  - `UNIVERSAL_RESIZABLE_BY_DEFAULT` / Change ID 357141415: targetSdkVersion 36+ large screen behavior。Virtual device owner projection path とは別項目。
  - `OVERRIDE_ANY_ORIENTATION_TO_USER`、`OVERRIDE_MIN_ASPECT_RATIO`、`FORCE_RESIZE_APP` など: app-compat testing / package override 用。本件の selected virtual display owner path と混同しない。
- 既定状態: N/A for direct compat change。
- テスト時の切替可否: direct compat change は確認できない。virtual display config / trusted display / product feature flag / privileged owner implementation に依存する。

Aconfig:
- `com.android.window.flags.vdm_force_app_universal_resizable_api`
- description: "Whether the API for forcing apps to be universal resizable on virtual display is available"

<a id="変更内容what-changed"></a>

#### 変更内容

##### 変更点

- virtual device owner は selected virtual device / trusted virtual display 上で app settings を override できる。
- `VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(true)`相当の設定により、固定方向、aspect ratio、サイズ変更可否の制約を無視できる。
- `DisplayManagerService` は trusted display 条件を満たす場合のみ WindowManager に display-level override を設定する。
- WindowManager app-compat policyは、そのdisplay上のactivityからの画面の向きの要求、aspect ratio、サイズ変更可否の制約を通常のphone displayと同じ前提で扱わない。
- app が受け取る `Configuration` / `WindowMetrics` / display metrics は projected display / task bounds に基づくため、small portrait phone UI 前提が large screen / landscape / desktop-class window で露出する。

##### 変更されない点

- targetSdkVersion 36 に上げただけで、この virtual device owner projection path が有効になるわけではない。
- local physical phone display の通常実行で、すべての activity restrictions が無条件に無視されるわけではない。
- ordinary app が任意に trusted virtual display / virtual device owner として同じ override を使えるわけではない。
- Android 16 の targetSdkVersion 36 large screen compat change `UNIVERSAL_RESIZABLE_BY_DEFAULT` とは別項目である。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

<a id="os--targetsdkversion-matrix"></a>

##### OS・targetSdkVersionによる比較

| OS / targetSdkVersion | 条件 | 期待挙動 |
| --- | --- | --- |
| Android 16 / targetSdkVersion 35 | local physical display | 本件の virtual device owner override は原則適用されない。 |
| Android 16 / targetSdkVersion 36 | local physical display | 本件の virtual device owner override は原則適用されない。targetSdkVersion 36 large screen compat change は別途確認。 |
| Android 16 / targetSdkVersion 35 | projected by virtual device owner | selected trusted virtual display で override が有効なら UI impact が出得る。 |
| Android 16 / targetSdkVersion 36 | projected by virtual device owner | targetSdkVersion 35 と同様に、projection / override 条件で UI impact が出得る。 |
| Android 15 / targetSdkVersion 36 | same app behavior if technically comparable | 関連 API / flag は tag 上存在するが、公式 Android 16 behavior change とは分ける。product enablement / 実機確認が必要。 |

<a id="scenario-matrix"></a>

##### 条件別比較

| 条件 | 期待挙動 / impact |
| --- | --- |
| Android 16 / app projected to car infotainment display | large landscape / vehicle-specific display bounds で phone portrait UI が崩れる可能性がある。 |
| Android 16 / app projected to Chromebook / large display | wide / resizable / desktop-class bounds で layout clipping、空白、stretching、touch target regression が出得る。 |
| Android 16 / app projected to PC display | keyboard / mouse 前提の focus / hover / resizing QA が必要。 |
| Android 16 / app projected to VR device display | unusual aspect ratio / input modality / density assumptions の検証が必要。 |
| Android 16 / phone portrait-only layout on large landscape display | orientation lock が無視されると landscape / wide bounds に晒され、breakage が出やすい。 |
| Android 16 / adaptive layout on large display | lower risk。window size class / responsive layout が正しく動作するかを確認する。 |
| Android 16 / trusted or privileged virtual device owner | `CREATE_VIRTUAL_DEVICE` / `ADD_TRUSTED_DISPLAY` / trusted display 条件を満たす場合、override path を使える。 |
| Android 16 / ordinary app without virtual device owner privilege | 同じ override を任意には使えない。 |
| Android 16 / selected virtual device with overrides enabled | orientation / aspect ratio / resizability restrictions が無視され得る。 |
| Android 16 / virtual device without overrides | app-declared restrictions が通常どおり尊重される可能性が高い。 |
| Android 16 / orientation restriction ignored | `screenOrientation` による portrait-only 前提が成立しない可能性がある。 |
| Android 16 / aspect ratio restriction ignored | min/max aspect ratio や letterbox 前提が崩れる可能性がある。 |
| Android 16 / resizability restriction ignored | `resizeableActivity=false` 前提の固定 UI が resizable / large bounds に晒される可能性がある。 |
| Android 16 / `resizeableActivity=false` | selected virtual display override では保護にならない可能性がある。 |
| Android 16 / fixed minAspectRatio / maxAspectRatio | selected virtual display override では保護にならない可能性がある。 |
| Android 16 / custom DisplayMetrics assumptions | display / window / density の固定前提が破綻し、誤った px / dp 計算になる可能性がある。 |
| Android 16 / WindowMetrics / Configuration changes under projection | projected display / task bounds に基づく widthDp / heightDp / orientation / density で UI が再評価される。 |
| Android 16 / keyboard / mouse / controller input under projection | focus order、hover、keyboard shortcuts、controller navigation、text input を確認する。 |
| Android 16 / layout clipping | fixed-size view / absolute positioning / unbounded text で発生しやすい。 |
| Android 16 / layout stretching | phone-only image / preview / canvas / camera layout で発生しやすい。 |
| Android 16 / letterboxing / pillarboxing expectation broken | app compatibility restrictions による保護を期待している場合、selected virtual display override で崩れ得る。 |
| app migrates to adaptive layouts | recommended。orientation / aspect / resizability restrictions 前提を減らす。 |
| app continues relying on small portrait layout assumptions | high risk in projected large-screen environments。 |

<a id="影響対象アプリpotentially-affected-apps"></a>

#### 影響対象アプリ

- companion app streaming / virtual device projection で利用されるアプリ。
- phone portrait 専用 UI のアプリ。
- small display 前提の resource / layout を持つアプリ。
- 固定方向を前提にするアプリ。
- aspect ratio 制限を前提にするアプリ。
- `resizeableActivity=false` や resizability 制限を持つアプリ。
- car display / Chromebook / PC / VR display で利用され得るアプリ。
- camera / media / map / game / productivity / form / document editing など、window size / orientation / input modality に敏感なアプリ。
- custom layout measurement / `DisplayMetrics` / `WindowMetrics` assumptions を持つアプリ。
- multi-window / freeform / large screen adaptive 対応が不十分なアプリ。
- adaptive layout / responsive UI へ移行すべきアプリ。
- virtual device owner / privileged companion app と連携するアプリ。

### 対応と検証

<a id="テスト観点test-points"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 36。
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較。
- local physical display 実行。
- virtual device owner による projection 実行。
- trusted / privileged virtual device owner の有無。
- selected virtual device override enabled / disabled。
- car display / Chromebook / PC / VR display projection。
- large landscape display。
- portrait-only activity projected to landscape display。
- adaptive layout comparison。
- `screenOrientation` manifest combinations。
- `resizeableActivity=true/false`。
- minAspectRatio / maxAspectRatio combinations。
- WindowMetrics / Configuration / DisplayInfo / resources qualifier changes。
- keyboard / mouse / touch / controller input under projection。
- camera preview / media playback / map / game / form / document workflows。
- screenshot / screen recording comparison。
- layout clipping / letterboxing / stretching / pillarboxing / touch target regression。
- text scaling / density / font scale under external display。
- graceful adaptive layout fallback。
- logs / dumpsys activity / dumpsys window / WM tracing / perfetto trace。
- automated UI tests and manual large-screen QA。

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- `screenOrientation`、`resizeableActivity=false`、min/max aspect ratio を UI correctness の主な防御策として扱わない。
- Window size class、`WindowMetrics`、resource qualifiers、responsive/adaptive layout で large screen / external display に対応する。
- camera preview / media / map / game canvas は aspect ratio と letterbox / crop / fit strategy を明示的に設計する。
- keyboard / mouse / controller / touch の複数 input modality を QA に含める。
- virtual device owner projection を直接再現できない場合でも、large landscape display、freeform / multi-window、external display 相当の bounds で UI regression を先に検出する。
- customer communication では「Android 16 OS update だけ」「targetSdkVersion 36 化」「virtual device owner projection 時だけ」「local display 非影響」を分けて説明する。

#### Evidence gaps / 注意点

- `android-15.0.0_r36` にも関連 API / aconfig flag が存在するため、AOSP From/To diff だけで feature の導入時点を断定しない。
- Android 16 公式文書は developer-facing behavior change として記載しているが、Android 15 product build で feature が有効だったかは build config / device behavior の確認が必要。
- car display / Chromebook / PC / VR の具体的な projection behavior は framework の一般実装と OEM / product implementation を分ける必要がある。
- `source.android.com` の companion app streaming reference は公式ページから参照されているが、調査時点では参照先の詳細確認が必要な場合がある。report の結論は主に Android Developers 公式文書と AOSP framework evidence に基づく。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文要旨statements"></a>

##### 原文要旨

公式文書は `Common breaking changes` として以下を述べている。

- Android 16 behavior は car displays や Chromebooks など large screen form factors 上の UI に影響し得る。
- 特に small portrait display 向けに設計された layout が影響を受けやすい。
- すべての device form factors に適応するには adaptive layouts のガイドを参照する。

親項目 / 前段の `Per-app overrides` は以下を述べている。

- Android 16 / API level 36 では、virtual device owner が自分で管理する select virtual devices 上で app settings を override できる。
- app layout を改善する例として、external display へ app を投影するときに orientation、aspect ratio、resizability restrictions を無視できる。

##### 公式本文との差分確認

調査開始時点で公式 URL の該当セクションを再確認した。依頼に含まれる Original statements と公式本文の主旨は一致している。

公式ページは `Behavior changes: all apps` であり、冒頭で Android 16 上で実行されるすべてのアプリに適用され得る変更で、targetSdkVersion に依存しない旨を示している。ただし、本件は全アプリに無条件適用されるのではなく、virtual device owner projection / selected virtual display / large screen という実行時条件を持つ。

<a id="解釈interpretation"></a>

##### 解釈

`Common breaking changes` は、個別 API の呼び出しそのものではなく、projection 環境で UI assumption が破綻する代表的な breakage を説明する subsection である。実装上の直接根拠は親項目の per-display override path にあり、common breakage はその結果として app が受け取る bounds / configuration / WindowMetrics が phone portrait 前提から外れる点にある。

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
- `frameworks-base/core/java/android/view/WindowMetrics.java`
- `frameworks-base/core/java/android/app/WindowConfiguration.java`
- `frameworks-base/services/core/java/com/android/server/wm/ConfigurationContainer.java`
- `frameworks-base/services/core/java/com/android/server/wm/TaskFragment.java`
- `frameworks-base/services/tests/wmtests/src/com/android/server/wm/AppCompatAspectRatioOverridesTest.java`
- `frameworks-base/services/tests/wmtests/src/com/android/server/wm/SizeCompatTests.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15 の基準挙動（baseline） | Android 16 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `VirtualDisplayConfig#isIgnoreActivitySizeRestrictions()` / Builder method | `android-15.0.0_r36`にもflagged SystemApiとして存在 | `android-16.0.0_r4`でも固定方向 / aspect ratio / サイズ変更可否の制約を無視することを表すSystemApi | 親項目per-app overrideの入口。Common breaking changesの前提になる。 |
| `DisplayManagerService#createVirtualDisplayInternal` | trusted virtual display permission path は存在 | trusted flag がない場合は request を無視し、trusted の場合だけ WindowManager に設定 | selected virtual device / trusted display gate の実装根拠。 |
| `DisplayWindowSettings#setIgnoreActivitySizeRestrictionsOnDisplayLocked` | display override setting として存在 | display uniqueId / `Display.TYPE_VIRTUAL` に setting を保存 | local display ではなく selected virtual display 単位の override である根拠。 |
| `DisplayContent#isDisplayIgnoreActivitySizeRestrictions()` | display setting を参照 | app-compat policy が参照する display property | orientation / aspect ratio / resizability ignore が display property に基づく根拠。 |
| `AppCompatOrientationPolicy#overrideOrientationIfNeeded` | eligible displayで画面の向きの要求を`SCREEN_ORIENTATION_USER`に変換 | Android 16 targetでも同経路 | portrait-only / 固定方向のlayoutがlarge display上で維持されない根拠。 |
| `AppCompatAspectRatioOverrides#hasFullscreenOverride` | display ignore condition を fullscreen override 条件に含む | Android 16 target でも同経路 | min/max aspect ratio や letterbox / pillarbox 前提が崩れ得る根拠。 |
| `AppCompatUtils#isDisplayIgnoreActivitySizeRestrictions` | aconfig flag + display setting gate | targetSdkVersion 36 ではなく flag / display 条件 | targetSdkVersion gate がない根拠。 |
| `VirtualDeviceManager#createVirtualDevice` | `CREATE_VIRTUAL_DEVICE` permission required | Android 16 でも system / role 前提 | ordinary app が任意に virtual device owner になれない根拠。 |
| `VirtualDeviceImpl#createVirtualDisplay` | owner UID check と owned display tracking | Android 16 でも caller owner / display ownership を検査 | virtual device owner が管理する display に限定される根拠。 |
| `AndroidManifest.xml` permissions | `CREATE_VIRTUAL_DEVICE` / `ADD_TRUSTED_DISPLAY` は public runtime permission ではない | `CREATE_VIRTUAL_DEVICE` は `internal|role`、`ADD_TRUSTED_DISPLAY` は `signature|role` | trusted / privileged owner 条件の根拠。 |
| `DisplayContent#computeScreenConfiguration` | display logical width / height / density から configuration を計算 | Android 16 でも display bounds / density を `screenWidthDp` / `screenHeightDp` / orientation に反映 | projected large display 上で app configuration が phone portrait 前提から外れる根拠。 |
| `ConfigurationContainer#applySizeOverrideIfNeeded` | app bounds 由来で `screenWidthDp` / `screenHeightDp` / `smallestScreenWidthDp` / orientation を補正 | Android 16 でも app bounds / density から configuration を計算 | Window / bounds 変更が resources qualifier / orientation に影響する根拠。 |
| `TaskFragment#computeConfigResourceOverrides` | task / parent bounds / display info から screen config を計算 | Android 16 でも stable bounds / density から widthDp / heightDp / orientation を計算 | projection / windowing により app が受ける configuration が変わる根拠。 |
| `WindowMetrics#getBounds()` / `getDensity()` | window bounds と density を公開 | Android 16 でも app が current / maximum window metrics で bounds / density を取得 | custom layout measurement / WindowMetrics assumption への影響を説明する根拠。 |

<a id="主要証跡key-evidence"></a>

##### 主要証跡

<a id="virtual-display-config"></a>

###### 仮想ディスプレイの設定

`VirtualDisplayConfig#isIgnoreActivitySizeRestrictions()`は、virtual displayがappの固定方向、aspect ratio、サイズ変更可否の制約を無視するかを返す。Builder methodは`@SystemApi` / `@FlaggedApi`で、trueにするには`DisplayManager#VIRTUAL_DISPLAY_FLAG_TRUSTED`が必要であり、trustedでないdisplayではpropertyが無視される。

差分解釈:
- API / flag は Android 15 tag にも存在するため、単純な API surface 新規追加ではない。
- Android 16 公式文書では、この path が virtual device owner projection 時の behavior change として developer-facing に明示された。

<a id="displaymanagerservice-enforcement"></a>

###### DisplayManagerServiceによる制約の適用

`DisplayManagerService` は `virtualDisplayConfig.isIgnoreActivitySizeRestrictions()` が true でも、virtual display が trusted でなければ request を無視する。trusted display の場合だけ `WindowManagerInternal#setIgnoreActivitySizeRestrictionsOnDisplay(displayUniqueId, Display.TYPE_VIRTUAL, true)` を呼ぶ。

差分解釈:
- Common breaking changes は、すべての display ではなく selected trusted virtual display に限定される。
- ordinary app の通常 virtual display use case では同じ結果になるとは限らない。

<a id="windowmanager-app-compat-policy"></a>

###### WindowManagerのアプリ互換性ポリシー

`AppCompatOrientationPolicy`はeligible virtual displayで画面の向きの要求を無視する。`AppCompatAspectRatioOverrides`はdisplay ignore conditionをfullscreen override条件に含める。`AppCompatUtils`はaconfig flagとdisplay settingをgateとし、targetSdkVersion 36を条件にしていない。

差分解釈:
- fixed portrait / aspect ratio / `resizeableActivity=false` により phone UI を守る前提は、projection 環境では成立しない可能性がある。

<a id="configuration--windowmetrics"></a>

###### 構成情報とWindowMetrics

`DisplayContent#computeScreenConfiguration` は display logical width / height / density から `screenWidthDp`、`screenHeightDp`、orientation、densityDpi を計算する。`TaskFragment#computeConfigResourceOverrides` は task / parent bounds / stable bounds / density から app-facing configuration を計算する。`WindowMetrics` は window bounds と density を app-facing API として持つ。

差分解釈:
- projection 先が car display / Chromebook / PC / VR のような large display である場合、app は phone portrait display とは異なる widthDp / heightDp / orientation / WindowMetrics を受け取り得る。
- custom `DisplayMetrics` / `WindowMetrics` / resources qualifier assumptions を持つ app は、layout clipping、stretching、unexpected landscape layout、touch target regression、input modality mismatch などを起こし得る。

<a id="virtual-device-owner-privilege"></a>

###### 仮想デバイス所有者の特権

`VirtualDeviceManager#createVirtualDevice` は `CREATE_VIRTUAL_DEVICE` permission を要求し、doc は system apps holding specific roles に限定されると説明する。`AndroidManifest.xml` では `CREATE_VIRTUAL_DEVICE` が `internal|role`、`ADD_TRUSTED_DISPLAY` が `signature|role` で定義される。`VirtualDeviceImpl` は caller が owner UID であることや display が virtual device に属することを確認する。

差分解釈:
- Common breaking changes は、一般アプリが自分で勝手に他アプリの restrictions を無視する話ではない。
- trusted / privileged virtual device owner または product/OEM projection implementation が関係する。

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式文書は `Behavior changes: all apps` に本項目を掲載し、Android 16 上で実行される app に targetSdkVersion に関係なく影響し得ると説明している。
- 公式文書は、virtual device owner が projected apps の app settings を select virtual devices 上で override できると説明している。
- 公式文書は、orientation、aspect ratio、resizability restrictions を無視できる例を示している。
- 公式文書は、car displays / Chromebooks など large screen form factors 上で、small portrait display 向け layout が影響を受け得ると説明している。
- AOSPの`VirtualDisplayConfig`は固定方向、aspect ratio、サイズ変更可否の制約を無視するvirtual display propertyを持つ。
- AOSP `DisplayManagerService` は trusted virtual display でない場合、この property request を無視する。
- AOSP WindowManager app-compat policy は display-level ignore state を参照して orientation / aspect ratio / fullscreen behavior を変える。
- AOSP permission 定義では virtual device / trusted display 作成は ordinary app 向け runtime permission ではない。

<a id="observations"></a>

##### 観察

- 本件の primary gate は targetSdkVersion 36 ではなく、Android 16 / virtual device owner / trusted virtual display / selected virtual device / large-screen projection 条件である。
- Android 15 tag にも関連 API / aconfig flag が存在するため、source diff だけでは「Android 16 でゼロから追加」とは言えない。
- Common breaking changes は、API behavior の低レベル仕様というより、projection と app-compat override の結果として UI assumptions が壊れる可能性を開発者へ知らせる subsection である。
- car display / Chromebook / PC / VR display の具体的な product behavior は、framework evidence と OEM / product implementation evidence を分けて扱う必要がある。

<a id="hypotheses"></a>

##### 仮説

- Android 16 product build では、virtual device owner / companion app streaming use cases でこの override path が有効化され、Android 15 product build より開発者が遭遇しやすくなった可能性がある。
- phone portrait-only UI、fixed aspect ratio、letterbox / pillarbox 前提の app は、projection 先 display が landscape / large widthDp の場合に breakage が顕在化しやすい。
- keyboard / mouse / controller input は virtual device owner projection で同時に使われる可能性があり、layout breakage だけでなく focus navigation / hover / right click / text input assumptions も QA 対象になる。

<a id="conclusions"></a>

##### 調査上の結論

- Primary classification は `OS_UPDATE_ALL_APPS` が最も近い。理由は公式 all apps ページ掲載であり、AOSP evidence 上 targetSdkVersion 36 gate が見つからないためである。
- ただし、影響は「Android 16 端末上の全アプリに常時発生」ではない。virtual device owner projection、trusted virtual display、selected virtual device override、large screen / external display という条件付きである。
- 顧客向けには、targetSdkVersion 36 化のリスクではなく、Android 16 OS update 後に projection 環境で phone portrait UI assumptions が露出するリスクとして説明すべきである。
- 対応方針は、orientation / aspect ratio / resizability restrictions による回避ではなく、adaptive layout、large screen resource / WindowMetrics QA、external input modality QA を中心に置くべきである。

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
- https://developer.android.com/about/versions/16/behavior-changes-all#common-breaking

Page:
- Behavior changes: all apps

カテゴリ:
- Device form factors

Parent section:
- Virtual device owner overrides

セクション:
- Common breaking changes

Related sections:
- https://developer.android.com/about/versions/16/behavior-changes-all#virtual-device-owner-overrides
- https://developer.android.com/about/versions/16/behavior-changes-all#per-app_overrides

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-06

<a id="信頼度confidence"></a>

##### 信頼度

- Medium-High

理由:
- 公式文書が Android 16 all apps ページで `Common breaking changes` を明記している。
- AOSP `android-16.0.0_r4` で `VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(boolean)`、trusted virtual display gate、WindowManager display setting、orientation / aspect ratio / resizability override path、virtual device owner 権限制御を確認した。
- `DisplayContent` / `TaskFragment` / `ConfigurationContainer` / `WindowMetrics` で、app が受け取る configuration / bounds / density が display / task bounds から計算されることを確認した。
- targetSdkVersion 36 gate が該当 code path にないことを確認した。
- ただし関連 API / aconfig flag は `android-15.0.0_r36` にも存在するため、From/To tag 差分だけで「Android 16 で完全新規追加」とは言えない。Android 16 公式 behavior change としての developer-facing impact は確認できるが、Android 15 build での feature enablement は別途 product config / 実機確認が必要。

### 所有者の判断

<a id="human-decision-placeholder"></a>


以下は repository owner / human reviewer が決める項目であり、本調査では確定しない。

- 最終優先度:
- Final severity:
- 顧客説明の優先度:
- リリース可否:
- Required app-side migration:
- Required QA scope:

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

[関連要約](../../../summaries/all/device-form-factors/virtual-device-owner-overrides-common-breaking-changes-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

#### 対象

- Androidバージョン: Android 16
- From / To: `android-15.0.0_r36` -> `android-16.0.0_r4`
- Previous / Target targetSdkVersion: 35 -> 36
- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-all#common-breaking
- カテゴリ: Device form factors
- Parent section: Virtual device owner overrides
- セクション: Common breaking changes

#### 何が起きるか

Android 16 では、virtual device owner projection 環境で app settings override が可能になる。親項目の `Per-app overrides` により、external display へ投影するときに orientation、aspect ratio、resizability restrictions が無視され得る。

`Common breaking changes` は、その結果として car displays、Chromebooks、PC displays、VR displays などの large screen form factors 上で、small portrait phone display 向け layout が崩れる可能性を示す subsection である。

<a id="aosp-evidence"></a>

#### AOSP根拠

- `VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(boolean)`は、固定方向、aspect ratio、サイズ変更可否の制約を無視するvirtual display propertyを設定するSystemApi。
- `DisplayManagerService` は trusted virtual display でない場合、この request を無視する。trusted display の場合だけ WindowManager に display-level override を設定する。
- `DisplayWindowSettings` / `DisplayContent` は display uniqueId / `Display.TYPE_VIRTUAL` に紐付く ignore state を保持する。
- `AppCompatOrientationPolicy`はeligible virtual displayで画面の向きの要求を`SCREEN_ORIENTATION_USER`相当に扱う。
- `AppCompatAspectRatioOverrides` は display ignore state を fullscreen / aspect ratio override 条件に含める。
- `VirtualDeviceManager` / `AndroidManifest.xml` evidence では、`CREATE_VIRTUAL_DEVICE` は `internal|role`、`ADD_TRUSTED_DISPLAY` は `signature|role` で、ordinary app 向け runtime permission ではない。
- `DisplayContent` / `TaskFragment` / `ConfigurationContainer` / `WindowMetrics` は display / task bounds / density から app-facing configuration / metrics を計算するため、projection 先の large bounds が layout に反映され得る。

<a id="期待挙動マトリクス"></a>

#### 期待挙動の比較

| 条件 | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / local physical display | 本件の selected virtual display override は原則適用されない。 |
| Android 16 / targetSdkVersion 36 / local physical display | 同上。targetSdkVersion 36 large screen compat changes は別項目。 |
| Android 16 / targetSdkVersion 35 / projected by virtual device owner | override enabled なら UI impact が出得る。 |
| Android 16 / targetSdkVersion 36 / projected by virtual device owner | targetSdkVersion 35 と同様。 |
| Android 15 / targetSdkVersion 36 | 関連 API / flag は存在するが、Android 16 behavior change とは分けて実機確認が必要。 |
| car display / Chromebook / PC / VR projection | large / landscape / desktop-class bounds で phone portrait UI が崩れ得る。 |
| orientation / aspect ratio / resizability ignored | `screenOrientation`、min/max aspect ratio、`resizeableActivity=false` 前提は保護にならない可能性。 |
| adaptive layout | lower risk。WindowMetrics / resource qualifier / input modality QA は必要。 |

<a id="テスト観点"></a>

#### 検証観点

- Android 16 / targetSdkVersion 35 と 36 の比較。
- local physical display と virtual device owner projection の比較。
- selected virtual device override enabled / disabled。
- portrait-only activity を large landscape display へ投影。
- `screenOrientation`、`resizeableActivity`、minAspectRatio / maxAspectRatio combinations。
- WindowMetrics / Configuration / DisplayInfo / resources qualifier changes。
- keyboard / mouse / touch / controller input。
- screenshot / screen recording による clipping、stretching、letterboxing / pillarboxing、touch target regression 確認。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](virtual-device-owner-overrides-common-breaking-changes.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
