<a id="touchpads-deliver-relative-events-by-default-during-pointer-capture"></a>

# ポインタキャプチャ中のタッチパッド相対イベントの既定化

## 結論と対応

native inputflingerでRELATIVE時のgesture解釈・delta/wheel/button生成と、ABSOLUTE時のraw座標converterを確認。16r4のRELATIVE骨格/TODOから17r2でrange/scaling/scroll/button/resetが整備され、Javaの既定mode選択が実際のtouchpad入力形式へ接続する。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 絶対座標と相対deltaの扱いを確認し、必要なmodeを明示する。
- input device変更通知後にsource/motion rangeを再取得する。

### 主な未確認・制約

- relative_capture_mode_by_default等の製品版default state/OEM設定は未確認。
- 実際のMotionEvent記録、gesture/source別動作、単位スケールの体感・デバイス差は実機未実施。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- pointer capture利用中のtouchpad。mouse/touchscreenの扱いとは区別する。
- targetSdkVersion 37のgateは確認したframework経路にない。
- Android17、アプリがpointer captureを要求しwindow focusとeligible display条件を満たす。
- RELATIVE modeへ設定され、touchpad gestureがMOVE/SCROLL/button等に変換される。
- default modeのJava flags条件をframeworks-baseのflag条件と併せて確認した。native確認経路にtargetSdk条件なし。
- 明示ABSOLUTE要求はAbsoluteTouchpadEventConverterの経路。
- pointer capture外は通常のuncaptured converterを使う。
- focusなし/非対象displayではcapture requestを拒否。mouse/stylus等の全入力へ結果を一般化しない。

### OS更新・targetSdkVersion・Compat条件

View.requestPointerCapture() → ViewRootImpl → InputManagerService。relativeCaptureModeByDefault feature flag。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 絶対座標と相対deltaの扱いを確認し、必要なmodeを明示する。
- input device変更通知後にsource/motion rangeを再取得する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4の引数なしView.requestPointerCapture()はPOINTER_CAPTURE_MODE_ABSOLUTEを渡す。mode指定overloadはflagged APIとして既にあり、17で全実装が初追加とはしない。
- 比較先・旧target（36）の期待挙動: Android17/target36でもrelativeCaptureModeByDefault有効なら引数なしはRELATIVE。ABSOLUTEを明示すれば従来modeを要求できる。端末のflag既定値は未確認。
- 比較先・新target（37）の期待挙動: Android17/target37も同じmode/flag条件で、当Java経路にtarget37 gateはない。実際のnative変換・出荷flagと実機入力は別途確認する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- relative_capture_mode_by_default等の製品版default state/OEM設定は未確認。
- 実際のMotionEvent記録、gesture/source別動作、単位スケールの体感・デバイス差は実機未実施。
- RelativeModeGestureConverter.hのSOURCE定数は追加blob取得待ち。軸値とevent actionはcppで確認済み。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Touchpads deliver relative events by default during pointer capture](https://developer.android.com/about/versions/17/behavior-changes-all#touchpad-pointer-capture)
- 検証対象の説明: pointer capture中touchpadは相対移動/scrollイベントを既定で返し、絶対座標が必要なら新APIでABSOLUTEを要求する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/android/view/View.java` — `requestPointerCapture() / requestPointerCapture(int)`。引数なし呼出しがrelativeCaptureModeByDefaultでRELATIVE/ABSOLUTEを選び、明示mode APIへ委ねるアプリ入口。target37 gateではない。
- `platform/frameworks/base` / `core/java/android/view/ViewRootImpl.java` — `requestPointerCapture`。Viewの選択modeをwindow/sessionからinput serviceへ渡すcallerを確認。座標変換本体とは分ける。
- `platform/frameworks/base` / `services/core/java/com/android/server/input/InputManagerService.java` — `requestPointerCapture`。Javaからnative input managerへcapture modeを引き渡すservice入口。native mapper/dispatcherの条件はframeworks/native側の確認経路と合わせて評価する。
- `platform/frameworks/native` / `services/inputflinger/reader/mapper/TouchpadInputMapper.cpp` — `reconfigure/configureAccelerationCurves/process/processGestures`。Javaから渡されたcapture modeが実際にnative touchpad変換を変える経路。
- `platform/frameworks/native` / `services/inputflinger/reader/mapper/gestures/RelativeModeGestureConverter.cpp` — `handleGesture/handleMove/handleScroll/handleButtonsChange/populateMotionRanges/reset`。native eventの座標・scroll/buttonがアプリへ届く形式を具体化。
- `platform/frameworks/native` / `services/inputflinger/dispatcher/InputDispatcher.cpp` — `requestPointerCapture/setPointerCaptureLocked`。キャプチャ開始の必要条件とtarget条件の独立を確認。

### 差分解釈

Android 16側の該当pathを明示diffし、Android 17で追加または更新された条件と比較した。

比較元で確認した挙動: Android16r4の引数なしView.requestPointerCapture()はPOINTER_CAPTURE_MODE_ABSOLUTEを渡す。mode指定overloadはflagged APIとして既にあり、17で全実装が初追加とはしない。

Android 17 r1 → r2で再確認した点: r2でもViewのrelative/absolute選択と明示mode APIが存在。API注釈・入力周辺変更はあるが、確認したJava経路でtarget37 gate追加は見つからない。

- native inputflingerでRELATIVE時のgesture解釈・delta/wheel/button生成と、ABSOLUTE時のraw座標converterを確認。16r4のRELATIVE骨格/TODOから17r2でrange/scaling/scroll/button/resetが整備され、Javaの既定mode選択が実際のtouchpad入力形式へ接続する。
- `reconfigure/configureAccelerationCurves/process/processGestures`: 比較元は16r4にもRELATIVE converter呼出し骨格あり、motion range/scaling等にTODO。ABSOLUTEはraw-event converter。 比較先はRELATIVEでgesture→relative converter、ABSOLUTEでabsolute converterへ分岐。RELATIVEのmove50counts/mm・scroll0.15ticks/mm、button reset等を整備。 差分種別: completed relative mode / changed scaling / reset behavior。Javaから渡されたcapture modeが実際にnative touchpad変換を変える経路。
- `handleGesture/handleMove/handleScroll/handleButtonsChange/populateMotionRanges/reset`: 比較元はMOVE deltaのX/Y/RELATIVE_X/Yのみでscroll/button/ranges/resetに未実装/TODOあり。 比較先はMOVE delta、wheel-like VSCROLL/HSCROLL、mouse button/down/up/press/release、pressure、capture終了resetのCANCELを生成。 差分種別: added scroll/button/reset/ranges。native eventの座標・scroll/buttonがアプリへ届く形式を具体化。
- `requestPointerCapture/setPointerCaptureLocked`: 比較元はcapture requestをfocused windowへ適用する既存構造。 比較先はfocused window一致とeligible displayが必要。capture modeをsetPointerCaptureLockedへ渡す。確認経路にtargetSdk条件なし。 差分種別: mode-aware dispatch / preserved focus conditions。キャプチャ開始の必要条件とtarget条件の独立を確認。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「View.requestPointerCapture() → ViewRootImpl → InputManagerService。relativeCaptureModeByDefault feature flag。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

relative_capture_mode_by_default等の製品版default state/OEM設定は未確認。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

native inputflingerでRELATIVE時のgesture解釈・delta/wheel/button生成と、ABSOLUTE時のraw座標converterを確認。16r4のRELATIVE骨格/TODOから17r2でrange/scaling/scroll/button/resetが整備され、Javaの既定mode選択が実際のtouchpad入力形式へ接続する。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [ポインタキャプチャ中のタッチパッド相対イベントの既定化の要約](../../../summaries/all/human-input/touchpads-relative-events-pointer-capture-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/frameworks/base`

- 公式リモートURL: https://android.googlesource.com/platform/frameworks/base
- チェックアウト先: `frameworks-base`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `008444ab4b0b846a884dcbe6de97d8d5cd4e7451`
- 旧比較先タグ・解決済みコミット: `android-17.0.0_r1` → `94b4c163b7dfe5ce3607f7bb8456f9573f7de57d`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/view/ViewRootImpl.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/view/ViewRootImpl.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/view/InputDevice.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/view/InputDevice.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/view/MotionEvent.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/view/MotionEvent.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/view/View.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/view/View.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/input/InputManagerService.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/input/InputManagerService.java
```

#### `platform/frameworks/native`

- 公式リモートURL: https://android.googlesource.com/platform/frameworks/native
- チェックアウト先: `tmp/aosp-checkouts/frameworks-native`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `fcbde2bcff56ca1d7bec9cabf8bdca5e288bf103`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `593e3052380a5890d9c5fcefcda1e7275f6a2c01`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/frameworks-native diff android-16.0.0_r4 android-17.0.0_r2 -- services/inputflinger/reader/mapper/TouchpadInputMapper.cpp
git -C tmp/aosp-checkouts/frameworks-native diff android-16.0.0_r4 android-17.0.0_r2 -- services/inputflinger/reader/mapper/gestures/RelativeModeGestureConverter.cpp
git -C tmp/aosp-checkouts/frameworks-native diff android-16.0.0_r4 android-17.0.0_r2 -- services/inputflinger/dispatcher/InputDispatcher.cpp
```

## 所有者の判断

最終優先度:
- 人間による判断が必要

最終影響度:
- 人間による判断が必要

顧客通知要否（Customer Communication Required）:
- 人間による判断が必要

リリース判断:
- 人間による判断が必要

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: Medium → Medium。
- 今回の差分解釈: r2でもViewのrelative/absolute選択と明示mode APIが存在。API注釈・入力周辺変更はあるが、確認したJava経路でtarget37 gate追加は見つからない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、touchpad input が pointer capture 中に default で relative motion event として app に届く、と公式文書は説明している。これまで pointer capture 中の touchpad event を absolute coordinate として扱っていた app は、Android 17 で pointer movement の解釈が変わる可能性がある。

影響を受けるのは、pointer capture を使う game、remote desktop、streaming、emulator、virtualization、drawing、CAD、editor などである。これらの app が touchpad の captured event を画面上の absolute position として扱っている場合、cursor movement、camera control、remote pointer mapping、drag 操作などにずれが出る可能性がある。

公式文書は、従来の absolute coordinate behavior が必要な場合は Android 17 で追加された `requestPointerCapture(int)` に `View.POINTER_CAPTURE_MODE_ABSOLUTE` を指定するよう説明している。AOSP でも `View.requestPointerCapture()` の default が、flag 条件を満たす場合に `POINTER_CAPTURE_MODE_RELATIVE` へ変わることを確認した。実際の touchpad conversion は native input stack 側も関係するため、信頼度は Medium とする。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

#### 最初に確認する対応候補

- pointer capture を使う箇所を棚卸しし、touchpad event を absolute coordinate と relative delta のどちらとして扱っているか確認する。

- relative motion event を前提にできる機能では、Android 17 の default behavior に合わせて delta-based processing に整理する。

- absolute coordinate behavior が必要な場合は、Android 17 以上で `requestPointerCapture(int)` に `View.POINTER_CAPTURE_MODE_ABSOLUTE` を指定する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- `relative_capture_mode_by_default`の製品版の既定状態と、native inputflinger側のタッチパッドイベント変換は完全には確認できていない。
- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- OS_UPDATE_ALL_APPS

公式文書からの初期適用条件判断:
- 公式文書は Android 17 の `Behavior changes: all apps` ページにこの項目を掲載している。
- 公式文書は、Android 17 から touchpad が pointer capture 中に absolute coordinate ではなく relative motion event を default で deliver すると説明している。
- 公式文書は、app が以前と同じ absolute coordinate behavior を必要とする場合は、Android 17 で導入された `requestPointerCapture(int)` と `View.POINTER_CAPTURE_MODE_ABSOLUTE` を使って request するよう説明している。
- 原文には targetSdkVersion 条件は記載されていない。
- AOSP では `View.requestPointerCapture()` が `pointerCaptureModes()` と `relativeCaptureModeByDefault()` を確認し、条件を満たす場合に `POINTER_CAPTURE_MODE_RELATIVE` を default として `ViewRootImpl.requestPointerCapture()` へ渡す。`requestPointerCapture(int)` と `POINTER_CAPTURE_MODE_ABSOLUTE` / `RELATIVE` も API surface に追加されている。
- ただし、`relative_capture_mode_by_default` の製品 default state と native inputflinger 側の touchpad event conversion は `frameworks-base` だけでは完全に確認できていないため、信頼度は Medium とする。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | Yes / Conditional | all apps ページの項目であり、`View.requestPointerCapture()` の default mode 変更に targetSdkVersion ゲートは見つからない。 |
| targetSdkVersion 37 以上が必要か | No | `View.requestPointerCapture()` は `targetSdkVersion` を参照せず、feature flag により relative / absolute を分岐する。 |
| 追加の実行時条件があるか | ある | app が pointer capture を使い、input device が touchpad で、captured event の座標解釈に依存している場合。 |
| Compat Change ID が関係するか | 根拠なし in frameworks-base | `CompatChanges.isChangeEnabled` / `@ChangeId` は確認されず、aconfig flag による制御が確認された。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [x] targetSdkVersion に関係なく Android 17 の全アプリへ適用
- [ ] Android 17 以上かつ targetSdkVersion 37 以上で適用
- [ ] targetSdkVersion 37 以上かつ追加の実行時条件を満たす場合に適用
- [ ] Mainline / Google Play system update に依存
- [ ] API 追加のみであり、挙動変更ではない
- [ ] 未確認 / 追加 evidence が必要

必要な実行時条件:
- Androidバージョン: Android 17 以上。
- targetSdkVersion: 条件なし。`View.requestPointerCapture()` の default mode 分岐に targetSdkVersion ゲートは確認されていない。
- 端末・形態: touchpad を持つ device、または touchpad input device が接続された device。
- 権限・API・コンポーネント条件: `View.requestPointerCapture()`、`View.requestPointerCapture(int)`、`View.onCapturedPointerEvent(MotionEvent)`、`MotionEvent`、`InputDevice`、pointer capture、relative pointer events。
- アプリ・プロセス状態の条件: app が pointer capture 中の touchpad event を処理し、absolute coordinate を前提にしている場合。

Compat framework:
- Change ID: 確認されず
- 変更名: 該当なし
- 既定状態: compat framework ではなく aconfig flags `pointer_capture_modes` / `relative_capture_mode_by_default` に依存
- テスト時に切り替え可能か: aconfig flag のため build / device configuration 依存

分類信頼度:
- Medium

分類根拠:
- 公式ドキュメントページ: `behavior-changes-all`
- 検証対象の適用条件文: Android 17 から touchpad は pointer capture 中に default で relative motion event を deliver する。
- AOSPのtargetSdkVersion条件: なし。確認した `View.requestPointerCapture()` path に `targetSdkVersion` / compat gate は見つからない。
- Compat frameworkの項目: なし。`CompatChanges.isChangeEnabled` / `@ChangeId` ではなく aconfig flag による制御。

<a id="変更内容what-changed"></a>

#### 変更内容

公式文書上の変更点:
- Android 17 から touchpad は pointer capture 中に default で relative motion event を deliver する。
- 以前と同じ absolute coordinate behavior が必要な app は、`requestPointerCapture(int)` と `View.POINTER_CAPTURE_MODE_ABSOLUTE` を使う。
- `View.POINTER_CAPTURE_MODE_ABSOLUTE` は Android 17 で導入された API と説明されている。

AOSP で確認した点 / 未確認の点:
- `View.requestPointerCapture()` は `pointerCaptureModes() && relativeCaptureModeByDefault()` が true の場合に `POINTER_CAPTURE_MODE_RELATIVE`、それ以外では `POINTER_CAPTURE_MODE_ABSOLUTE` を `ViewRootImpl.requestPointerCapture()` へ渡す。
- `requestPointerCapture(int)`、`POINTER_CAPTURE_MODE_UNCAPTURED`、`POINTER_CAPTURE_MODE_ABSOLUTE`、`POINTER_CAPTURE_MODE_RELATIVE` が API surface に追加されている。
- `InputManagerService.requestPointerCapture()` は mode を validate し、native input manager へ渡す。
- `input_framework.aconfig` に `pointer_capture_modes` と `relative_capture_mode_by_default` が追加され、説明文は touchpad gesture を mouse-like event に変換する relative mode default を示す。
- 未確認: `relative_capture_mode_by_default` の製品 default state、native inputflinger 側の exact conversion、touchpad 以外への影響有無。

##### 適用条件

この変更がいつ適用されるかを OS 条件と targetSdkVersion 条件に分けて説明する。

<a id="os-アップデート時の挙動os-update-behavior"></a>

###### OS アップデート時の挙動

- Android 17 に OS アップデートしただけで適用されるか: Yes / Conditional。all apps ページに掲載され、`View.requestPointerCapture()` の default mode 分岐に targetSdkVersion ゲートはない。
- targetSdkVersion に依存しない根拠: 原文に targetSdkVersion 条件がなく、AOSP の `View.requestPointerCapture()` は feature flag のみで relative / absolute を分岐する。
- Android 16 以前での挙動: Android 16 の `requestPointerCapture()` は absolute mode 相当の従来挙動。Android 17 では flag 条件により relative mode を default にできる。

<a id="targetsdkversion-37-以上での挙動targetsdkversion-37-behavior"></a>

###### targetSdkVersion 37 以上での挙動

- targetSdkVersion 37 以上で適用されるか: 公式文書上、targetSdkVersion 37 は必要条件ではない。
- Android 17 以外で targetSdkVersion 37 にした場合の挙動: Unknown。公式文書は Android 17 platform behavior として説明している。
- opt-out / temporary override の有無: absolute coordinate behavior が必要な場合は `View.requestPointerCapture(View.POINTER_CAPTURE_MODE_ABSOLUTE)` を明示的に呼び出す。

<a id="その他の条件other-conditions"></a>

###### その他の条件

- 端末・形態: touchpad input device が存在する device。laptop、tablet + keyboard / trackpad、desktop mode、external touchpad などが候補。
- API usage: app が pointer capture を request し、`onCapturedPointerEvent(MotionEvent)` などで captured event を処理する。
- input device condition: 公式文書の対象は touchpad。mouse / stylus / touchscreen などの扱いは未確認。
- app behavior condition: captured event の `MotionEvent` を absolute coordinate として扱う場合に影響が大きい。
- not affected / lower risk: pointer capture を使わない app、touchpad event を処理しない app、relative delta を前提にした pointer capture 実装。

#### 影響分析

<a id="影響を受ける可能性があるアプリpotentially-affected-apps"></a>

##### 影響を受ける可能性があるアプリ

- pointer capture を使う game。
- remote desktop、VNC、cloud gaming、game streaming、PC streaming app。
- emulator、virtualization、container、remote control app。
- drawing、CAD、editor、3D viewport など pointer movement を細かく扱う productivity app。
- laptop / tablet + touchpad / desktop mode を重視する app。

<a id="影響を受けにくいアプリless-likely-affected"></a>

##### 影響を受けにくいアプリ

- pointer capture を使わない app。
- touchpad input を想定していない app。
- captured pointer event を relative delta として扱っている app。
- touchscreen の通常 touch event のみを扱う app。
- mouse / stylus など touchpad 以外の input device のみを対象にしている app。ただし AOSP tag で device source の扱い確認が必要。

<a id="顧客向けリスクcustomer-facing-risk"></a>

##### 顧客向けリスク

- cursor movement や camera rotation が想定より速い、遅い、または位置ずれする。
- remote desktop / streaming で touchpad 操作が remote cursor の absolute position と合わない。
- drawing / CAD / editor で drag、pan、selection、viewport 操作が誤動作する。
- automated input tests が captured touchpad event の座標前提で失敗する。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-chrome-remote-desktop--microsoft-remote-desktop-のような-remote-desktop"></a>

##### 例1: Chrome Remote Desktop / Microsoft Remote Desktop のようなリモートデスクトップ

- 具体サービス例: Chrome Remote Desktop、Microsoft Remote Desktop、Splashtop、Parsec。
- 影響を受ける実装パターン: pointer capture 中の touchpad event を absolute coordinate として remote cursor へ送る実装。
- 発生条件: Android 17 で touchpad pointer capture が relative event を返し、アプリが absolute coordinate 前提のまま処理する場合。
- ユーザーに見える症状: remote cursor が飛ぶ、移動量が過大 / 過小になる、drag selection がずれる可能性。
- 技術的に起きていること: captured touchpad event の default が relative delta になり、従来の座標変換処理と合わなくなる。
- 推奨対応シーン: remote desktop / game streaming / VNC 系の pointer capture path を Android 17 touchpad で検証する。
- 検証観点: touchpad、mouse、touchscreen を分け、absolute mode が必要な画面では `requestPointerCapture(int)` の利用可否を確認する。
- 根拠: 公式文書の touchpad pointer capture default 変更、`View.requestPointerCapture(int)` / `InputManagerService.requestPointerCapture()` の AOSP source context。
- Confidence（信頼度）: Low。列挙した個別サービスの実装と発生有無は未確認のため。
- 注意: 上記サービスで発生確認した事実ではない。実際の影響は pointer capture の利用有無と入力変換実装に依存する。

<a id="例2example-2-minecraft--roblox--geforce-now-のような-camera--viewport-操作"></a>

##### 例2: Minecraft / Roblox / GeForce NOW のような カメラ / ビューポート操作

- 具体サービス例: Minecraft、Roblox、GeForce NOW、Unity / Unreal Engine 製の 3D editor や game。
- 影響を受ける実装パターン: captured pointer movement を camera rotation、viewport pan、aiming に使う実装。
- 発生条件: touchpad event を relative delta として扱うべき場面で absolute coordinate 前提の補正を残している場合。
- ユーザーに見える症状: camera rotation が急に速くなる / 遅くなる、視点移動が不安定になる、精密操作が難しくなる可能性。
- 技術的に起きていること: input source / tool type ごとの movement model が変わり、mouse と touchpad を同一処理している箇所の前提が崩れる。
- 推奨対応シーン: laptop / tablet + touchpad、desktop mode、external display での pointer capture QA。
- 検証観点: タッチパッドから取得したイベントの座標系、移動量のスケーリング、Android 17 未満との互換性を保つ wrapper。
- 根拠: 公式文書の relative event default と absolute mode 明示 request の説明。
- Confidence（信頼度）: Low。
- 注意: 上記サービスで発生確認した事実ではない。game engine / input library ごとの検証が必要。

### 対応と検証

<a id="対応候補recommended-action-candidates"></a>

#### 対応候補

<a id="実装対応implementation"></a>

##### 実装対応

- pointer capture を使う箇所を棚卸しし、touchpad event を absolute coordinate と relative delta のどちらとして扱っているか確認する。
- relative motion event を前提にできる機能では、Android 17 の default behavior に合わせて delta-based processing に整理する。
- absolute coordinate behavior が必要な場合は、Android 17 以上で `requestPointerCapture(int)` に `View.POINTER_CAPTURE_MODE_ABSOLUTE` を指定する。
- source / tool type / input device を確認し、touchpad、mouse、stylus、touchscreen の処理を同一視しない。
- Android 17 未満との互換性を保つため、新 API 呼び出しは API level guard または reflection / compatibility wrapper で分岐する。

<a id="検証対応testing"></a>

##### 検証対応

- Android 16 / targetSdkVersion 36 で pointer capture 中の touchpad event baseline を確認する。
- Android 17 / targetSdkVersion 36 と Android 17 / targetSdkVersion 37 の両方で、touchpad pointer capture の event coordinates / axes / deltas を確認する。
- `requestPointerCapture()` と `requestPointerCapture(View.POINTER_CAPTURE_MODE_ABSOLUTE)` の挙動を分けて確認する。
- touchpad、mouse、touchscreen、stylus を別々に確認する。
- remote pointer mapping、camera control、drag、pan、selection、viewport navigation など、座標解釈に依存する user flow を確認する。
- `onCapturedPointerEvent()` で `action`、`source`、`deviceId`、`getX()`、`getY()`、`AXIS_HSCROLL`、`AXIS_VSCROLL` を記録する。
- 1 本指での移動が `ACTION_MOVE` と X / Y 方向の相対移動量、2 本指でのスクロールが `ACTION_SCROLL` と scroll axis、イベントソースが `SOURCE_MOUSE_RELATIVE` になることを確認する。
- タッチパッドの端まで指を移動し、指を持ち上げて中央へ置き直した後、同じ方向へ操作を続ける。置き直した瞬間にカーソル、カメラ、viewport が飛ばないことを確認する。

イベントログとユーザー操作は分けて判定する。相対移動量が正しく届いていても、アプリが `getX()` / `getY()` を絶対座標として扱うと、カーソルがほとんど動かない、カメラの回転量が過大になる、ドラッグや選択位置が飛ぶ、といった不具合が起こりうる。イベント単位のテストではシステムからの通知内容を確認し、ユーザー操作単位のテストではアプリによる座標の解釈まで確認する。

<a id="顧客説明候補customer-explanation"></a>

##### 顧客説明候補

Android 17 では、touchpad を pointer capture 中に使った場合、default で relative motion event が app に届くようになります。pointer capture 中の touchpad event を absolute coordinate として扱っている app では、cursor movement や remote pointer mapping が変わる可能性があります。従来の absolute coordinate behavior が必要な場合は、Android 17 の新 API `requestPointerCapture(int)` で `View.POINTER_CAPTURE_MODE_ABSOLUTE` を指定してください。

<a id="検証マトリクスverification-matrix"></a>

#### 検証マトリクス

| 端末 OS | targetSdkVersion | アプリ条件 | 期待挙動 |
| --- | --- | --- | --- |
| Android 16 | 36 | touchpad + pointer capture | baseline。captured event が absolute / relative のどちらとして届くか確認。 |
| Android 17 | 36 | touchpad + pointer capture + default request | flag 条件を満たす場合、`requestPointerCapture()` は relative mode を default request する。 |
| Android 17 | 37 | touchpad + pointer capture + default request | targetSdkVersion 36 と同様の可能性。公式文書に targetSdkVersion 条件なし。 |
| Android 17 | 36 / 37 | touchpad + `POINTER_CAPTURE_MODE_ABSOLUTE` | absolute coordinate behavior を request できることを確認する。 |
| Android 17 | 36 / 37 | mouse / stylus / touchscreen + pointer capture | touchpad 以外への影響範囲を確認する。 |

追加の操作確認:
- 1 本指での移動、2 本指でのスクロール、指の持ち上げ / 置き直しについて、イベントの順序を記録する。
- リモートカーソル、カメラ回転、ドラッグ、パン、選択、viewport navigation の操作を期待どおり継続できることを確認する。

<a id="未解決事項open-questions"></a>

#### 未解決事項

- `relative_capture_mode_by_default` の製品 default state はどの build / release config で有効になるか。
- native inputflinger 側で relative / absolute mode がどのように touchpad event conversion に反映されるか。
- touchpad 判定は `InputDevice` source、device class、kernel event、InputReader classification のどれに基づくか。
- API reference に記載された `getX()` / `getY()`、`AXIS_VSCROLL` / `AXIS_HSCROLL`、`SOURCE_MOUSE_RELATIVE` と、実機で観測するイベントが一致するか。
- mouse、stylus、touchscreen、trackball、external pointing device への影響範囲。

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

ページタイトル:
- Behavior changes: all apps

ページ URL:
- https://developer.android.com/about/versions/17/behavior-changes-all

ページ種別:
- all apps

セクションタイトル:
- Touchpads deliver relative events by default during pointer capture

検証対象の原文:
- Android 17 から、touchpad は pointer capture 中に absolute coordinates ではなく relative motion events を default で deliver する。
- 既存の absolute coordinate behavior が必要な app は、Android 17 で導入された `requestPointerCapture(int)` API を使い、`View.POINTER_CAPTURE_MODE_ABSOLUTE` を渡して request する。

<a id="解釈interpretation"></a>

##### 解釈

この変更は、pointer capture 中に touchpad input が app へ渡される default mode を変える挙動変更である。touchpad の captured event を relative delta として処理する app には自然な挙動になる一方、absolute coordinate を前提にした app では入力解釈が変わる可能性がある。

顧客向けには「pointer capture 全体が変わる」ではなく、「touchpad device の pointer capture default が relative event になる」と説明する必要がある。mouse、stylus、touchscreen など他 device source への影響範囲は AOSP tag で確認が必要である。

<a id="利用イメージinteraction-model"></a>

###### 利用イメージ

absolute mode は、タッチパッド上の指の位置をそのまま伝える。例えば、`500 -> 600 -> 750` という座標列をカーソル移動に使うには、アプリ側で前回値との差分を計算する必要がある。指がタッチパッドの端に到達すると、それ以上同じ方向へ動かし続けられない。また、指を持ち上げて中央へ置き直したときに生じる `950 -> 400` のような座標変化を、実際の移動ではなく置き直しとして除外する処理も必要になる。

relative mode は、指の位置ではなく、前回からの移動量をマウス移動と同じ形式で伝える。指を持ち上げて置き直してもカーソルやカメラを動かさず、その後も操作を続けられる。そのため、リモートデスクトップ、ゲーム内カメラ、viewport navigation のように、物理的なタッチパッドの端を越えて連続操作したい用途に適している。

公式 API reference に記載されたイベントは次のとおりである。

- 1 本指での移動: `MotionEvent.ACTION_MOVE`。X / Y 方向の相対移動量は `MotionEvent.getX()` / `getY()` から取得する。
- 2 本指でのスクロール: `MotionEvent.ACTION_SCROLL`。スクロール量は `AXIS_VSCROLL` / `AXIS_HSCROLL` から取得する。
- イベントソース: `InputDevice.SOURCE_MOUSE_RELATIVE`。
- マウスイベント: capture mode にかかわらず、同じ形式で通知される。

relative mode が常に適切とは限らない。タッチパッド上の正確な指の位置、生のタッチ情報、独自のジェスチャー認識を必要とする描画機能やカスタム入力では、`POINTER_CAPTURE_MODE_ABSOLUTE` を明示する必要がある。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

##### チェックアウト状態

確認コマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list 'android-17*'
```

結果:
- `frameworks-base` の `status --short` は空で、未コミット変更 は確認されなかった。
- `android-16.0.0_r4` tag は存在する。
- `android-17.0.0_r1` tag は local checkout に存在する。

根拠上の制約:
- ソース根拠 は `android-16.0.0_r4` と `android-17.0.0_r1` の明示的な tag 比較、および `android-17.0.0_r1` 上の symbol 確認に限定した。
- `frameworks-base` working tree は clean のため、ローカル作業ツリーの変更 を platform 根拠 として誤採用するリスクは確認されていない。
- native inputflinger 側の exact conversion と flag default は未確認のため、confidence は Medium に留める。

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `core/java/android/view/View.java`
- `core/java/android/view/MotionEvent.java`
- `core/java/android/view/InputDevice.java`
- `core/java/android/view/ViewRootImpl.java`
- `services/core/java/com/android/server/input/InputManagerService.java`
- `core/java/android/hardware/input/input_framework.aconfig`
- `core/api/current.txt`

注記:
- `android-17.0.0_r1`のframework境界までは確認済みだが、実際のinput dispatchを担うinputflinger / native service側のprojectとexact conversionは未確認であり、追加evidence対象として残る。

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 16 の基準挙動（baseline） | Android 17 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `View.requestPointerCapture()` | `ViewRootImpl.requestPointerCapture(POINTER_CAPTURE_MODE_ABSOLUTE)` を呼ぶ。 | `pointerCaptureModes() && relativeCaptureModeByDefault()` が true なら `POINTER_CAPTURE_MODE_RELATIVE`、それ以外は `POINTER_CAPTURE_MODE_ABSOLUTE` を渡す。 | pointer capture default mode を決める app API entry point。 |
| `View.requestPointerCapture(int)` | API surface なし。 | explicit mode selection API として追加。 | absolute behavior が必要な場合の mitigation API。 |
| `POINTER_CAPTURE_MODE_*` constants | API surface なし。 | `UNCAPTURED` / `ABSOLUTE` / `RELATIVE` が追加。 | touchpad captured event の mode を app が指定するための API。 |
| `InputManagerService.requestPointerCapture()` | mode 引数なし、または absolute 前提。 | mode を validate し native input manager に渡す。 | framework から native input stack へ mode を伝える境界。 |
| `input_framework.aconfig` | pointer capture mode flags なし。 | `pointer_capture_modes` と `relative_capture_mode_by_default` が追加。 | default relative mode が feature flag で制御される根拠。 |

必須記入項目:
- 入口 / 呼出元: app の `requestPointerCapture()` / `requestPointerCapture(int)` -> `ViewRootImpl.requestPointerCapture(mode)` -> `InputManagerService.requestPointerCapture()` -> native input manager -> captured `MotionEvent` delivery -> `onCapturedPointerEvent(MotionEvent)`。
- 関連クラス・サービスの責務: pointer capture request、input device classification、motion event coordinate mode、captured event dispatch。
- アプリAPI・システムイベントから変更箇所への経路: app が pointer capture を request -> `View.requestPointerCapture()` が default mode を選ぶ -> touchpad event が発生 -> native input stack が選択された capture mode に従って event を deliver -> app が absolute coordinate を必要とする場合は `POINTER_CAPTURE_MODE_ABSOLUTE` を指定する。
- 関連しない経路を除外した理由: `InputDevice` / `MotionEvent` の documentation-only diff は source / tool type 説明の補助 evidence とし、primary gate evidence には `View.requestPointerCapture()` と `InputManagerService.requestPointerCapture()` を採用した。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| `View.requestPointerCapture()` が既定の mode を選ぶ処理、`requestPointerCapture(int)`、`POINTER_CAPTURE_MODE_*`、mode を認識する `InputManagerService` が Android 17 tag に追加 | 既定値の変更 / 挙動を選択できる API の追加 | タッチパッドの pointer capture は relative mode が既定となり、absolute mode を明示的に要求できる | Medium。framework の境界までは確認済みだが、native 側での変換と製品版における flag の既定値は未確認。 |

必須分類:
- Added behavior: `requestPointerCapture(int)` と pointer capture mode の定数が追加されたことを確認した。
- Removed behavior: `requestPointerCapture()` が常に absolute mode 相当を request する挙動は、flag 条件下では relative mode default に置き換わる。
- Changed condition: touchpad device かつ pointer capture 中、かつ `pointer_capture_modes` / `relative_capture_mode_by_default` が有効な場合に event mode が変わる。
- Changed default: 該当。`View.requestPointerCapture()` の default mode が flag 条件下で `POINTER_CAPTURE_MODE_RELATIVE` になる。
- No behavior change: 該当しない。少なくとも `View` API boundary と `InputManagerService` boundary では source diff が確認できる。

### 調査情報と参照

<a id="基本情報metadata"></a>

#### 基本情報

<a id="調査対象-android-バージョンandroid-versions"></a>

##### 調査対象 Android バージョン

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

以前の targetSdkVersion:
- 36

対象 targetSdkVersion:
- 37

<a id="behavior-change-文書behavior-change-source"></a>

<a id="behavior-change-文書"></a>

##### 挙動変更の公式文書

文書:
- https://developer.android.com/about/versions/17/behavior-changes-all

関連文書:
- https://developer.android.com/reference/android/view/View#requestPointerCapture()
- https://developer.android.com/reference/android/view/View#requestPointerCapture(int)
- https://developer.android.com/reference/android/view/View#onCapturedPointerEvent(android.view.MotionEvent)
- https://developer.android.com/reference/android/view/View#POINTER_CAPTURE_MODE_RELATIVE
- https://developer.android.com/reference/android/view/View#POINTER_CAPTURE_MODE_ABSOLUTE
- https://developer.android.com/reference/android/view/MotionEvent
- https://developer.android.com/reference/android/view/InputDevice

セクション:
- Touchpads deliver relative events by default during pointer capture

ページ種別:
- Behavior changes: all apps

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-15

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

### 所有者の判断

<a id="人間の判断欄human-decision"></a>


最終優先度:
- 人間による判断が必要

最終影響度:
- 人間による判断が必要

顧客通知要否（Customer Communication Required）:
- 人間による判断が必要

リリース判断:
- 人間による判断が必要

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date-1"></a>

##### 調査日

- 2026-08-22

<a id="公式ドキュメント再確認original-documentation-recheck"></a>

##### 公式ドキュメント再確認

- Android 17 の all-apps / target Behavior Change ページを再取得し、このレポートが参照する公式 section の掲載と適用範囲を再確認した。
- 公式ページの最終更新表示: all-apps / target: 2026-08-14 UTC。
- Android 17 compat framework 一覧は 2026-08-22 時点でも HTTP 404 のため、公式 Behavior Change 文書と AOSP annotation / gate を正とした。
- 既存の引用は短い要約として扱い、適用条件は公式ページ種別と AOSP gate の両方で再評価した。

<a id="aosp-証拠ワークスペースaosp-evidence-workspaces"></a>

##### AOSP 証拠ワークスペース


###### `platform/frameworks/base`

- AOSPプロジェクト: `platform/frameworks/base`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/base`
- チェックアウト先: `frameworks-base/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-16.0.0_r4` / `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較先タグ / 解決済みコミット: `android-17.0.0_r1` / `94b4c163b7dfe5ce3607f7bb8456f9573f7de57d`
- 比較コマンド: `git -C frameworks-base diff --no-renames --name-only android-16.0.0_r4 android-17.0.0_r1`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


<a id="ソース文脈差分解釈の再確認source-context-reviewed--diff-interpretation"></a>

##### ソース文脈・差分解釈の再確認

- 各 official remote で Android 16 / 17 の最新通常リリースタグが `android-16.0.0_r4` / `android-17.0.0_r1` のままであることを確認した。
- 上表の project-level `--name-only` 比較を再実行し、既存本文の path / symbol 別 source context、gate、追加・削除・条件変更・既定値変更・差分なしの解釈を再確認した。
- タグと解決済み commit が既存調査の比較対象から変わっていないため、本文の evidence record を別タグへ機械的に置換していない。
- 実機 Observed は新規実施していない。既存の「未実施」「未確認」および不足根拠はそのまま維持した。

<a id="事実facts"></a>

##### 事実

- `android-16.0.0_r4` と `android-17.0.0_r1` は 2026-08-22 時点の最新通常リリースタグである。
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
- 全件再検証の横断記録は [`android17/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 17 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/all/human-input/touchpads-relative-events-pointer-capture-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

#### 対象

Android 17 Behavior Change

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

以前の targetSdkVersion:
- 36

対象 targetSdkVersion:
- 37

<a id="早見マトリクス"></a>

#### 早見表

| シナリオ | 影響 |
| --- | --- |
| Android 17 / targetSdkVersion 36 | flag 条件を満たす場合、touchpad + pointer capture で default relative motion event が届く可能性。 |
| Android 17 / targetSdkVersion 37 | targetSdkVersion 36 と同様の可能性。公式文書に targetSdkVersion 条件なし。 |
| Android 17 / targetSdkVersion 37 + 必須条件 | absolute coordinate 前提の pointer capture 実装で cursor movement / remote pointer mapping が変わる可能性。 |

<a id="テストマトリクス"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 16 | 36 | baseline。touchpad + pointer capture の event coordinate behavior を確認。 |
| Android 17 | 36 | touchpad captured event は default relative motion event として届くと公式文書は説明。 |
| Android 17 | 37 | targetSdkVersion 36 と同じ期待。targetSdkVersion 条件は公式文書に記載なし。 |

イベント単位のテストでは、1 本指での移動が `ACTION_MOVE` と相対値の `getX()` / `getY()`、2 本指でのスクロールが `ACTION_SCROLL` と `AXIS_VSCROLL` / `AXIS_HSCROLL` になること、およびイベントソースが `SOURCE_MOUSE_RELATIVE` になることを確認する。ユーザー操作単位のテストでは、タッチパッドの端から指を置き直したときに、カーソル、カメラ、ドラッグ、パン、選択位置が飛ばずに操作を続けられることを確認する。

#### 顧客向け説明

Android 17 では、touchpad を pointer capture 中に使った場合、default で relative motion event が app に届くようになります。absolute coordinate 前提の実装では cursor movement や remote pointer mapping が変わる可能性があります。

従来の absolute coordinate behavior が必要な場合は、Android 17 の `requestPointerCapture(int)` で `View.POINTER_CAPTURE_MODE_ABSOLUTE` を指定してください。

<a id="根拠evidence"></a>

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-all
- 検証対象の原文: Android 17 から、touchpad は pointer capture 中に absolute coordinates ではなく relative motion events を default で deliver する。
- AOSP ファイル: `View.java`, `ViewRootImpl.java`, `InputManagerService.java`, `input_framework.aconfig`, `core/api/current.txt`
- AOSP ソース文脈: app `requestPointerCapture()` -> `ViewRootImpl.requestPointerCapture(mode)` -> `InputManagerService.requestPointerCapture()` -> native input manager。
- 差分解釈: changed default / API addition。`requestPointerCapture()` default が flag 条件下で relative mode になり、`requestPointerCapture(int)` と `POINTER_CAPTURE_MODE_*` が追加された。
- ゲート結論: Android 17 で pointer capture を使い、touchpad event を扱う場合に影響し得る。targetSdkVersion ゲート / compat Change ID は確認されず、aconfig flag と device input condition に依存する。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](touchpads-relative-events-pointer-capture.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
