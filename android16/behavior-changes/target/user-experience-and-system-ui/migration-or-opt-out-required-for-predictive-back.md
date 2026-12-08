<a id="predictive-back-への移行または-opt-out-が必要---調査レポート"></a>

<a id="予測型戻る-への移行または-opt-out-が必要---調査レポート"></a>

# 予測型「戻る」への移行または適用除外が必要 - 調査レポート

## 結論と対応

Android16以降/target36以上で予測型戻るのsystem animationが既定有効、onBackPressed/KEYCODE_BACK配信が変わる。 既定条件変更。r36のpredictiveBackDefaultEnableSdk36 flagを外し、r4はtarget>35でmanifest default true。ViewRootImplのKEYCODE_BACK forwarding抑止は別flag依存。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- `onBackPressed`, `KEYCODE_BACK`, `dispatchKeyEvent`, `onKeyDown`, `onKeyUp` の back handling 利用箇所を棚卸しする。
- Android 16 / targetSdkVersion 36 で back-to-home、cross-task、cross-activity、dialog、nested navigation の挙動を確認する。
- back event を intercept している箇所は `OnBackInvokedCallback` または AndroidX の supported back navigation APIs に移行する。

### 主な未確認・制約

- 当初調査ではpredictive_back_stop_keycode_back_forwardingの製品版での既定状態を、ソース検索だけでは完全に追跡できていない。公式説明と確認済みのManifest既定値の根拠を、全製品ビルドの実測保証と区別する。
- 同flagの製品既定値とOEM/SystemUI/AndroidX/Composeの実表示は未検証。Mediumを維持する。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16以降でtarget36以上。 target36 default true、application/activity enableOnBackInvokedCallback=falseは明示opt-out。key forwardingはpredictiveBackStopKeycodeBackForwarding状態にも依存。

### OS更新・targetSdkVersion・Compat条件

target36 default true、application/activity enableOnBackInvokedCallback=falseは明示opt-out。key forwardingはpredictiveBackStopKeycodeBackForwarding状態にも依存。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- `onBackPressed`, `KEYCODE_BACK`, `dispatchKeyEvent`, `onKeyDown`, `onKeyUp` の back handling 利用箇所を棚卸しする。
- Android 16 / targetSdkVersion 36 で back-to-home、cross-task、cross-activity、dialog、nested navigation の挙動を確認する。
- back event を intercept している箇所は `OnBackInvokedCallback` または AndroidX の supported back navigation APIs に移行する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36ではmanifest未指定時のenableOnBackInvokedCallbackはtarget>35に加えpredictiveBackDefaultEnableSdk36フラグに依存する。明示true／false指定は保持され、Backをcallbackへ流す準備経路もあるため、比較元を常にlegacy入力だけとはしない。
- 比較先・旧target（35）の期待挙動: Android16 r4／targetSdkVersion 35ではmanifest未指定時は既定無効で、明示有効化していなければtarget36既定有効化の変更は受けない。明示trueの場合は予測型戻る経路となり、KEYCODE_BACKのforwardingは別フラグにも依存する。
- 比較先・新target（36）の期待挙動: Android16 r4／targetSdkVersion 36ではmanifest未指定時はrolloutフラグを条件とせず既定有効となる。application／activityの明示falseは一時opt-outとして残る。callback処理とKEYCODE_BACK配信抑止はpredictiveBackStopKeycodeBackForwarding等の実効状態にも依存し、製品での配信結果は未測定。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 当初調査ではpredictive_back_stop_keycode_back_forwardingの製品版での既定状態を、ソース検索だけでは完全に追跡できていない。公式説明と確認済みのManifest既定値の根拠を、全製品ビルドの実測保証と区別する。
- 同flagの製品既定値とOEM/SystemUI/AndroidX/Composeの実表示は未検証。Mediumを維持する。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Migration or opt-out required for predictive back](https://developer.android.com/about/versions/16/behavior-changes-16#predictive-back)
- 検証対象の説明: Android16以降/target36以上で予測型戻るのsystem animationが既定有効、onBackPressed/KEYCODE_BACK配信が変わる。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/com/android/internal/pm/pkg/parsing/ParsingPackageUtils.java` — `setOnBackInvokedCallbackEnabled|targetSdk > Build.VERSION_CODES.VANILLA_ICE_CREAM`。manifest未指定時のtarget36既定true。
- `platform/frameworks/base` / `core/java/android/window/WindowOnBackInvokedDispatcher.java` — `isOnBackInvokedCallbackEnabled|isOnBackInvokedCallbackEnabled\(\)`。application/activityの指定値を実windowで判定。
- `platform/frameworks/base` / `core/java/android/view/ViewRootImpl.java` — `doOnBackKeyEvent|predictiveBackStopKeycodeBackForwarding|FINISH_HANDLED|FINISH_NOT_HANDLED`。back callback選択と従来KEYCODE_BACK forwarding抑止。

### 差分解釈

既定条件変更。r36のpredictiveBackDefaultEnableSdk36 flagを外し、r4はtarget>35でmanifest default true。ViewRootImplのKEYCODE_BACK forwarding抑止は別flag依存。

比較元で確認した挙動: Android15 r36ではmanifest未指定時のenableOnBackInvokedCallbackはtarget>35に加えpredictiveBackDefaultEnableSdk36フラグに依存する。明示true／false指定は保持され、Backをcallbackへ流す準備経路もあるため、比較元を常にlegacy入力だけとはしない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「target36 default true、application/activity enableOnBackInvokedCallback=falseは明示opt-out。key forwardingはpredictiveBackStopKeycodeBackForwarding状態にも依存。」であり、分類 `TARGET_SDK_36_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

当初調査ではpredictive_back_stop_keycode_back_forwardingの製品版での既定状態を、ソース検索だけでは完全に追跡できていない。公式説明と確認済みのManifest既定値の根拠を、全製品ビルドの実測保証と区別する。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android16以降/target36以上で予測型戻るのsystem animationが既定有効、onBackPressed/KEYCODE_BACK配信が変わる。 既定条件変更。r36のpredictiveBackDefaultEnableSdk36 flagを外し、r4はtarget>35でmanifest default true。ViewRootImplのKEYCODE_BACK forwarding抑止は別flag依存。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [予測型「戻る」への移行または適用除外が必要 - 調査レポートの要約](../../../summaries/target/user-experience-and-system-ui/migration-or-opt-out-required-for-predictive-back-summary.md)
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
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/java/com/android/internal/pm/pkg/parsing/ParsingPackageUtils.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/java/android/window/WindowOnBackInvokedDispatcher.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/java/android/view/ViewRootImpl.java
```

## 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_36_CONDITIONAL` → `TARGET_SDK_36_CONDITIONAL`。信頼度: Medium → Medium。
- 今回の差分解釈: 既定条件変更。r36のpredictiveBackDefaultEnableSdk36 flagを外し、r4はtarget>35でmanifest default true。ViewRootImplのKEYCODE_BACK forwarding抑止は別flag依存。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 では、targetSdkVersion 36 以上のアプリで Predictive Back のシステムアニメーションが既定で有効になる。
この状態では、従来の `onBackPressed()` は呼ばれず、`KEYCODE_BACK` も通常はアプリへ通知されない。そのため、Back イベントを独自に処理しているアプリは、`OnBackInvokedCallback` などの対応 API へ移行する必要がある。
一時的な回避策として、`android:enableOnBackInvokedCallback="false"` を application または activity に指定できる。
OS アップデートだけで targetSdkVersion 35 以下のアプリへ同じ挙動が適用される根拠は確認していない。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: Medium

#### 最初に確認する対応候補

- `onBackPressed`, `KEYCODE_BACK`, `dispatchKeyEvent`, `onKeyDown`, `onKeyUp` の back handling 利用箇所を棚卸しする。

- Android 16 / targetSdkVersion 36 で back-to-home、cross-task、cross-activity、dialog、nested navigation の挙動を確認する。

- back event を intercept している箇所は `OnBackInvokedCallback` または AndroidX の supported back navigation APIs に移行する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 当初調査ではpredictive_back_stop_keycode_back_forwardingの製品版での既定状態を、ソース検索だけでは完全に追跡できていない。公式説明と確認済みのManifest既定値の根拠を、全製品ビルドの実測保証と区別する。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `TARGET_SDK_36_CONDITIONAL`

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで適用されるか | いいえ | 公式文書には、Android 16 / API level 36 以上を対象とするアプリと明記されている。AOSP でも application manifest の既定値は `targetSdk > VANILLA_ICE_CREAM` で決まる |
| targetSdkVersion 36 以上が必要か | はい | Android 16 の `ParsingPackageUtils` は、targetSdkVersion 36 以上で `enableOnBackInvokedCallback` の既定値を `true` にする |
| 追加の実行時条件があるか | はい | Android 16 以上の端末上で動作し、Back イベントを独自に処理する、または従来の `onBackPressed` / `KEYCODE_BACK` の通知に依存する場合に、実質的な影響が出る |
| Compat Change ID が関係するか | いいえ / 見つからない | 公開されている compat framework changes ページと AOSP の `@ChangeId` 検索では、本件に対応する compat Change ID は確認できなかった。AOSP の aconfig flag `predictive_back_stop_keycode_back_forwarding` は確認した |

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
- 端末・形態: 特定 form factor 条件は確認していない。
- 権限・API・コンポーネント条件: back event を intercept している、`Activity.onBackPressed()`、`Dialog.onBackPressed()`、または `KEYCODE_BACK` dispatch に依存している場合に影響が顕在化する。
- アプリ・プロセス状態の条件: Activity / window が back navigation を受ける状態。

Compat framework:
- Change ID: Not found
- 変更名: Not found
- 既定状態: 公式 compat framework changes ページに該当 entry なし。AOSP では compat Change ID ではなく manifest default と aconfig flag による制御を確認。
- テスト時の切替可否: `android:enableOnBackInvokedCallback="false"` による manifest opt-out が公式文書で案内されている。compat override command 用の Change ID は確認できなかった。

分類信頼度:
- Medium

分類根拠:
- 公式文書ページ: `behavior-changes-16` の `User experience and system UI` セクション。
- 適用条件の公式記述: apps targeting Android 16 / API level 36 or higher and running on Android 16 or higher device。
- AOSPのtargetSdkVersion条件: `ParsingPackageUtils` で application-level `enableOnBackInvokedCallback` default が `targetSdk > Build.VERSION_CODES.VANILLA_ICE_CREAM`。
- Compat frameworkの項目: 公開 compat page と AOSP `@ChangeId` 検索では該当なし。

<a id="変更内容what-changed"></a>

#### 変更内容

- Android 16 では、targetSdkVersion 36 以上の application について `enableOnBackInvokedCallback` の default が true になる。
- predictive back enabled の場合、Back key / back gesture は `OnBackInvokedCallback` に置き換えられ、legacy `onBackPressed()` / `KEYCODE_BACK` dispatch に依存した処理は呼ばれない。
- Android 15 では同じ default enable 条件が `predictiveBackDefaultEnableSdk36()` flag に依存していたが、Android 16 ではその flag 条件が外れ、`targetSdk > VANILLA_ICE_CREAM` が直接 default 条件になっている。
- Activity または application の manifest で `android:enableOnBackInvokedCallback="false"` を明示すると、一時的に legacy back behavior を選べる。

<a id="適用条件applicability"></a>

##### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

###### OS アップデート時の挙動

- Android 16 にアップデートしただけで適用されるか: 原則 No。
- targetSdkVersion に依存しない根拠: なし。AOSP の application default は `targetSdk > VANILLA_ICE_CREAM`。
- Android 15 以前での挙動: Android 15 tag では target 36 default enable が `predictiveBackDefaultEnableSdk36()` flag に依存しており、Android 16 のように unconditional な target 36 default ではない。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

###### targetSdkVersion 36 以上での挙動

- targetSdkVersion 36 以上で適用されるか: Yes。Android 16 以上の端末上で適用される。
- Android 16 以外で targetSdkVersion 36 にした場合の挙動: 公式文書の適用条件外。Android 15 では default enable が flag 依存であるため、Android 16 と同じとは扱わない。
- opt-out / temporary override の有無: `android:enableOnBackInvokedCallback="false"` を application または activity に指定する temporary opt-out がある。

<a id="その他の条件other-conditions"></a>

###### その他の条件

- 端末・形態: 特定条件なし。
- permission: 権限条件なし。
- API usage: `onBackPressed()`, `Dialog.onBackPressed()`, `KEYCODE_BACK`, custom back intercept、または predictive back API の未移行。
- manifest attribute: `android:enableOnBackInvokedCallback`。
- component boundary: application-level default と activity-level override の両方がある。activity-level が設定されていれば activity の指定が優先される。

<a id="影響分析impact-analysis"></a>

#### 影響分析

<a id="影響を受けるアプリaffected-apps"></a>

##### 影響を受けるアプリ

- `Activity.onBackPressed()` / `Dialog.onBackPressed()` を override して back navigation を処理しているアプリ。
- View / Activity / Dialog で `KEYCODE_BACK` dispatch を直接受ける前提の実装を持つアプリ。
- predictive back API に未移行だが back event を intercept しているアプリ。
- `android:enableOnBackInvokedCallback="false"` をまだ指定していない legacy back handling 依存アプリ。

<a id="影響を受けないアプリnon-affected-apps"></a>

##### 影響を受けないアプリ

- targetSdkVersion 35 以下のまま Android 16 端末上で動作するアプリ。
- Android 15 端末上で動作する targetSdkVersion 36 アプリ。ただし Android 15 の flag 状態により挙動が変わる可能性はあるため、Android 16 と同一扱いしない。
- すでに `OnBackInvokedCallback` または AndroidX の supported back navigation APIs に移行済みのアプリ。
- temporary opt-out として `android:enableOnBackInvokedCallback="false"` を明示している activity / application。

<a id="顧客影響customer-impact"></a>

#### 顧客影響

<a id="影響度impact-level"></a>

##### 影響度

- Medium

※ 仮評価。最終判断は人間が行う。

<a id="ビジネス影響business-impact"></a>

##### ビジネス影響

- ユーザー影響: back 操作時の遷移 animation が変わり、legacy back handler が呼ばれないことで画面遷移、確認 dialog、未保存データ確認が期待通り動かない可能性がある。
- 運用影響: targetSdkVersion 36 対応時に back navigation の回帰テストが必要になる。
- 開発影響: `onBackPressed` / `KEYCODE_BACK` 依存を supported back navigation APIs に移行する必要がある。

### 対応と検証

<a id="対応候補required-actions"></a>

#### 対応候補

実装例:
- [Predictive back implementation examples](../../implementation-examples/migration-or-opt-out-required-for-predictive-back-implementation-examples.md)
- [Predictive back - Dispatcher 経由あり・なしの実行挙動比較](migration-or-opt-out-required-for-predictive-back-runtime-behavior-comparison.md)
- [Predictive back - Dispatcher 移行後にアニメーションが消える原因と対処](migration-or-opt-out-required-for-predictive-back-dispatcher-animation-guide.md)

<a id="必須対応must"></a>

##### 必須対応

- `onBackPressed`, `KEYCODE_BACK`, `dispatchKeyEvent`, `onKeyDown`, `onKeyUp` の back handling 利用箇所を棚卸しする。
- Android 16 / targetSdkVersion 36 で back-to-home、cross-task、cross-activity、dialog、nested navigation の挙動を確認する。
- back event を intercept している箇所は `OnBackInvokedCallback` または AndroidX の supported back navigation APIs に移行する。

代表例:

```kotlin
onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
    override fun handleOnBackPressed() {
        if (viewModel.hasUnsavedChanges) {
            showDiscardConfirmDialog()
            return
        }

        isEnabled = false
        onBackPressedDispatcher.onBackPressed()
    }
})
```

<a id="推奨対応recommended"></a>

##### 対応候補

- 一時回避が必要な Activity には `android:enableOnBackInvokedCallback="false"` を限定的に設定し、移行計画と削除予定を記録する。
- UI test / manual test に 3-button navigation と gesture navigation の両方を含める。
- 「戻るで確認 dialog を出す」「戻るで内部 stack を pop する」「戻るで task / home に遷移する」ケースを分けて検証する。

一時 opt-out 例:

```xml
<activity
    android:name=".LegacyFlowActivity"
    android:enableOnBackInvokedCallback="false" />
```

<a id="任意対応optional"></a>

##### 任意対応

- aconfig flag や system property の状態を debuggable build で確認し、`KEYCODE_BACK` 転送停止の挙動を isolated test する。

<a id="検証方法verification-method"></a>

#### 検証方法

<a id="検証マトリクスmatrix"></a>

##### 検証マトリクス

| 端末 OS（Device OS） | targetSdkVersion | Compat flag | 期待挙動 |
| --- | --- | --- | --- |
| Android 15 | 35 | default | legacy back behavior。predictive back default enable は target 36 条件外 |
| Android 15 | 36 | default | Android 15 tag では default enable が flag 依存。Android 16 と同一扱いしない |
| Android 16 | 35 | default | OS アップデートだけでは target 36 default enabled にならない |
| Android 16 | 36 | default | predictive back enabled。`onBackPressed` は呼ばれず、`KEYCODE_BACK` は通常 dispatch されない |
| Android 16 | 36 | `enableOnBackInvokedCallback=false` | temporary opt-out により legacy back behavior を維持する |

<a id="手順steps"></a>

##### 手順

- targetSdk変更: 同一 app で targetSdkVersion 35 と 36 の build variant を用意する。
- compat framework command: 該当 Change ID は未確認。`adb shell am compat` ではなく manifest opt-out を主な検証手段にする。
- テスト方法: `onBackPressed`, `OnBackInvokedCallback`, `dispatchKeyEvent(KEYCODE_BACK)` の各 hook に logging を入れ、Android 15 / Android 16、target 35 / target 36、manifest opt-out 有無で比較する。
- 再現手順: Activity A -> Activity B、別 task、home 遷移、dialog 表示中、nested navigation の各状態で back gesture / back button を実行する。
- 期待結果: Android 16 / targetSdkVersion 36 / default では supported back callback path が使われ、legacy `onBackPressed` / `KEYCODE_BACK` 依存処理は呼ばれない。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

検証対象 statement:

```text
predictive back system animations ... are enabled by default
onBackPressed is not called
KeyEvent.KEYCODE_BACK is not dispatched anymore
```

適用条件として、公式文書は次も述べている。

```text
For apps targeting Android 16 (API level 36) or higher and running on an Android 16 or higher device
```

<a id="解釈interpretation"></a>

##### 解釈

この変更は Android 16 の `behavior-changes-16` に掲載されているため、初期分類は targetSdkVersion 36 以上向けである。
ただし、targetSdkVersion 36 以上であることに加えて、Android 16 以上の端末上で実行され、アプリが従来方式の Back 処理に依存している場合に、実質的な影響が出る。
公式文書は、未移行のアプリに対し、対応する Back navigation API への移行、または一時的な opt-out として `android:enableOnBackInvokedCallback="false"` を設定する方法を案内している。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `core/java/com/android/internal/pm/pkg/parsing/ParsingPackageUtils.java`
- `core/java/com/android/internal/pm/pkg/component/ParsedActivityUtils.java`
- `core/java/android/content/pm/ApplicationInfo.java`
- `core/java/android/content/pm/ActivityInfo.java`
- `core/java/android/window/WindowOnBackInvokedDispatcher.java`
- `core/java/android/view/ViewRootImpl.java`
- `core/java/android/app/Activity.java`
- `core/java/android/window/flags/windowing_frontend.aconfig`
- `packages/SystemUI/src/com/android/systemui/flags/Flags.kt`
- `services/core/java/com/android/server/wm/BackNavigationController.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15 の基準挙動（baseline） | Android 16 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `ParsingPackageUtils.setOnBackInvokedCallbackEnabled` | default は `predictiveBackDefaultEnableSdk36() && targetSdk > VANILLA_ICE_CREAM` | default は `targetSdk > VANILLA_ICE_CREAM` | targetSdkVersion 36 以上で predictive back が default enabled になる直接 gate |
| `ParsedActivityUtils` / `enableOnBackInvokedCallback` | Activity manifest 属性を private flag に反映 | 同じく true / false を activity private flag に反映 | temporary opt-out が activity 単位で効く根拠 |
| `ApplicationInfo.isOnBackInvokedCallbackEnabled()` | application private flag から enabled 判定 | 同じ private flag を使用 | application-level default / opt-out の保持場所 |
| `ActivityInfo.isOnBackInvokedCallbackEnabled()` | activity-level attribute がある場合に enabled 判定 | 同じ private flag を使用 | activity-level override の保持場所 |
| `WindowOnBackInvokedDispatcher.isOnBackInvokedCallbackEnabled()` | predictive back feature flag と manifest state を見る | Android 16 でも manifest state を見て enabled 判定。activity が指定されていれば activity 優先、なければ application を見る | window runtime で predictive back / legacy back を選ぶ中心ロジック |
| `ViewRootImpl.doOnBackKeyEvent()` | enabled の場合に `KEYCODE_BACK` を `OnBackInvokedCallback` へ変換 | Android 16 では `predictiveBackStopKeycodeBackForwarding()` が true の場合に handled / not handled とし、後続の key dispatch を止める | 公式文書の `KEYCODE_BACK is not dispatched anymore` に対応する runtime path |
| `Activity.onCreate()` / default callback | enabled の場合に default back callback を登録 | Android 16 でも default callback を登録し、observer callback も flag 条件で登録 | `onBackPressed` ではなく `OnBackInvokedCallback` model に寄せる入口 |
| `Flags.WM_ENABLE_PREDICTIVE_BACK_ANIM` / `BackNavigationController` | predictive back animation は flag / controller に依存 | SystemUI flag default true、controller は back-to-home / cross-task / cross-activity を判定 | 公式文書の predictive back system animations の AOSP 文脈 |

必須記入項目（Required context）:
- 入口 / 呼出元: package parsing -> `ApplicationInfo` / `ActivityInfo` flags -> Activity / Window attach -> `WindowOnBackInvokedDispatcher` -> `ViewRootImpl` input stage -> `BackNavigationController` / Shell animation。
- 関連クラス・サービスの責務: package parser は manifest default / override を決める。`WindowOnBackInvokedDispatcher` は back callback の enabled 判定と dispatch を管理する。`ViewRootImpl` は `KEYCODE_BACK` input を view tree / callback へ流す。`BackNavigationController` は system back animation target を決める。
- アプリAPI・システムイベントから変更箇所への経路: app targetSdkVersion 36 -> application default `enableOnBackInvokedCallback=true` -> window dispatcher enabled -> back key / gesture が `OnBackInvokedCallback` path に入り、legacy key dispatch / `onBackPressed` 依存処理が呼ばれない。
- 関連しない経路を除外した理由: IME-specific back animation、Wear fallback `windowSwipeToDismiss`、Settings strings、test manifests は本件の targetSdkVersion 36 default gate を決める primary evidence ではないため補助情報に留めた。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| `predictiveBackDefaultEnableSdk36()` 条件が Android 16 で削除され、`targetSdk > VANILLA_ICE_CREAM` が直接 default 条件になった | Changed condition / gate | targetSdkVersion 36 以上で predictive back が default enabled になる | High |
| `ViewRootImpl.doOnBackKeyEvent()` が `predictiveBackStopKeycodeBackForwarding()` true 時に handled / not handled を返し、後続 key dispatch を止める | Changed condition / removed legacy dispatch | `KEYCODE_BACK is not dispatched anymore` に対応する | Medium |
| `ParsedActivityUtils` が activity-level `enableOnBackInvokedCallback` true / false を private flag に保存 | Existing / supporting behavior | temporary opt-out の根拠 | High |
| SystemUI predictive back animation flag が default true | Changed/default-supporting behavior | predictive back system animations が default enabled になる補助根拠 | Medium |

必須分類（Required interpretation）:
- Added behavior: Android 16 では targetSdkVersion 36 以上で application default が predictive back enabled になる。
- Removed behavior: enabled 状態では legacy `KEYCODE_BACK` dispatch / `onBackPressed` 依存 path が通常の back handling 入口ではなくなる。
- Changed condition / gate: Android 15 の aconfig flag 依存から、Android 16 の targetSdkVersion 36 以上 default へ変わった。
- Changed default: `enableOnBackInvokedCallback` の default が targetSdkVersion 36 以上で true。
- No behavior change found: `enableOnBackInvokedCallback` 属性や `OnBackInvokedCallback` API 自体は Android 16 で新規追加されたものではない。default / dispatch behavior が変わる。

<a id="事実evidence"></a>

##### 事実

- 公式文書は、Android 16 / targetSdkVersion 36 以上 / Android 16 以上端末で predictive back system animations が default enabled と述べている。
- Android 16 AOSP の `ParsingPackageUtils` は `enableOnBackInvokedCallback` default を `targetSdk > Build.VERSION_CODES.VANILLA_ICE_CREAM` にしている。
- `Build.VERSION_CODES.VANILLA_ICE_CREAM` は API 35 であるため、`targetSdk > VANILLA_ICE_CREAM` は targetSdkVersion 36 以上を意味する。
- Android 15 AOSP では同じ default が `predictiveBackDefaultEnableSdk36()` flag に依存していた。
- `WindowOnBackInvokedDispatcher` は activity-level attribute があれば activity を優先し、なければ application-level flag を見る。
- `ViewRootImpl` は predictive back enabled の場合、`KEYCODE_BACK` を `OnBackInvokedCallback` path に入れる。
- 公開 compat framework changes ページで predictive back / OnBack / KEYCODE_BACK / enableOnBackInvokedCallback を検索したが、本件に対応する compat Change ID は見つからなかった。

<a id="観察observations"></a>

##### 観察

- `android:enableOnBackInvokedCallback="false"` は application または activity に設定でき、activity-level が明示されると activity の設定が優先される。
- `KEYCODE_BACK` 転送停止は compat Change ID ではなく aconfig flag `predictive_back_stop_keycode_back_forwarding` の実装として見える。
- SystemUI の `WM_ENABLE_PREDICTIVE_BACK_ANIM` は `persist.wm.debug.predictive_back_anim` を default true としている。

<a id="仮説hypotheses"></a>

##### 仮説

- Android 16 release build では `predictive_back_stop_keycode_back_forwarding` が有効であるため公式文書の `KEYCODE_BACK is not dispatched anymore` と一致すると考えられる。ただし aconfig flag の release default は今回の source grep だけでは完全には追跡していない。

<a id="結論conclusions"></a>

##### 調査上の結論

- 主分類は `TARGET_SDK_36_CONDITIONAL`。
- Android 16 / targetSdkVersion 35 では、OS アップデートだけで本変更が適用されるとは判断しない。
- Android 16 / targetSdkVersion 36 では predictive back が default enabled になり、legacy back handling に依存するアプリは API 移行または temporary opt-out が必要になる。

<a id="適用ゲート根拠applicability-gate-evidence"></a>

##### 適用ゲート根拠

- targetSdkVersionによる適用条件: `targetSdk > Build.VERSION_CODES.VANILLA_ICE_CREAM`。
- CompatChanges.isChangeEnabled / ChangeId: 該当 Change ID は見つからない。
- @EnabledAfter / @EnabledSince / default state: 該当 annotation は見つからない。
- Build.VERSION / SDK_INT gate: Android 16 以上端末が公式文書上の条件。AOSP parsing の target gate は targetSdkVersion 36 以上。
- DeviceConfig / resources config: System properties `persist.wm.debug.predictive_back` default 1、`persist.wm.debug.predictive_back_anim` default true。
- Permission/AppOps gate: 該当なし。
- Manifest/property gate: `android:enableOnBackInvokedCallback`。false で temporary opt-out。
- No gate found: 公開 compat framework changes ページには該当 entry なし。
- Gate conclusion: Android 16 以上端末かつ targetSdkVersion 36 以上で predictive back が default enabled。実質影響は legacy back handling 依存または back event intercept のあるアプリに限定される。
- Reasoning from source context: package parsing で targetSdkVersion 36 以上の default が true になり、runtime dispatcher がその flag に基づいて back event を `OnBackInvokedCallback` path に切り替えるため。

<a id="結論conclusion"></a>

#### 結論

この変更は、Android 16 端末上で targetSdkVersion 36 以上にしたアプリに対し、Predictive Back を既定で有効にする。
従来の `onBackPressed` / `KEYCODE_BACK` に依存する Back 処理は呼ばれなくなるため、対応する Back navigation API への移行が必要である。
顧客向けには、OS アップデートだけの影響ではなく、targetSdkVersion 36 化に伴う条件付き影響として説明する。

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

<a id="behavior-change-文書behavior-change-source"></a>

##### Behavior Change 文書

文書:
- https://developer.android.com/about/versions/16/behavior-changes-16#predictive-back

セクション:
- Migration or opt-out required for predictive back

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-30

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

理由:
- 公式文書、AOSP の targetSdkVersion 36 default gate、manifest opt-out の parsing、`ViewRootImpl` の `KEYCODE_BACK` interception path は確認できた。
- 一方、公開 compat framework changes ページには該当 Change ID がなく、`KEYCODE_BACK` 転送停止は aconfig flag `predictive_back_stop_keycode_back_forwarding` 経由であり、release build での flag default は公式文書からの整合確認に留まる。

<a id="参照references"></a>

#### 参照

<a id="ドキュメントdocumentation"></a>

##### ドキュメント

- https://developer.android.com/about/versions/16/behavior-changes-16#predictive-back
- https://developer.android.com/guide/navigation/custom-back/predictive-back-gesture
- https://developer.android.com/guide/navigation/custom-back/predictive-back-gesture#update-custom
- https://developer.android.com/guide/topics/manifest/activity-element#enableOnBackInvokedCallback
- https://developer.android.com/reference/android/window/OnBackInvokedCallback
- https://developer.android.com/reference/android/view/KeyEvent#KEYCODE_BACK
- https://developer.android.com/about/versions/16/reference/compat-framework-changes

##### AOSP

- `core/java/com/android/internal/pm/pkg/parsing/ParsingPackageUtils.java`
- `core/java/com/android/internal/pm/pkg/component/ParsedActivityUtils.java`
- `core/java/android/content/pm/ApplicationInfo.java`
- `core/java/android/content/pm/ActivityInfo.java`
- `core/java/android/window/WindowOnBackInvokedDispatcher.java`
- `core/java/android/view/ViewRootImpl.java`
- `core/java/android/app/Activity.java`
- `core/java/android/window/flags/windowing_frontend.aconfig`
- `packages/SystemUI/src/com/android/systemui/flags/Flags.kt`
- `services/core/java/com/android/server/wm/BackNavigationController.java`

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

<a id="観察observations-1"></a>

##### 観察

- 最新タグが変わっていないため、今回の再検証で既存の source diff 解釈を変更する新しい AOSP tag evidence は生じなかった。
- report 内に残る Medium / Low confidence、OEM / Mainline / QPR 条件、未確認の module enforcement は解消したものとして扱わない。

<a id="仮説hypotheses-1"></a>

##### 仮説

- 新しい仮説は追加しない。既存本文で仮説または可能性として記載した事項は、実機・製品 build・未確認 module の evidence が得られるまで事実へ昇格しない。

<a id="結論conclusions-1"></a>

##### 調査上の結論

- 既存本文の主分類、confidence、対応候補を維持する。既存の不足根拠がある場合はその制約も維持する。
- 全件再検証の横断記録は [`android16/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/target/user-experience-and-system-ui/migration-or-opt-out-required-for-predictive-back-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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

| シナリオ | 影響 |
| --- | --- |
| Android 16 / targetSdkVersion 35 | この変更によって Predictive Back が既定で有効になることはない |
| Android 16 / targetSdkVersion 36 | Predictive Back が既定で有効になる。`onBackPressed` / `KEYCODE_BACK` に依存する処理は呼ばれない |
| Android 16 / targetSdkVersion 36 + 必須条件 | Back イベントの独自処理や従来方式の Back 処理に依存する画面で、挙動の違いが表面化する |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 OS（Device OS） | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 15 | 35 | 従来方式の Back 処理 |
| Android 15 | 36 | Android 15 タグでは、既定で有効にするかどうかが flag に依存する。Android 16 と同一に扱わない |
| Android 16 | 35 | targetSdkVersion 36 向けの既定有効化は適用されない |
| Android 16 | 36 | Predictive Back が有効になる。従来の `onBackPressed` / `KEYCODE_BACK` の通知は呼ばれない |
| Android 16 | 36 + manifest opt-out | 一時的な opt-out により、従来方式の Back 処理を維持する |

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

Android 16 で targetSdkVersion を 36 以上にすると、Predictive Back が標準で有効になります。
そのため、従来の `onBackPressed()` や `KEYCODE_BACK` を前提にした戻る処理は呼ばれなくなり、`OnBackInvokedCallback` や対応する AndroidX の Back navigation API への移行が必要です。
移行が間に合わない画面では、暫定的に `android:enableOnBackInvokedCallback="false"` を指定できます。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-16#predictive-back
- AOSP files: `ParsingPackageUtils.java`, `ParsedActivityUtils.java`, `ApplicationInfo.java`, `ActivityInfo.java`, `WindowOnBackInvokedDispatcher.java`, `ViewRootImpl.java`, `Activity.java`, `windowing_frontend.aconfig`
- AOSP source context: package parsing で targetSdkVersion 36 以上の default が true になり、window dispatcher / input stage が back event を `OnBackInvokedCallback` path に切り替える。
- 差分解釈: changed condition / changed default / removed legacy dispatch。Android 15 の flag 依存 default から Android 16 の targetSdkVersion 36 default enable へ変わる。
- Gate conclusion: Android 16 以上かつ targetSdkVersion 36 以上で適用。実質影響は legacy back handling に依存するアプリに限定される。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](migration-or-opt-out-required-for-predictive-back.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
