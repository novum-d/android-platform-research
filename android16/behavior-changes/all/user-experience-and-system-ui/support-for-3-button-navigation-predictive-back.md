

# Support for 3-button navigation 調査レポート

## 結論と対応

予測型戻るへ正しく移行したアプリでは、3ボタンの戻る長押しで予告アニメーションを使える。 3ボタン基礎入力経路はr36にもある。r4はShell側のcallback/WM transition処理を拡張し、manifest既定trueのrollout flagを除去。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium-High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 3-button navigation mode を Android 16 QA matrix に追加する。
- Back button の short press と long press を別テストとして記録する。
- targetSdkVersion 36 化時に `android:enableOnBackInvokedCallback` の effective value を確認する。

### 主な未確認・制約

- 当初調査では実機UIの録画を実施していない。Pixel・OEMランチャーの表示やAndroidX・Navigation・Composeの具体挙動は、AOSPのSystemUI・Shellだけでは保証できない。
- 製品SystemUI/Launcher・AndroidX/Compose/Navigationの実動作と画面録画は未実施。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16、3ボタンnavigation、アプリが予測型戻る対応済み。 3-button navigation+long press、アプリcallbackが有効、system animationの対象flow。target36はアプリ側既定値に関係するが、3ボタンsupport自体の必須条件ではない。

### OS更新・targetSdkVersion・Compat条件

3-button navigation+long press、アプリcallbackが有効、system animationの対象flow。target36はアプリ側既定値に関係するが、3ボタンsupport自体の必須条件ではない。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 3-button navigation mode を Android 16 QA matrix に追加する。
- Back button の short press と long press を別テストとして記録する。
- targetSdkVersion 36 化時に `android:enableOnBackInvokedCallback` の effective value を確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android 15 r36にもSystemUIのBackボタン長押し入力とShellのEDGE_NONEによる非gesture開始経路がある。アプリ側の予測型戻る既定有効化にはtarget>35に加えてrolloutフラグの条件が残り、製品版の3ボタン表示は未確認。
- 比較先・旧target（35）の期待挙動: Android16／targetSdkVersion 35でもアプリが予測型戻るを明示的に有効化し、3ボタン長押し・対応system animationの条件を満たせば予告表示の対象になり得る。target35だけではアプリのmanifest未指定時に既定有効にならない。
- 比較先・新target（36）の期待挙動: Android16／targetSdkVersion 36ではmanifest未指定時にアプリ側が既定有効となるが、明示opt-outは優先される。実表示には3ボタン入力、対応flow、SystemUI／Shellの実効状態が必要で、35との差は主にアプリ側の既定値である。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 当初調査では実機UIの録画を実施していない。Pixel・OEMランチャーの表示やAndroidX・Navigation・Composeの具体挙動は、AOSPのSystemUI・Shellだけでは保証できない。
- 製品SystemUI/Launcher・AndroidX/Compose/Navigationの実動作と画面録画は未実施。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Support for 3-button navigation](https://developer.android.com/about/versions/16/behavior-changes-all#three-button-predictive-back)
- 検証対象の説明: 予測型戻るへ正しく移行したアプリでは、3ボタンの戻る長押しで予告アニメーションを使える。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `packages/SystemUI/src/com/android/systemui/navigationbar/views/buttons/KeyButtonView.java` — `mCheckLongPress|FLAG_LONG_PRESS|isButtonInPredictiveBack|onBackAction`。3ボタンの長押し入力とSystemUI連携。
- `platform/frameworks/base` / `libs/WindowManager/Shell/src/com/android/wm/shell/back/BackAnimationController.java` — `swipeEdge == EDGE_NONE|predictiveBackStopKeycodeBackForwarding|3-button-nav`。EDGE_NONE非gesture開始とcallback/animation経路。
- `platform/frameworks/base` / `core/java/com/android/internal/pm/pkg/parsing/ParsingPackageUtils.java` — `setOnBackInvokedCallbackEnabled|targetSdk > Build.VERSION_CODES.VANILLA_ICE_CREAM`。target36でアプリ側predictive back既定true。3ボタン機能自体のgateとは別。

### 差分解釈

3ボタン基礎入力経路はr36にもある。r4はShell側のcallback/WM transition処理を拡張し、manifest既定trueのrollout flagを除去。

比較元で確認した挙動: Android 15 r36にもSystemUIのBackボタン長押し入力とShellのEDGE_NONEによる非gesture開始経路がある。アプリ側の予測型戻る既定有効化にはtarget>35に加えてrolloutフラグの条件が残り、製品版の3ボタン表示は未確認。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「3-button navigation+long press、アプリcallbackが有効、system animationの対象flow。target36はアプリ側既定値に関係するが、3ボタンsupport自体の必須条件ではない。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

当初調査では実機UIの録画を実施していない。Pixel・OEMランチャーの表示やAndroidX・Navigation・Composeの具体挙動は、AOSPのSystemUI・Shellだけでは保証できない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

予測型戻るへ正しく移行したアプリでは、3ボタンの戻る長押しで予告アニメーションを使える。 3ボタン基礎入力経路はr36にもある。r4はShell側のcallback/WM transition処理を拡張し、manifest既定trueのrollout flagを除去。 信頼度はMedium-High。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [Support for 3-button navigation 調査レポートの要約](../../../summaries/all/user-experience-and-system-ui/support-for-3-button-navigation-predictive-back-summary.md)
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
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- packages/SystemUI/src/com/android/systemui/navigationbar/views/buttons/KeyButtonView.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- libs/WindowManager/Shell/src/com/android/wm/shell/back/BackAnimationController.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/java/com/android/internal/pm/pkg/parsing/ParsingPackageUtils.java
```

## 所有者の判断

最終優先度:
- Critical / High / Medium / Low

顧客通知要否（Customer Communication Required）:
- Yes / No / Monitor

推奨アクション採用判断（Action Decision）:
- Adopt / Defer / Not applicable / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: Medium-High → Medium-High。
- 今回の差分解釈: 3ボタン基礎入力経路はr36にもある。r4はShell側のcallback/WM transition処理を拡張し、manifest既定trueのrollout flagを除去。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 では、3-button navigation mode でも Back button の長押しにより predictive back animation が開始される。これにより、ユーザーは gesture navigation と同様に、Back 操作が home、別 task、前 activity などどこへ遷移するかを preview できる。

この変更は `behavior-changes-all` の項目であり、3-button navigation support 自体は targetSdkVersion 36 専用ではない。ただし、predictive back animation が表示されるにはアプリ側が predictive back に移行済みである必要がある。Android 16 r4 の AOSP では targetSdkVersion 36 以上の application で `enableOnBackInvokedCallback` が既定 true になるため、target 36 化により「3-button long-press predictive back の対象になる flow」が増える可能性がある。

顧客向けには、「Android 16 へ OS アップデートしただけの影響」「targetSdkVersion 36 化で predictive back が既定有効になる影響」「3-button navigation の長押し時だけに見える UX」を混ぜずに説明する必要がある。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium-High

#### 最初に確認する対応候補

- 3-button navigation mode を Android 16 QA matrix に追加する。

- Back button の short press と long press を別テストとして記録する。

- targetSdkVersion 36 化時に `android:enableOnBackInvokedCallback` の effective value を確認する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 当初調査では実機UIの録画を実施していない。Pixel・OEMランチャーの表示やAndroidX・Navigation・Composeの具体挙動は、AOSPのSystemUI・Shellだけでは保証できない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `OS_UPDATE_ALL_APPS`

補足:
- 公式文書は `behavior-changes-all` に掲載され、Android 16 の 3-button navigation mode で predictive back animation をサポートする OS / SystemUI / WM Shell 側の変更として説明している。
- ただし実際に animation が見えるには、アプリ / Activity が predictive back に移行済みであること、または `android:enableOnBackInvokedCallback` が有効であることが必要になる。
- Android 16 r4 の AOSP では application-level `enableOnBackInvokedCallback` の既定値が `targetSdk > VANILLA_ICE_CREAM`、つまり targetSdkVersion 36 以上で true になる。これは「3-button navigation support」自体の gate ではなく、predictive back 有効化条件の一部として分けて扱う。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 へ OS アップデートしただけで 3-button long-press predictive back の OS 機能は存在するか | Yes | SystemUI / LauncherProxy / WM Shell に `KEYCODE_BACK` long press と `EDGE_NONE` predictive back animation 経路がある。 |
| targetSdkVersion 36 が必須か | No, but important | 3-button support 自体は all-apps OS behavior。ただし target 36 以上では `enableOnBackInvokedCallback` が既定で true になり、predictive back 有効化条件を満たしやすい。 |
| targetSdkVersion 35 app でも影響するか | Conditional Yes | manifest で predictive back を有効化している、または AndroidX などで適切に移行済みの場合、Android 16 の 3-button long-press animation 対象になり得る。 |
| gesture navigation の挙動変更か | No | 本項目は 3-button navigation mode で Back button 長押しに predictive back preview を追加するもの。gesture navigation の predictive back とは入力経路が異なる。 |
| short press Back が変わるか | Mostly No | 公式文書は long-press Back を animation trigger として説明する。short press は通常の Back commit として扱う。 |
| Compat Change ID が関係するか | No evidence found | 該当する compat framework Change ID は確認できない。関連 gate は manifest 属性、target SDK default、SystemProperties、aconfig flag。 |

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
- Androidバージョン: Android 16 以上。
- Navigation mode: 3-button navigation。
- User action: Back button long press。
- App state: app / Activity が predictive back に移行済み、または `OnBackInvokedCallback` / AndroidX integration / manifest 設定により predictive back が有効。
- Animation target: system animation がサポートする back-to-home、cross-task、cross-activity などの flow。

targetSdkVersion 条件:
- 3-button navigation support 自体は targetSdkVersion 36 専用ではない。
- Android 16 r4 の package parsing では、application-level `enableOnBackInvokedCallback` の default が `targetSdk > Build.VERSION_CODES.VANILLA_ICE_CREAM` であり、targetSdkVersion 36 以上では predictive back が既定で有効になる。
- targetSdkVersion 35 でも manifest で明示的に有効化していれば対象になり得る。
- targetSdkVersion 36 でも manifest / Activity で `android:enableOnBackInvokedCallback="false"` を指定すれば predictive back は無効化される。

Compat framework:
- Change ID: 確認できない。
- 変更名: N/A。
- 既定状態: N/A。
- Force-enable / force-disable: N/A。

Aconfig / flags:
- `com.android.window.flags.predictive_back_priority_system_navigation_observer`
  - `PRIORITY_SYSTEM_NAVIGATION_OBSERVER` の predictive back API extension。
  - Android 16 r4 では public API surface で `PRIORITY_SYSTEM_NAVIGATION_OBSERVER` が flag annotation なしに見える。
- `com.android.window.flags.predictive_back_stop_keycode_back_forwarding`
  - description: app が `enableOnBackInvokedCallback=true` の場合、`KEYCODE_BACK` forwarding を止める。
  - 3-button / hardware Back の predictive back integration と関連する。

分類信頼度:
- Medium-High

分類根拠:
- 公式文書ページ: `behavior-changes-all` の `Support for 3-button navigation`。
- AOSP implementation: SystemUI が Back button long press を `KEYCODE_BACK` + `FLAG_LONG_PRESS` として扱い、LauncherProxy / WM Shell の `BackAnimationController` が `EDGE_NONE` input として predictive back animation を開始できる。
- targetSdk nuance: AOSP package parser に target 36 以上で predictive back default enable となる default 値があるため、OS update impact と targetSdkVersion 36 impact を分離する必要がある。

<a id="expected-behavior-matrix"></a>

#### 期待挙動の比較

<a id="os--targetsdkversion-matrix"></a>

##### OS・targetSdkVersionによる比較

| 条件 | 期待挙動 | 補足 |
| --- | --- | --- |
| Android 16 / targetSdkVersion 35 | 3-button long-press predictive back can appear if app explicitly enables / migrates to predictive back. | target 35 does not default-enable app-level predictive back in Android 16 parser. |
| Android 16 / targetSdkVersion 36 | 3-button long-press predictive back can appear; application-level predictive back defaults to enabled unless overridden. | target 36 increases exposure but is not the OS feature gate. |
| Android 15 / targetSdkVersion 36 | Predictive back exists, but official 3-button long-press support is Android 16 behavior. | Android 15 r36 has target 36 default-enable code behind a flag; compare on real build if needed. |
| Android 16 / gesture navigation | Existing predictive back gesture path; not the focus of this item. | Edge swipe path uses `EDGE_LEFT` / `EDGE_RIGHT`. |
| Android 16 / 3-button navigation | Long-press Back can enter predictive back path using `EDGE_NONE`. | Official behavior target. |

<a id="detailed-condition-matrix"></a>

##### 詳細な条件別比較

| 条件 | Expected impact |
| --- | --- |
| Android 16 / targetSdkVersion 35 / 3-button navigation | Conditional impact if predictive back enabled. |
| Android 16 / targetSdkVersion 36 / 3-button navigation | Conditional impact; target 36 default enables application predictive back. |
| Android 16 / targetSdkVersion 35 / gesture navigation | Gesture predictive back behavior; not a new 3-button behavior. |
| Android 16 / targetSdkVersion 36 / gesture navigation | Gesture predictive back behavior plus target 36 default enablement. |
| Android 16 / 3-button navigation / short press Back | Normal Back commit path; no long-press preview expectation. |
| Android 16 / 3-button navigation / long press Back | Predictive back preview / animation may start. |
| Android 16 / app properly migrated to predictive back | Eligible for system predictive back animation where destination is animatable. |
| Android 16 / app not migrated to predictive back | May fall back to legacy / callback behavior; animation not guaranteed. |
| Android 16 / `android:enableOnBackInvokedCallback=true` | OnBackInvoked path enabled; eligible for predictive back. |
| Android 16 / `android:enableOnBackInvokedCallback=false` | Predictive back disabled for that scope; 3-button animation should not be expected. |
| Android 16 / OnBackInvokedCallback registered | App callback participates; custom callback may affect animation / commit. |
| Android 16 / no OnBackInvokedCallback | System default callback may apply if predictive back is enabled; otherwise legacy path. |
| Android 16 / AndroidX OnBackPressedDispatcher integration | Relevant but outside AOSP; verify with AndroidX version and official guide. |
| Android 16 / Jetpack Navigation back stack | Relevant through AndroidX; verify with Jetpack Navigation version. |
| Android 16 / Compose BackHandler / Navigation Compose | Relevant through AndroidX Compose; verify with Jetpack docs / runtime. |
| Android 16 / back-to-home predictive animation | Supported when WM returns `TYPE_RETURN_TO_HOME` and Shell has runner. |
| Android 16 / cross-task predictive animation | Supported when WM returns `TYPE_CROSS_TASK` and Shell has runner. |
| Android 16 / cross-activity predictive animation | Supported when WM returns `TYPE_CROSS_ACTIVITY` and Shell has runner. |
| Android 16 / custom back handling | Risk: callback-only path or preview destination mismatch. |
| Android 16 / custom activity transition | System preview phase may be system-controlled; custom transition applies after commit where supported. |
| Android 16 / multiple activities | Higher test priority for cross-activity preview. |
| Android 16 / deep link entry point | Test preview destination from each entry point. |
| Android 15 / targetSdkVersion 36 | Use as baseline; 3-button support should not be assumed identical to Android 16. |
| app tests only gesture navigation | Gap: misses 3-button long-press behavior. |
| app tests both gesture and 3-button navigation | Recommended. |

<a id="developer-impact"></a>

#### 開発者への影響

<a id="影響対象who-is-affected"></a>

##### 影響対象

- predictive back に移行済みのアプリ。
- predictive back 未移行だが targetSdkVersion 36 化で default enable になるアプリ。
- `OnBackInvokedCallback` を使うアプリ。
- AndroidX Activity / `OnBackPressedDispatcher` を使うアプリ。
- Jetpack Navigation を使うアプリ。
- Navigation Compose / Compose `BackHandler` を使うアプリ。
- custom back handling を持つアプリ。
- multi-activity app。
- custom activity transition / custom animation を持つアプリ。
- deep link / notification / launcher shortcut から複数 entry point を持つアプリ。
- task / affinity / cross-task navigation に依存するアプリ。
- 3-button navigation ユーザーを QA 対象にしていないアプリ。
- back-to-home / cross-task / cross-activity animation の UX regression を避けたいアプリ。

##### 低影響または非影響になりやすいケース

- Android 15 以下で実行されるアプリ。
- gesture navigation のみを対象にしたテストケース。ただし 3-button ユーザー影響は別途残る。
- predictive back を無効化している Activity。
- `android:enableOnBackInvokedCallback="false"` を指定している app / Activity。
- simple single-activity app で system default back behavior に従い、preview destination が明確な flow。
- Back animation が support されない flow で WM が `TYPE_CALLBACK` に fallback するケース。

##### 顧客向け説明で混ぜてはいけない点

- Android 16 OS update:
  - 3-button navigation に long-press predictive back support が追加される。
- targetSdkVersion 36 化:
  - `enableOnBackInvokedCallback` が application default で true になり、predictive back 対象になる可能性が上がる。
- 3-button navigation:
  - long-press Back が preview trigger。short press Back と同じではない。
- 予測型「戻る」 migration:
  - `OnBackInvokedCallback` / AndroidX migration / manifest setting が必要。
- system animation:
  - back-to-home / cross-task / cross-activity が対象だが、すべての custom back flow が system animation になるわけではない。

### 対応と検証

<a id="recommended-action-candidates"></a>

#### 対応候補

- 3-button navigation mode を Android 16 QA matrix に追加する。
- Back button の short press と long press を別テストとして記録する。
- targetSdkVersion 36 化時に `android:enableOnBackInvokedCallback` の effective value を確認する。
- legacy `Activity#onBackPressed()` / `KEYCODE_BACK` interception を棚卸しする。
- AndroidX Activity / AppCompat / Navigation / Compose Navigation の predictive back 対応 version を確認する。
- multi-activity、deep link、notification entry、cross-task return、custom transition の preview destination を確認する。
- system animation が出るべき flow と app callback-only に fallback してよい flow を設計上区別する。
- screen recording / manual UX verification で animation start、cancel、commit、destination を記録する。
- `dumpsys activity`、WM Shell tracing、logcat、Perfetto で unexpected destination / duplicate callback / stale preview を調査できるようにする。

<a id="test-matrix"></a>

#### 検証の比較表

| 観点 | 確認内容 |
| --- | --- |
| Android 15 / targetSdkVersion 35 | baseline Back behavior。 |
| Android 16 / targetSdkVersion 35 | OS update のみで 3-button long-press animation が出る条件。 |
| Android 16 / targetSdkVersion 36 | target 36 default enable による差分。 |
| Android 15 / targetSdkVersion 36 | Android 16 との差分が OS feature か target default かを分離。 |
| 3-button navigation mode | Back button long press preview。 |
| gesture navigation mode | edge swipe predictive back baseline。 |
| short press Back | 通常 commit と regression。 |
| long press Back | preview start / progress / cancel / commit。 |
| predictive back opt-in / migrated state | manifest / AndroidX / callback 状態。 |
| `android:enableOnBackInvokedCallback=true` | OnBackInvoked path が有効か。 |
| `android:enableOnBackInvokedCallback=false` | predictive animation が抑制されるか。 |
| OnBackInvokedCallback registered / unregistered | callback ordering / duplicate invocation。 |
| AndroidX OnBackPressedDispatcher | AOSP 外 evidence として library version 別に確認。 |
| Jetpack Navigation back stack | expected destination preview。 |
| Compose BackHandler / Navigation Compose | callback と animation の整合。 |
| back-to-home animation | app exit / task to home preview。 |
| cross-task animation | previous task preview。 |
| cross-activity animation | previous activity preview。 |
| custom back handling | callback-only fallback / unexpected destination。 |
| custom activity transition | preview phase と commit transition の差。 |
| multiple activity flow | Activity stack navigation。 |
| deep link entry flow | entry point ごとの Back destination。 |
| accessibility / touch exploration | long-press interaction との相互作用があれば確認。 |
| tracing | logcat / dumpsys / WM Shell tracing / Perfetto。 |

<a id="evidence-gaps--limits"></a>

#### 不足している根拠と制約

- AndroidX Activity、Jetpack Navigation、Compose BackHandler の具体挙動は AOSP ではなく Jetpack library 側の evidence が必要。
- Pixel Launcher / OEM launcher の visual behavior は AOSP SystemUI / Shell evidence だけでは完全には保証できない。
- Android 15 実機での targetSdkVersion 36 比較は、build に含まれる predictive back flags の状態に依存する可能性がある。
- 本調査では実機 UI recording は実施していない。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statements"></a>

##### 原文

調査対象の公式文書は、2026-07-05 時点で以下を述べている。

- Android 16 brings predictive back support to the 3-button navigation for apps that have properly migrated to predictive back.
- Long-pressing the back button initiates a predictive back animation, giving you a preview of where the back swipe takes you.
- This behavior applies across all areas of the system that support predictive back animations, including the system animations: back-to-home, cross-task, and cross-activity.
- The predictive back animations in 3-button navigation mode.

<a id="公式文書との差分documentation-drift"></a>

##### 公式文書との差分

依頼時の Original statements と、調査開始時に確認した公式本文に実質差分は見つからない。

関連する predictive back guide では、Android 15 以降は back-to-home / cross-task / cross-activity の system animation が developer option なしで表示されること、サポートには AndroidX `OnBackPressedCallback` / platform `OnBackInvokedCallback` への移行が必要であること、`android:enableOnBackInvokedCallback="false"` で opt-out できることが説明されている。

<a id="aosp-evidence"></a>

#### AOSP根拠

<a id="aosp-checkout-hygiene"></a>

##### AOSPチェックアウトの状態確認

`frameworks-base` evidence 使用前に以下を確認した。

- `git -C frameworks-base status --short`: clean
- `git -C frameworks-base tag --list android-15.0.0_r36`: exists
- `git -C frameworks-base tag --list android-16.0.0_r4`: exists

ローカル working tree の未コミット変更は `frameworks-base` にはなく、本調査の AOSP evidence は明示 tag から取得した。

<a id="evidence-1-3-button-back-long-press-is-represented-as-keycode_back-with-long-press-flag"></a>

##### 根拠1：3ボタンの戻る操作の長押しは、長押しフラグ付きのKEYCODE_BACKで表される

Reviewed source:
- `frameworks-base/packages/SystemUI/src/com/android/systemui/navigationbar/views/buttons/KeyButtonView.java`
- `frameworks-base/packages/SystemUI/src/com/android/systemui/navigationbar/views/NavigationBar.java`

Relevant symbols / entry points:
- `KeyButtonView.mCheckLongPress`
- `KeyButtonView.performAccessibilityActionInternal`
- `KeyButtonView.sendEvent(int action, int flags, long when)`
- `NavigationBar.onLongClick(...)`

Android 16の調査対象動作:
- Back button long press sends `KeyEvent.ACTION_DOWN` with `KeyEvent.FLAG_LONG_PRESS`.
- `sendEvent()` creates a `KeyEvent` with:
  - key code: `KEYCODE_BACK`
  - repeat count: `1` when `FLAG_LONG_PRESS` is set
  - flags: `FLAG_FROM_SYSTEM | FLAG_VIRTUAL_HARD_KEY`
  - display ID set when available
- `NavigationBar` explicitly handles Back long press and calls `keyButtonView.sendEvent(KeyEvent.ACTION_DOWN, KeyEvent.FLAG_LONG_PRESS)`.

差分解釈:
- This code path establishes the input-side signal for 3-button long press Back.
- Android 15 baseline already injected long-press `KEYCODE_BACK`; Android 16 changes around LauncherProxy / Shell determine whether that signal can drive predictive back animation.

Why relevant:
- The official behavior says long-pressing the back button initiates predictive back animation. This code is the SystemUI nav bar source of the long-press Back input.

<a id="evidence-2-launcher--systemui-proxy-passes-keycode_back-events-into-backanimation-with-edge_none"></a>

##### 根拠2：LauncherとSystemUIのプロキシは、KEYCODE_BACKイベントをEDGE_NONE付きでBackAnimationへ渡す

Reviewed source:
- `frameworks-base/packages/SystemUI/shared/src/com/android/systemui/shared/recents/ISystemUiProxy.aidl`
- `frameworks-base/packages/SystemUI/src/com/android/systemui/LauncherProxyService.java`
- `frameworks-base/core/java/android/window/BackEvent.java`

Relevant symbols / entry points:
- `ISystemUiProxy.onBackEvent(in KeyEvent keyEvent, int displayId)`
- `LauncherProxyService.onBackEvent(...)`
- `BackEvent.EDGE_NONE`

Android 16の調査対象動作:
- `ISystemUiProxy.onBackEvent` documentation states that SystemUI may use non-null `KeyEvent` to show a predictive back animation.
- `LauncherProxyService.onBackEvent()` passes the event into `mBackAnimation.onBackMotion(..., EDGE_NONE, displayId)`.
- `BackEvent.EDGE_NONE` is documented as the case where back was not triggered by an edge swipe, including 3-button navigation and hardware Back.

Android 15の基準動作:
- The AIDL method existed as a generic back key event callback, but Android 16 changes its signature / documentation to include `displayId` and explicitly mention predictive back animation use.

差分解釈:
- Changed condition / changed integration path: Android 16 makes a non-gesture Back event usable as predictive back input (`EDGE_NONE`), which is the essential 3-button navigation bridge.

Why relevant:
- This directly maps the 3-button long-press Back input to the predictive back animation system without confusing it with gesture navigation edge-swipe input.

<a id="evidence-3-shell-backanimation-starts-system-animation-and-handles-3-button-edge_none-path"></a>

##### 根拠3：ShellのBackAnimationはシステムアニメーションを開始し、3ボタン操作のEDGE_NONE経路を処理する

Reviewed source:
- `frameworks-base/libs/WindowManager/Shell/src/com/android/wm/shell/back/BackAnimationController.java`
- `frameworks-base/libs/WindowManager/Shell/src/com/android/wm/shell/back/ShellBackAnimationRegistry.java`

Relevant symbols / entry points:
- `BackAnimationController.startBackNavigation(...)`
- `BackAnimationController.onBackNavigationInfoReceived(...)`
- `BackAnimationController.startSystemAnimation()`
- `BackAnimationController.shouldTriggerCloseTransition()`
- `ShellBackAnimationRegistry`

Android 16の調査対象動作:
- `BackAnimationController` calls `ActivityTaskManager.startBackNavigation(...)` to obtain `BackNavigationInfo`.
- If a system animation is available, it starts the registered `BackAnimationRunner`.
- `shouldTriggerCloseTransition()` returns true for:
  - `TYPE_RETURN_TO_HOME`
  - `TYPE_CROSS_TASK`
  - `TYPE_CROSS_ACTIVITY`
- In `startSystemAnimation()`, Android 16 has an explicit comment that `onBackStarted` is dispatched so `WindowOnBackInvokedDispatcher` can intercept touch events while active, and that this is used for 3-button-nav predictive back cases.
- `ShellBackAnimationRegistry` registers animation runners for `TYPE_CROSS_ACTIVITY`, `TYPE_CROSS_TASK`, `TYPE_DIALOG_CLOSE`, and `TYPE_RETURN_TO_HOME`.

差分解釈:
- Added / changed behavior: Android 16 Shell side is prepared to drive predictive back animation even when `BackEvent` edge is `EDGE_NONE`, which covers 3-button navigation and hardware Back.

Why relevant:
- This is the animation-side evidence for the official statement that 3-button navigation supports predictive back animations across system animation areas.

<a id="evidence-4-wm-backnavigationcontroller-chooses-back-to-home-cross-task-and-cross-activity-types"></a>

##### 根拠4：WMのBackNavigationControllerは、ホーム・別タスク・別Activityへの遷移種別を選択する

Reviewed source:
- `frameworks-base/services/core/java/com/android/server/wm/BackNavigationController.java`

Relevant symbols / entry points:
- `BackNavigationController.startBackNavigation(...)`
- `BackNavigationInfo.TYPE_RETURN_TO_HOME`
- `BackNavigationInfo.TYPE_CROSS_TASK`
- `BackNavigationInfo.TYPE_CROSS_ACTIVITY`
- `BackNavigationInfo.TYPE_CALLBACK`

Android 16の調査対象動作:
- `startBackNavigation()` returns null if predictive back is disabled or no valid focused window / callback exists.
- If the focused window has callback info, the controller calculates previous destination and chooses:
  - `TYPE_CROSS_ACTIVITY` when returning to a previous Activity in the current task and conditions are animatable.
  - `TYPE_RETURN_TO_HOME` when the previous task is home.
  - `TYPE_CROSS_TASK` when returning to a previous non-home task and conditions are animatable.
  - `TYPE_CALLBACK` fallback when prediction / animation is not safe.
- It sets `prepareAnimation` only for supported types when the `BackAnimationAdapter` reports the type as animatable.

Android 15の基準動作:
- Predictive back existed, but the Android 16 item adds 3-button long-press entry into this animation path.

差分解釈:
- The WM path confirms the official list of system animation categories. It also shows that some flows fall back to callback-only behavior and therefore may not show a full system preview.

Why relevant:
- This code determines the actual preview destination and separates system-controlled animation from app callback-only back handling.

<a id="evidence-5-app--activity-predictive-back-enablement-is-controlled-by-manifest-and-target-default"></a>

##### 根拠5：アプリとActivityの予測型「戻る」の有効化は、Manifestと対象SDKの既定値で制御される

Reviewed source:
- `frameworks-base/core/res/res/values/attrs_manifest.xml`
- `frameworks-base/core/java/com/android/internal/pm/pkg/parsing/ParsingPackageUtils.java`
- `frameworks-base/core/java/com/android/internal/pm/pkg/component/ParsedActivityUtils.java`
- `frameworks-base/core/java/android/content/pm/ApplicationInfo.java`
- `frameworks-base/core/java/android/content/pm/ActivityInfo.java`
- `frameworks-base/core/java/android/window/WindowOnBackInvokedDispatcher.java`
- `frameworks-base/core/java/android/app/Activity.java`

Relevant symbols / entry points:
- `android:enableOnBackInvokedCallback`
- `ApplicationInfo.PRIVATE_FLAG_EXT_ENABLE_ON_BACK_INVOKED_CALLBACK`
- `ActivityInfo.PRIVATE_FLAG_ENABLE_ON_BACK_INVOKED_CALLBACK`
- `ActivityInfo.PRIVATE_FLAG_DISABLE_ON_BACK_INVOKED_CALLBACK`
- `WindowOnBackInvokedDispatcher.isOnBackInvokedCallbackEnabled(...)`
- `Activity.onCreate()` default back callback registration

Android 16の調査対象動作:
- `attrs_manifest.xml` defines `enableOnBackInvokedCallback` for application and activity.
- Application parsing uses default:
  - `targetSdk > Build.VERSION_CODES.VANILLA_ICE_CREAM`
  - Therefore targetSdkVersion 36+ defaults to predictive back enabled unless overridden.
- Activity parsing records explicit enable / disable when the activity attribute is set.
- `WindowOnBackInvokedDispatcher.isOnBackInvokedCallbackEnabled(...)` first respects Activity-level explicit value, then Application-level value.
- `Activity.onCreate()` registers a default system callback when `isOnBackInvokedCallbackEnabled(this)` is true.

Android 15の基準動作:
- Android 15 r36 also contains code to default-enable predictive back for target SDK 36 behind `Flags.predictiveBackDefaultEnableSdk36()`.
- Android 16 r4 has direct `targetSdk > VANILLA_ICE_CREAM` default in the parser.

差分解釈:
- Changed default / condition: targetSdkVersion 36 can change whether the app is considered predictive-back-enabled by default.
- This is not the 3-button support gate itself, but it is a major applicability condition for whether an app is "properly migrated to predictive back" in practice.

Why relevant:
- The official statement includes "apps that have properly migrated to predictive back." This source determines whether platform back handling uses OnBackInvoked / predictive back instead of legacy `KEYCODE_BACK` / `onBackPressed`.

<a id="evidence-6-api-surface-supports-onback-and-observer-path"></a>

##### 根拠6：API定義はOnBackとオブザーバーの経路に対応する

Reviewed source:
- `frameworks-base/core/api/current.txt`

Relevant API surface:
- `android.R.attr.enableOnBackInvokedCallback`
- `android.window.OnBackInvokedCallback`
- `android.window.OnBackInvokedDispatcher`
- `android.window.OnBackAnimationCallback`
- `OnBackInvokedDispatcher.PRIORITY_SYSTEM_NAVIGATION_OBSERVER`
- `BackEvent.EDGE_NONE`

Android 16の調査対象動作:
- `PRIORITY_SYSTEM_NAVIGATION_OBSERVER` is public in `current.txt` without flagged annotation.
- `BackEvent` includes the non-edge-swipe case through `EDGE_NONE`, described in source as 3-button / hardware Back.

差分解釈:
- API exposure supports the platform mechanism used to observe / route predictive back for non-gesture Back cases.

<a id="evidence-7-tests-cover-backnavigationinfo-types-and-shell-back-tests"></a>

##### 根拠7：テストではBackNavigationInfoの種別とShellの戻る操作を確認する

Reviewed source:
- `frameworks-base/services/tests/wmtests/src/com/android/server/wm/BackNavigationControllerTests.java`
- `frameworks-base/libs/WindowManager/Shell/src/com/android/wm/shell/back/TEST_MAPPING`
- `frameworks-base/packages/SystemUI/multivalentTests/src/com/android/systemui/navigationbar/views/buttons/KeyButtonViewTest.java`

Relevant tests:
- `backNavInfo_HomeWhenBackToLauncher()`: expects `TYPE_RETURN_TO_HOME` and animation scheduled.
- `backTypeCrossTaskWhenBackToPreviousTask()`: expects `TYPE_CROSS_TASK`.
- `backTypeCrossActivityWhenBackToPreviousActivity()`: expects `TYPE_CROSS_ACTIVITY`.
- `preparesForBackToHome()`: verifies back-to-home preparation and callback fallback under conditions.
- `TEST_MAPPING` includes `WMShellUnitTests_shell_back` and `CtsWindowManagerDeviceBackNavigation_com_android_wm_shell_back`.
- `KeyButtonViewTest` verifies back long-press logging path with `KEYCODE_BACK`, `ACTION_DOWN`, `FLAG_LONG_PRESS`.

差分解釈:
- Tests verify the WM target type calculation and Shell back test coverage, but do not fully replace manual UX verification of 3-button long press animation on device.

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- Official documentation places this item under `Behavior changes: all apps`.
- Official documentation says Android 16 brings predictive back support to 3-button navigation for apps properly migrated to predictive back.
- Official documentation says long-pressing Back initiates predictive back animation.
- AOSP SystemUI injects Back long press as `KEYCODE_BACK` with `FLAG_LONG_PRESS`.
- AOSP `BackEvent.EDGE_NONE` explicitly covers 3-button navigation and hardware Back.
- AOSP LauncherProxy routes `onBackEvent(KeyEvent, displayId)` into `BackAnimation.onBackMotion(..., EDGE_NONE, displayId)`.
- AOSP Shell starts predictive back animation using `BackNavigationInfo`.
- AOSP WM computes `TYPE_RETURN_TO_HOME`, `TYPE_CROSS_TASK`, and `TYPE_CROSS_ACTIVITY`.
- AOSP package parser defaults application `enableOnBackInvokedCallback` to true when `targetSdk > VANILLA_ICE_CREAM`.
- No compat framework Change ID specific to this behavior was found.

<a id="observations"></a>

##### 観察

- The feature is best understood as two layers:
  - OS / SystemUI / Shell support for 3-button long-press predictive animation.
  - App / Activity eligibility for predictive back through manifest, target SDK default, or AndroidX migration.
- targetSdkVersion 36 does not create the 3-button feature, but it can make predictive back enabled by default, which can expose the app to the feature in more flows.
- If an app uses custom back handling that consumes back or disables `enableOnBackInvokedCallback`, the system may fall back to callback / legacy behavior and predictive animation may not be shown.
- Gesture navigation and 3-button navigation use different input edges:
  - gesture navigation: edge swipe (`EDGE_LEFT` / `EDGE_RIGHT`)
  - 3-button / hardware Back: non-edge-swipe (`EDGE_NONE`)

<a id="hypotheses"></a>

##### 仮説

- Pixel / AOSP Launcher3 / OEM launchers may differ in visual polish or availability of the 3-button long-press animation, because Launcher / SystemUI integration is productized.
- Apps targeting 36 that did not explicitly opt out may see more predictive back animation exposure than the same app targeting 35, because target 36 default enables `enableOnBackInvokedCallback`.
- Apps that only tested gesture navigation may miss regressions specific to long-press Back timing, cancellation, and preview destination in 3-button mode.

<a id="conclusions"></a>

##### 調査上の結論

- Primary classification is `OS_UPDATE_ALL_APPS`, with additional conditions: Android 16, 3-button navigation mode, long-press Back, predictive-back-enabled app/activity, and animatable back destination.
- Customer-facing explanation must not say "targetSdkVersion 36 alone adds 3-button predictive back." The OS feature is Android 16. target 36 mainly affects predictive back default enablement.
- Apps with custom back handling, multiple activities, custom transitions, deep links, and task-affinity behavior should test 3-button long-press Back explicitly.
- Apps not migrated to predictive back, or explicitly opting out with `android:enableOnBackInvokedCallback="false"`, should not be expected to show the Android 16 3-button predictive animation.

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
- https://developer.android.com/about/versions/16/behavior-changes-all#three-button-predictive-back

Page:
- Behavior changes: all apps

カテゴリ:
- User experience and system UI

セクション:
- Support for 3-button navigation

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-05

<a id="信頼度confidence"></a>

##### 信頼度

- Medium-High

理由:
- 公式文書、predictive back guide、AOSP SystemUI / WM Shell / Activity / package parser / API surface / tests を確認した。
- 3-button long-press Back から predictive back animation へ入る AOSP 経路と、back-to-home / cross-task / cross-activity type の根拠を確認した。
- 一方で Launcher / OEM launcher / SystemUI integration の一部は製品実装差を持ち得るため、Pixel / OEM 実機での UX verification は別途必要。

### 所有者の判断

<a id="human-decision-placeholder"></a>


最終優先度:
- Critical / High / Medium / Low

顧客通知要否（Customer Communication Required）:
- Yes / No / Monitor

推奨アクション採用判断（Action Decision）:
- Adopt / Defer / Not applicable / Further investigation required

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

[関連要約](../../../summaries/all/user-experience-and-system-ui/support-for-3-button-navigation-predictive-back-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change:
- Support for 3-button navigation

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

注記:

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 影響 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / 3-button | manifest 等で predictive back enabled なら対象。 |
| Android 16 / targetSdkVersion 36 / 3-button | target 36 default enable により対象になりやすい。 |
| Android 16 / gesture navigation | 既存の edge swipe predictive back path。 |
| Android 16 / 3-button / short press Back | 通常 Back。preview trigger は long press。 |
| Android 16 / 3-button / long press Back | predictive back animation が開始され得る。 |
| `android:enableOnBackInvokedCallback=false` | predictive back は無効化され、animation は期待しない。 |
| app not migrated | callback / legacy fallback の可能性。 |
| back-to-home / cross-task / cross-activity | WM / Shell が system animation type として扱う。 |

<a id="テスト観点test-matrix"></a>

#### 検証観点

| 観点 | 確認内容 |
| --- | --- |
| Android 15 / targetSdkVersion 35 | baseline。 |
| Android 16 / targetSdkVersion 35 | OS update + explicit predictive back enable。 |
| Android 16 / targetSdkVersion 36 | target 36 default enable。 |
| Android 15 / targetSdkVersion 36 | Android 16 との差分分離。 |
| 3-button navigation | long-press Back preview。 |
| gesture navigation | edge swipe predictive back baseline。 |
| `enableOnBackInvokedCallback=true/false` | animation eligibility。 |
| OnBackInvokedCallback | callback order / duplicate / cancel。 |
| AndroidX / Jetpack / Compose | library integration。 |
| back-to-home / cross-task / cross-activity | preview destination と commit。 |
| custom transition / multi-activity / deep link | unexpected destination / stale preview。 |
| tracing | logcat / dumpsys / WM Shell trace / Perfetto。 |

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-all#three-button-predictive-back
- 予測型「戻る」 guide: https://developer.android.com/guide/navigation/custom-back/predictive-back-gesture
- AOSP files:
  - `frameworks-base/packages/SystemUI/src/com/android/systemui/navigationbar/views/buttons/KeyButtonView.java`
  - `frameworks-base/packages/SystemUI/src/com/android/systemui/navigationbar/views/NavigationBar.java`
  - `frameworks-base/packages/SystemUI/shared/src/com/android/systemui/shared/recents/ISystemUiProxy.aidl`
  - `frameworks-base/packages/SystemUI/src/com/android/systemui/LauncherProxyService.java`
  - `frameworks-base/libs/WindowManager/Shell/src/com/android/wm/shell/back/BackAnimationController.java`
  - `frameworks-base/libs/WindowManager/Shell/src/com/android/wm/shell/back/ShellBackAnimationRegistry.java`
  - `frameworks-base/services/core/java/com/android/server/wm/BackNavigationController.java`
  - `frameworks-base/core/java/android/window/BackEvent.java`
  - `frameworks-base/core/java/android/window/WindowOnBackInvokedDispatcher.java`
  - `frameworks-base/core/java/com/android/internal/pm/pkg/parsing/ParsingPackageUtils.java`
  - `frameworks-base/core/api/current.txt`
- 差分解釈:
  - Android 16 の OS / Shell / SystemUI で 3-button / hardware Back を `EDGE_NONE` として predictive back animation path に接続する。
  - target 36 は `enableOnBackInvokedCallback` default enable の条件であり、3-button support 自体の唯一 gate ではない。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](support-for-3-button-navigation-predictive-back.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

<a id="推奨対応recommended-actions"></a>

#### 対応候補

- Android 16 の QA に 3-button navigation mode を追加する。
- short press Back と long press Back を分けて検証する。
- targetSdkVersion 36 化時に `android:enableOnBackInvokedCallback` の default / override を確認する。
- legacy `onBackPressed()` / `KEYCODE_BACK` interception を棚卸しする。
- AndroidX Activity / Navigation / Compose の predictive back 対応 version を確認する。
- back-to-home、cross-task、cross-activity、deep link entry の preview destination を screen recording で確認する。

</details>
