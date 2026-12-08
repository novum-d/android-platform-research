

# References 調査レポート

## 結論と対応

References節はCompanion app streamingの参照先を提示する。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- `References` section を独立した breaking change として扱わず、親項目の背景参照として扱う。
- Companion app streaming / virtual device owner projection の QA 対象アプリを棚卸しする。
- projection 対象になり得るアプリでは、orientation / aspect ratio / resizability restrictions を UI correctness の主要防御策として扱わない。

### 主な未確認・制約

- この参照節自体は独立した実行時変更ではなく、実装根拠は親項目に属する。関連コードのAndroid 15への存在と、OEM・製品ごとの投影挙動を分けて扱う。
- 製品flag/投影UI・Windows/VR/車載/Chromebookでの実表示は未観測。References節自体は追加runtime変更を意味しない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- virtual device ownerによるアプリ投影についての補助参照。 vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。

### OS更新・targetSdkVersion・Compat条件

vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- `References` section を独立した breaking change として扱わず、親項目の背景参照として扱う。
- Companion app streaming / virtual device owner projection の QA 対象アプリを棚卸しする。
- projection 対象になり得るアプリでは、orientation / aspect ratio / resizability restrictions を UI correctness の主要防御策として扱わない。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: このReferences節はAndroid16の仮想デバイス調査の補助参照であり、独立したAndroid15の実行時挙動を定義しない。比較元の関連実装にはowner指定の制約無視経路があるが、参照リンクそのものに挙動差は割り当てない。
- 比較先・旧target（35）の期待挙動: 実行時の独立した期待結果は該当しない。targetSdkVersion 35のアプリを投影する場合の条件は、親項目のowner指定・trusted virtual display・フラグ・例外に従う。
- 比較先・新target（36）の期待挙動: 実行時の独立した期待結果は該当しない。targetSdkVersion 36のアプリも親項目の仮想画面条件で判定し、References節を追加の互換性変更として数えない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- この参照節自体は独立した実行時変更ではなく、実装根拠は親項目に属する。関連コードのAndroid 15への存在と、OEM・製品ごとの投影挙動を分けて扱う。
- 製品flag/投影UI・Windows/VR/車載/Chromebookでの実表示は未観測。References節自体は追加runtime変更を意味しない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [References](https://developer.android.com/about/versions/16/behavior-changes-all#references)
- 検証対象の説明: References節はCompanion app streamingの参照先を提示する。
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

比較元で確認した挙動: このReferences節はAndroid16の仮想デバイス調査の補助参照であり、独立したAndroid15の実行時挙動を定義しない。比較元の関連実装にはowner指定の制約無視経路があるが、参照リンクそのものに挙動差は割り当てない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

この参照節自体は独立した実行時変更ではなく、実装根拠は親項目に属する。関連コードのAndroid 15への存在と、OEM・製品ごとの投影挙動を分けて扱う。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

References節はCompanion app streamingの参照先を提示する。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [References 調査レポートの要約](../../../summaries/all/device-form-factors/virtual-device-owner-overrides-references-summary.md)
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
- Required documentation follow-up:
- Required app-side migration:
- Required QA scope:

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: Medium → Medium。
- 今回の差分解釈: 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 all apps ページの `Virtual device owner overrides` 配下にある `References` section は、`Companion app streaming` へのリンクだけで構成されている。したがって、この subsection 自体は独立した behavior change implementation ではない。

この参照は、virtual device owner が app を virtual device 上で実行し、remote / external display に投影する背景を理解するための導線である。実際の互換性影響は、親項目 `Per-app overrides` と `Common breaking changes` にある。具体的には、trusted / privileged virtual device owner が selected virtual display 上で orientation、aspect ratio、resizability restrictions を無視できるため、large screen / external display 上で phone portrait 前提の UI が崩れる可能性がある。

顧客向けには、以下を明確に分ける。

| 観点 | 説明 |
| --- | --- |
| References section | Companion app streaming への documentation pointer only。 |
| Parent behavior change | Virtual device owner projection 時の app settings override。 |
| Android 16 OS update impact | projection 条件を満たす場合、targetSdkVersion を変えなくても影響し得る。 |
| targetSdkVersion 36 impact | 本件の必要条件ではない。 |
| local physical display | 通常実行では本件の selected virtual display override は原則影響外。 |

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

#### 最初に確認する対応候補

- `References` section を独立した breaking change として扱わず、親項目の背景参照として扱う。

- Companion app streaming / virtual device owner projection の QA 対象アプリを棚卸しする。

- projection 対象になり得るアプリでは、orientation / aspect ratio / resizability restrictions を UI correctness の主要防御策として扱わない。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- この参照節自体は独立した実行時変更ではなく、実装根拠は親項目に属する。関連コードのAndroid 15への存在と、OEM・製品ごとの投影挙動を分けて扱う。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `OS_UPDATE_ALL_APPS`

重要な補足:
- `References` section 自体は independent runtime behavior change ではない。
- 利用可能な正式分類ラベルに `DOCUMENTATION_POINTER_ONLY` がないため、親項目 `Virtual device owner overrides` に合わせて `OS_UPDATE_ALL_APPS` を primary classification とする。
- 顧客向け説明では、`References` section の存在と、親項目 `Virtual device owner overrides` / `Per-app overrides` / `Common breaking changes` の実際の impact を混ぜない。

追加条件（Additional conditions inherited from parent section）:
- Android 16 上で app が virtual device owner 管理下の virtual device / virtual display に投影されること。
- trusted / privileged virtual device owner が selected virtual device / trusted virtual display に対して activity size restrictions ignore を有効にすること。
- app が orientation、aspect ratio、resizability restrictions、phone portrait layout、large screen 非対応 UI に依存している場合に影響が出やすい。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| References section 自体が runtime behavior change か | No | 公式本文は `Companion app streaming` への参照リンクのみ。 |
| 親項目の behavior change と関係するか | Yes | Companion app streaming / virtual device owner projection の背景参照として置かれている。 |
| Android 16 に OS アップデートしただけで影響し得るか | Conditional Yes | 親項目は all apps ページ掲載。targetSdkVersion ではなく virtual device owner projection 条件が gate。 |
| targetSdkVersion 36 以上が必要か | No | 親項目の AOSP path に targetSdkVersion 36 gate は見つからない。 |
| local physical display の通常実行に影響するか | No | 親項目の override は selected virtual display / display-level setting に依存する。 |
| ordinary app が任意に同じ override を使えるか | No | `CREATE_VIRTUAL_DEVICE` は `internal|role`、`ADD_TRUSTED_DISPLAY` は `signature|role`。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [x] OS update / all apps on Android 16 regardless of targetSdkVersion
- [ ] targetSdkVersion >= 36 on Android 16+
- [ ] targetSdkVersion >= 36, with additional runtime conditions
- [ ] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] Unknown / needs more evidence

分類の注記:
- この checkbox は親項目 `Virtual device owner overrides` の runtime behavior を反映する。
- `References` section 単体は documentation pointer only であり、独立した runtime behavior change として扱わない。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

<a id="os--targetsdkversion-matrix"></a>

##### OS・targetSdkVersionによる比較

| OS / targetSdkVersion | 条件 | 期待挙動 |
| --- | --- | --- |
| Android 16 / targetSdkVersion 35 | local physical display | `References` section 自体の runtime change はない。親項目 override も原則適用されない。 |
| Android 16 / targetSdkVersion 36 | local physical display | 同上。targetSdkVersion 36 だけで References 起因の挙動変更はない。 |
| Android 16 / targetSdkVersion 35 | projected by virtual device owner | 親項目の projection / override 条件を満たせば影響し得る。References は背景参照。 |
| Android 16 / targetSdkVersion 36 | projected by virtual device owner | targetSdkVersion 35 と同様に、projection / override 条件で影響し得る。 |
| Android 15 / targetSdkVersion 36 | same app behavior if technically comparable | Android 16 References section 起因の変更はない。親項目関連 API / flag は tag 上存在するため product enablement 確認が必要。 |

<a id="scenario-matrix"></a>

##### 条件別比較

| 条件 | 期待挙動 / impact |
| --- | --- |
| References section / documentation pointer only | 独立 runtime behavior change ではない。 |
| Companion app streaming reference / relevant background | `COMPANION_DEVICE_APP_STREAMING` role、virtual display、remote display streaming、remote input injection を理解する背景資料。 |
| Android 16 / companion app streaming flow | trusted / privileged virtual device owner projection として親項目の影響条件になり得る。 |
| Android 16 / trusted or privileged virtual device owner | `CREATE_VIRTUAL_DEVICE` / `ADD_TRUSTED_DISPLAY` などの privileged boundary がある。 |
| Android 16 / ordinary app without virtual device owner privilege | 同じ override を任意には使えない。 |
| Android 16 / selected virtual device with overrides enabled | orientation / aspect ratio / resizability restrictions が無視され得る。 |
| Android 16 / virtual device without overrides | 親項目の override impact は出にくい。 |
| Android 16 / app projected to PC display | large / desktop-class bounds と input modality を確認する。 |
| Android 16 / app projected to VR device display | unusual display metrics / aspect ratio / input assumptions を確認する。 |
| Android 16 / app projected to car infotainment display | vehicle display bounds / landscape / input constraints を確認する。 |
| Android 16 / app projected to Chromebook / large display | large screen / resizable window assumptions を確認する。 |
| Android 16 / orientation restriction ignored | `screenOrientation` 前提は保護にならない可能性。 |
| Android 16 / aspect ratio restriction ignored | min/max aspect ratio や letterbox / pillarbox 前提が崩れ得る。 |
| Android 16 / resizability restriction ignored | `resizeableActivity=false` 前提が崩れ得る。 |
| Android 16 / large screen UI impact | phone-only UI では clipping、stretching、touch target regression が出得る。 |
| app reads reference documentation and migrates to adaptive layouts | recommended。References は背景理解として使う。 |
| app ignores projection guidance and continues relying on phone-only assumptions | projection 環境で高リスク。 |

<a id="影響対象アプリpotentially-affected-apps"></a>

#### 影響対象アプリ

- companion app streaming / virtual device projection で利用されるアプリ。
- virtual device owner / privileged companion app と連携するアプリ。
- phone portrait 専用 UI のアプリ。
- 固定方向を前提にするアプリ。
- aspect ratio 制限を前提にするアプリ。
- `resizeableActivity=false` や resizability 制限を持つアプリ。
- large screen / external display / desktop mode / Chromebook / car display / VR display で利用され得るアプリ。
- adaptive layout / responsive UI へ移行すべきアプリ。
- References / companion app streaming documentation を確認すべきアプリ。

### 対応と検証

<a id="テスト観点test-points"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 36。
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較。
- References section が independent runtime change ではないこと。
- companion app streaming documentation の確認。
- local physical display 実行。
- virtual device owner による projection 実行。
- trusted / privileged virtual device owner の有無。
- selected virtual device override enabled / disabled。
- PC / VR / car infotainment / Chromebook / large display projection。
- orientation / aspect ratio / resizability restriction respected / ignored。
- WindowMetrics / Configuration / DisplayInfo / resources qualifier changes。
- screenshot / screen recording comparison。
- layout clipping / letterboxing / stretching / pillarboxing / touch target regression。
- logs / dumpsys activity / dumpsys window / WM tracing / perfetto trace。
- automated UI tests and manual large-screen QA。

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- `References` section を独立した breaking change として扱わず、親項目の背景参照として扱う。
- Companion app streaming / virtual device owner projection の QA 対象アプリを棚卸しする。
- projection 対象になり得るアプリでは、orientation / aspect ratio / resizability restrictions を UI correctness の主要防御策として扱わない。
- adaptive layouts、WindowMetrics、large screen / external display QA、input modality QA を整備する。
- source.android の正しい参照先 `https://source.android.com/docs/core/permissions/app-streaming` を公開ドキュメント確認時に再確認する。

#### Evidence gaps / 注意点

- 正しい参照先は `https://source.android.com/docs/core/permissions/app-streaming`。参照先 path を取り違えないように注意が必要である。
- Android 15 tag にも関連 API / aconfig flag が存在するため、AOSP diff だけで Android 16 での完全新規導入とは断定しない。
- car / Chromebook / PC / VR の具体的な projection behavior は OEM / product implementation と framework evidence を分ける必要がある。
- References section は documentation pointer only であり、実装根拠は親項目 `Virtual device owner overrides` の AOSP path から確認する。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文要旨statements"></a>

##### 原文要旨

公式文書の `References` section は以下のみを示している。

- `Companion app streaming`

親項目では以下を述べている。

- Android 16 では、virtual device owner によって display へ projected される apps に関する変更がある。
- virtual device owner は trusted / privileged app で、virtual device を作成・管理する。
- virtual device owner は app を virtual device 上で実行し、personal computer、VR device、car infotainment system など remote device の display に投影する。
- Android 16 では virtual device owner が selected virtual devices 上で app settings を override でき、orientation、aspect ratio、resizability restrictions を無視できる。
- large screen form factors 上で、small portrait display 向け layout が影響を受け得る。

##### 公式本文との差分確認

調査開始時点で公式 URL の該当セクションを再確認した。依頼に含まれる Original statement `"Companion app streaming"` と公式本文は一致している。

参照先として確認すべき正しい Source Android ページは `https://source.android.com/docs/core/permissions/app-streaming` である。この文書は、`COMPANION_DEVICE_APP_STREAMING` role holder が virtual display を作成し、app をその display で起動して connected device に video stream として表示し、remote input / microphone events を local device 側へ inject できることを説明している。

<a id="解釈interpretation"></a>

##### 解釈

`References` は、親項目を理解するための背景リンクであり、単独で app behavior を変更するものではない。調査・顧客説明では、`References` を独立の breaking change として扱わず、`Virtual device owner overrides` の projection model を補足する関連資料として扱う。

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

- `frameworks-base/core/java/android/companion/virtual/VirtualDeviceManager.java`
- `frameworks-base/services/companion/java/com/android/server/companion/virtual/VirtualDeviceImpl.java`
- `frameworks-base/services/companion/java/com/android/server/companion/virtual/VirtualDeviceManagerService.java`
- `frameworks-base/core/res/AndroidManifest.xml`
- `frameworks-base/core/java/android/hardware/display/VirtualDisplayConfig.java`
- `frameworks-base/services/core/java/com/android/server/display/DisplayManagerService.java`
- `frameworks-base/services/core/java/com/android/server/wm/DisplayWindowSettings.java`
- `frameworks-base/services/core/java/com/android/server/wm/DisplayContent.java`
- `frameworks-base/services/core/java/com/android/server/wm/AppCompatOrientationPolicy.java`
- `frameworks-base/services/core/java/com/android/server/wm/AppCompatAspectRatioOverrides.java`
- `frameworks-base/services/core/java/com/android/server/wm/AppCompatUtils.java`
- `frameworks-base/core/java/android/view/WindowMetrics.java`
- `frameworks-base/core/api/system-current.txt`
- `frameworks-base/core/java/android/window/flags/large_screen_experiences_app_compat.aconfig`
- `frameworks-base/services/tests/wmtests/src/com/android/server/wm/AppCompatAspectRatioOverridesTest.java`
- `frameworks-base/services/tests/wmtests/src/com/android/server/wm/SizeCompatTests.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15 の基準挙動（baseline） | Android 16 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| Android Developers `#references` | N/A | `Companion app streaming` への参照のみ | References section が独立 behavior change ではない根拠。 |
| Source Android `app-streaming` documentation | N/A | `COMPANION_DEVICE_APP_STREAMING` role、virtual display、remote display streaming、remote input injection を説明 | References が virtual device owner projection model の背景参照である根拠。 |
| `VirtualDeviceManager#createVirtualDevice` | `CREATE_VIRTUAL_DEVICE` permission required | Android 16 でも system / role 前提 | virtual device owner が trusted / privileged component である根拠。 |
| `VirtualDeviceImpl#createVirtualDisplay` | owner UID check と owned display tracking | Android 16 でも caller owner / display ownership を検査 | companion app streaming / projection の display ownership 境界を示す。 |
| `AndroidManifest.xml` permissions | `CREATE_VIRTUAL_DEVICE` / `ADD_TRUSTED_DISPLAY` は public runtime permission ではない | `CREATE_VIRTUAL_DEVICE` は `internal|role`、`ADD_TRUSTED_DISPLAY` は `signature|role` | ordinary app が任意に same override を使えない根拠。 |
| `VirtualDisplayConfig#isIgnoreActivitySizeRestrictions()` / Builder method | `android-15.0.0_r36`にもflagged SystemApiとして存在 | Android 16でも固定方向 / aspect ratio / サイズ変更可否の制約を無視することを表すSystemApi | 親項目per-app overrideの入口。 |
| `DisplayManagerService#createVirtualDisplayInternal` | trusted virtual display permission path は存在 | trusted flag がない場合は request を無視し、trusted の場合だけ WindowManager に設定 | selected virtual device / trusted display gate の実装根拠。 |
| `DisplayWindowSettings#setIgnoreActivitySizeRestrictionsOnDisplayLocked` | display override setting として存在 | display uniqueId / `Display.TYPE_VIRTUAL` に setting を保存 | local physical display と projected virtual display を分ける根拠。 |
| `AppCompatOrientationPolicy#overrideOrientationIfNeeded` | eligible displayで画面の向きの要求を`SCREEN_ORIENTATION_USER`に変換 | Android 16 targetでも同経路 | orientation restriction ignoredの根拠。 |
| `AppCompatAspectRatioOverrides#hasFullscreenOverride` | display ignore condition を fullscreen override 条件に含む | Android 16 target でも同経路 | aspect ratio / resizability override impact の根拠。 |
| `AppCompatUtils#isDisplayIgnoreActivitySizeRestrictions` | aconfig flag + display setting gate | targetSdkVersion 36 ではなく flag / display 条件 | targetSdkVersion gate がない根拠。 |
| `WindowMetrics#getBounds()` / `getDensity()` | window bounds と density を公開 | Android 16 でも app-facing metrics として存在 | projected display / large screen bounds が app layout に影響する説明根拠。 |
| `system-current.txt` | relevant APIs が存在 | `VirtualDeviceManager`、`VirtualDisplayConfig`、`VIRTUAL_DISPLAY_FLAG_TRUSTED`、`CREATE_VIRTUAL_DEVICE` が system API surface に存在 | API surface 上の関連 evidence。 |
| `AppCompatAspectRatioOverridesTest` | tests exist | display ignore true / false の fullscreen override behavior を test | override behavior が unit test で検証されている根拠。 |

<a id="aosp-evidence-summary"></a>

##### AOSP根拠の要点

<a id="documentation-pointer"></a>

###### 公式文書への参照

公式 `References` section には `Companion app streaming` のリンクだけが置かれている。ここには独立した OS behavior、API call、manifest condition、permission state の説明はない。

差分解釈:
- `References` section 自体は no runtime behavior change。
- 親項目の behavior change を説明するための reference section と解釈する。

<a id="companion-app-streaming--virtual-device-owner-boundary"></a>

###### コンパニオンアプリのストリーミングと仮想デバイス所有者の境界

Source Android の Companion app streaming 文書は、`COMPANION_DEVICE_APP_STREAMING` role holder が virtual display を作成し、app をその virtual display で起動して connected device に stream し、remote input / microphone events を local device に inject できることを説明する。AOSP では `VirtualDeviceManager#createVirtualDevice` が `CREATE_VIRTUAL_DEVICE` permission を要求し、system apps holding specific roles に限定される。`VirtualDeviceImpl` は caller が virtual device owner であること、display がその virtual device に属することを確認する。

差分解釈:
- Companion app streaming という背景は、ordinary app が同じ projection behavior を任意に発生させるという意味ではない。
- trusted / privileged virtual device owner / role / permission が必要である。

<a id="projection-display-override-path"></a>

###### 投影ディスプレイの設定上書き経路

`VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(boolean)`は固定方向、aspect ratio、サイズ変更可否の制約を無視するvirtual display propertyを設定する。`DisplayManagerService`はtrusted virtual displayでない場合に要求を無視し、trustedの場合のみWindowManagerにdisplay-level settingを渡す。

差分解釈:
- 親項目 `Per-app overrides` の実装根拠であり、`References` section から直接発生する変更ではない。

<a id="windowmanager-app-compat-path"></a>

###### WindowManagerのアプリ互換性処理経路

`AppCompatOrientationPolicy`と`AppCompatAspectRatioOverrides`はdisplay ignore stateを参照し、画面の向きの要求 / fullscreen / aspect ratio behaviorに影響させる。`AppCompatUtils`はaconfig flagとdisplay settingをgateにしており、targetSdkVersion 36 gateは確認できない。

差分解釈:
- Android 16 / targetSdkVersion 35 と Android 16 / targetSdkVersion 36 を分けても、本件の virtual display owner path 自体は targetSdkVersion 36 を必要条件としない。

<a id="api-surface--android-15-baseline"></a>

###### API定義とAndroid 15の基準状態

`system-current.txt` には `VirtualDeviceManager#createVirtualDevice`、`VIRTUAL_DISPLAY_FLAG_TRUSTED`、`VirtualDisplayConfig#isIgnoreActivitySizeRestrictions()`、Builder method が存在する。From/To diff では、一部 API が flag 解除 / restricted environment annotation 追加などを受けているが、`ignoreActivitySizeRestrictions` 自体は Android 15 tag にも存在する。

差分解釈:
- Android 16 公式 behavior change としての developer-facing impact は確認できる。
- ただし AOSP diff だけで `Companion app streaming` reference や ignore API の導入時点を断定しない。

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式 Android 16 all apps ページの `References` section は `Companion app streaming` へのリンクのみである。
- `References` section には独立した runtime behavior、API invocation、manifest requirement、permission grant condition は記載されていない。
- 親項目 `Virtual device owner overrides` は、trusted / privileged virtual device owner が remote display projection を行う model を説明している。
- 親項目 `Per-app overrides` は、orientation、aspect ratio、resizability restrictions を無視できることを説明している。
- 親項目 `Common breaking changes` は、large screen form factors 上で small portrait display 向け layout が影響を受け得ることを説明している。
- AOSP は virtual device owner / trusted virtual display / display-level activity size restriction ignore path を持つ。
- AOSP 該当 path に targetSdkVersion 36 gate は見つからない。

<a id="observations"></a>

##### 観察

- `References` を独立した behavior change として report すると、顧客向け説明で実装変更の所在を誤る。
- 正しくは、`References` は parent behavior を理解するための documentation pointer として扱う。
- 正しい Source Android 参照先は `source.android.com/docs/core/permissions/app-streaming` であり、companion app streaming と virtual device / virtual display / remote display projection の関係を説明している。
- 親項目の AOSP evidence は十分にあるが、References section の evidence は「リンクがあること」と「独立 runtime change ではないこと」が中心である。

<a id="hypotheses"></a>

##### 仮説

- Android Developers 側のリンク表示だけでは URL path が分かりにくいため、参照先 path を取り違えないように注意が必要である。
- 参照先本文は virtual device owner / virtual display / remote display projection model の背景説明として有用だが、References section 自体の分類は documentation pointer only のままである。

<a id="conclusions"></a>

##### 調査上の結論

- Primary classification は、許可ラベル上は親項目に合わせて `OS_UPDATE_ALL_APPS` とする。
- ただし `References` section 自体は independent runtime behavior change ではない。
- 顧客向けには、`References` を「Companion app streaming への背景参照」と説明し、実際の互換性影響は `Per-app overrides` と `Common breaking changes` に紐付ける。
- OS update impact と targetSdkVersion impact は親項目と同じく分離する。Android 16 上の projection 条件が重要であり、targetSdkVersion 36 化は本件の必要条件ではない。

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
- https://developer.android.com/about/versions/16/behavior-changes-all#references

Page:
- Behavior changes: all apps

カテゴリ:
- Device form factors

Parent section:
- Virtual device owner overrides

セクション:
- References

Referenced document:
- Companion app streaming
- https://source.android.com/docs/core/permissions/app-streaming

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-06

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

理由:
- 公式 Android Developers ページ上で `References` section が `Companion app streaming` への参照だけであることを確認した。
- Source Android の正しい参照先 `https://source.android.com/docs/core/permissions/app-streaming` を確認し、`COMPANION_DEVICE_APP_STREAMING` role、virtual device / virtual display、remote display への app streaming、remote input injection の説明を確認した。
- 親項目の AOSP evidence として、virtual device owner / trusted virtual display / orientation・aspect ratio・resizability override path を確認した。
- targetSdkVersion 36 gate が親項目の主要 code path にないことを確認した。

### 所有者の判断

<a id="human-decision-placeholder"></a>


以下は repository owner / human reviewer が決める項目であり、本調査では確定しない。

- 最終優先度:
- Final severity:
- 顧客説明の優先度:
- リリース可否:
- Required documentation follow-up:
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

[関連要約](../../../summaries/all/device-form-factors/virtual-device-owner-overrides-references-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

#### 対象

- Androidバージョン: Android 16
- From / To: `android-15.0.0_r36` -> `android-16.0.0_r4`
- Previous / Target targetSdkVersion: 35 -> 36
- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-all#references
- カテゴリ: Device form factors
- Parent section: Virtual device owner overrides
- セクション: References

#### References section の扱い

| 観点 | 判定 |
| --- | --- |
| 独立した runtime change | No |
| 参照先 | Companion app streaming |
| 親項目との関係 | virtual device owner projection model の背景参照 |
| targetSdkVersion 36 条件 | なし |
| local physical display impact | References 起因ではなし |
| customer-facing impact | 親項目の projection / override impact として説明する |

<a id="aosp--documentation-evidence"></a>

#### AOSP・公式文書の根拠

- Android Developers 公式ページでは、`References` section は `Companion app streaming` link のみ。
- Source Android の正しい参照先は `https://source.android.com/docs/core/permissions/app-streaming`。同文書は `COMPANION_DEVICE_APP_STREAMING` role、virtual display、remote display streaming、remote input injection を説明している。
- 親項目の AOSP evidence では、`VirtualDeviceManager#createVirtualDevice` が `CREATE_VIRTUAL_DEVICE` を要求し、ordinary app 向けではない。
- `VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(boolean)`は固定方向、aspect ratio、サイズ変更可否の制約を無視するvirtual display propertyを設定する。
- `DisplayManagerService` は trusted virtual display でない場合、この request を無視する。
- WindowManager app-compat path は display ignore state を参照し、orientation / aspect ratio / fullscreen behavior に影響する。
- 該当 path に targetSdkVersion 36 gate は見つからない。

<a id="期待挙動マトリクス"></a>

#### 期待挙動の比較

| 条件 | 期待挙動 |
| --- | --- |
| References section / documentation pointer only | 独立 runtime behavior change ではない。 |
| Companion app streaming reference / relevant background | 親項目の projection model を理解する背景資料。正しい参照先は `source.android.com/docs/core/permissions/app-streaming`。 |
| Android 16 / targetSdkVersion 35 / local physical display | References 起因の runtime change はない。 |
| Android 16 / targetSdkVersion 36 / local physical display | 同上。targetSdkVersion 36 だけでは変わらない。 |
| Android 16 / targetSdkVersion 35 / projected by virtual device owner | 親項目の projection / override 条件で影響し得る。 |
| Android 16 / targetSdkVersion 36 / projected by virtual device owner | targetSdkVersion 35 と同様。 |
| Android 16 / companion app streaming flow | trusted / privileged virtual device owner projection として親項目の影響条件になり得る。 |
| Android 16 / ordinary app without virtual device owner privilege | 同じ override を任意には使えない。 |
| Android 16 / selected virtual device with overrides enabled | orientation / aspect ratio / resizability restrictions が無視され得る。 |
| Android 16 / app projected to PC / VR / car / Chromebook | large screen / external display UI QA が必要。 |
| Android 15 / targetSdkVersion 36 | Android 16 References section 起因の change はない。親項目関連 API の enablement は別途確認。 |
| app reads reference documentation and migrates to adaptive layouts | recommended。 |
| app ignores projection guidance and continues relying on phone-only assumptions | projection 環境で高リスク。 |

<a id="テスト観点"></a>

#### 検証観点

- References section が independent runtime change ではないこと。
- companion app streaming documentation の参照先が有効か。
- Android 16 / targetSdkVersion 35 と 36 の比較。
- local physical display と virtual device owner projection の比較。
- trusted / privileged virtual device owner の有無。
- selected virtual device override enabled / disabled。
- PC / VR / car infotainment / Chromebook / large display projection。
- orientation / aspect ratio / resizability restriction respected / ignored。
- WindowMetrics / Configuration / DisplayInfo / resources qualifier changes。
- screenshot / screen recording による layout clipping / stretching / letterboxing / pillarboxing 確認。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](virtual-device-owner-overrides-references.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
