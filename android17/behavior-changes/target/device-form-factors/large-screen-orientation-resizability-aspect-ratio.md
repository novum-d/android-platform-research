

# 大画面で画面向き・リサイズ可否・アスペクト比制約を無視するプラットフォーム API の変更（sw >= 600dp）

## 結論と対応

Android17/target37以上では大画面のorientation・resizability・aspect ratio制約無視へのopt-outが利用できなくなる。Android16で導入されたtarget36制約無視と、17でのopt-out撤廃を分ける。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 固定向きや固定比率に依存するUIをwindowサイズ変化へ対応させ、propertyだけの回避策を外す。

### 主な未確認・制約

- OEM overrideと各端末window形態の実機表示は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- sw>=600dpの対象大画面、target37以上、game等の除外とOEM treatment。
- activity/app property、universal-resize gateを分離。

### OS更新・targetSdkVersion・Compat条件

ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT357141415/@EnabledAfter(VANILLA_ICE_CREAM)。AppCompatResizeOverrides.DISABLE_OPT_OUT...447301631/@EnabledAfter(BAKLAVA)。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 固定向きや固定比率に依存するUIをwindowサイズ変化へ対応させ、propertyだけの回避策を外す。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4/target36では357141415の大画面制約無視が対象となるが、PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITYによるapp/activity opt-outが利用できる。game等の例外は別条件。
- 比較先・旧target（36）の期待挙動: Android17/target36では447301631のdefaultが無効でopt-out propertyを読む従来互換経路が残る。大画面の基本制約無視gateはtarget36以上で有効。
- 比較先・新target（37）の期待挙動: Android17/target37では447301631がdefault有効になり、opt-out propertyより先にfalseを返す。sw>=600dpの対象画面・game/OEM等の例外をそろえて評価する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- OEM overrideと各端末window形態の実機表示は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Platform API changes to ignore orientation, resizability, and aspect ratio constraints on large screens (sw>=600dp)](https://developer.android.com/about/versions/17/behavior-changes-17#large-screen-ignore-constraints)
- 検証対象の説明: Android16で許可された大画面制約無視のopt-outはtarget37以上では利用できない。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/android/content/pm/ActivityInfo.java` — `UNIVERSAL_RESIZABLE_BY_DEFAULT`。Android16 target36から大画面の制約無視を有効化する357141415の既存gateを確認。17のopt-out撤廃のgateとは分ける。
- `platform/frameworks/base` / `services/core/java/com/android/server/wm/AppCompatResizeOverrides.java` — `DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT / allowRestrictedResizability`。447301631がtarget37でtrueならapp/activityのopt-out propertyを読む前にfalseを返す。16の制約無視に対するopt-outが17で失効する根拠。

### 差分解釈

Android 16側の該当pathを明示diffし、Android 17で追加または更新された条件と比較した。

比較元で確認した挙動: Android16r4/target36では357141415の大画面制約無視が対象となるが、PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITYによるapp/activity opt-outが利用できる。game等の例外は別条件。

Android 17 r1 → r2で再確認した点: gateとopt-out property無効化の主経路は維持。r2はvirtual-gamepad等の周辺overrideが追加されており、別条件を混同しない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT357141415/@EnabledAfter(VANILLA_ICE_CREAM)。AppCompatResizeOverrides.DISABLE_OPT_OUT...447301631/@EnabledAfter(BAKLAVA)。」であり、分類 `TARGET_SDK_37_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

OEM overrideと各端末window形態の実機表示は未検証。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android17/target37以上では大画面のorientation・resizability・aspect ratio制約無視へのopt-outが利用できなくなる。Android16で導入されたtarget36制約無視と、17でのopt-out撤廃を分ける。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [大画面で画面向き・リサイズ可否・アスペクト比制約を無視するプラットフォーム API の変更（sw >= 600dp）の要約](../../../summaries/target/device-form-factors/large-screen-orientation-resizability-aspect-ratio-summary.md)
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
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/wm/AppCompatResizeOverrides.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/wm/AppCompatResizeOverrides.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/content/pm/ActivityInfo.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/content/pm/ActivityInfo.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/wm/DisplayContent.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/wm/DisplayContent.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/wm/ActivityTaskManagerService.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/wm/ActivityTaskManagerService.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/wm/ActivityRecord.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/wm/ActivityRecord.java
```

## 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_37_CONDITIONAL` → `TARGET_SDK_37_CONDITIONAL`。信頼度: High → High。
- 今回の差分解釈: gateとopt-out property無効化の主経路は維持。r2はvirtual-gamepad等の周辺overrideが追加されており、別条件を混同しない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、targetSdkVersion 37 以上のアプリについて、Android 16 で許されていた大画面制約無視への opt-out が利用できなくなる。対象は `sw >= 600dp` の大画面で、orientation、resizability、aspect ratio の制約を platform が無視し、アプリを available area に合わせて表示する変更である。

AOSP では、Android 16 で導入された制約無視の gate `UNIVERSAL_RESIZABLE_BY_DEFAULT = 357141415L` と、Android 17 で opt-out property を無効化する gate `DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT = 447301631L` を確認した。後者の comment は、`android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` が Android 17 / API level 37 から効かなくなると明記している。

固定 portrait、non-resizable、固定 aspect ratio を前提にした UI は、tablet、foldable、desktop windowing、multi-window で表示崩れや想定外の resize が起きる可能性がある。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

#### 最初に確認する対応候補

- 必須対応候補: Android 16 opt-out property、`screenOrientation`、`resizeableActivity`、`minAspectRatio` / `maxAspectRatio`、`setRequestedOrientation()` 依存を棚卸しする。

- 対応候補: `sw >= 600dp` の tablet / foldable / desktop windowing でレイアウトを検証する。

- 例外確認: game category、user aspect ratio setting、`sw < 600dp`。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- TARGET_SDK_37_CONDITIONAL

公式文書からの適用条件判断:
- Android 16 では targetSdkVersion 36 以上のアプリに対し、大画面で orientation / aspect ratio / resizability restrictions を無視する変更が導入され、SDK 36 では opt-out が可能だった。
- Android 17 / targetSdkVersion 37 以上では、この opt-out が利用できなくなる。
- AOSP では Android 16 側の gate として `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT = 357141415L` が `@EnabledAfter(VANILLA_ICE_CREAM)`、Android 17 側の opt-out 無効化 gate として `AppCompatResizeOverrides.DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT = 447301631L` が `@EnabledAfter(BAKLAVA)` として定義されている。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | 主条件ではない | opt-out 無効化は `@EnabledAfter(targetSdkVersion = BAKLAVA)`。 |
| targetSdkVersion 37 以上が必要か | Yes | `DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT` が Android 17 target 相当で enabled。 |
| 追加の実行時条件があるか | ある | 大画面 `sw >= 600dp`、game 例外、orientation / aspect ratio / resizability restriction、opt-out property の有無。 |
| Compat Change ID が関係するか | Yes | `UNIVERSAL_RESIZABLE_BY_DEFAULT = 357141415L`、`DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT = 447301631L`。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [ ] targetSdkVersion に関係なく Android 17 の全アプリへ適用
- [ ] Android 17 以上かつ targetSdkVersion 37 以上で適用
- [x] targetSdkVersion 37 以上かつ追加の実行時条件を満たす場合に適用
- [ ] Mainline / Google Play system update に依存
- [ ] API 追加のみであり、挙動変更ではない
- [ ] 未確認 / 追加 evidence が必要

必要な実行時条件:
- Androidバージョン: Android 17 以上。
- targetSdkVersion: 37 以上。
- Display condition: `smallestScreenWidthDp >= WindowManager.LARGE_SCREEN_SMALLEST_SCREEN_WIDTH_DP`、つまり `sw >= 600dp`。
- App condition: game category ではないこと。AOSP `canBeUniversalResizeable` は `ApplicationInfo.CATEGORY_GAME` を除外する。
- Manifest / API condition: `screenOrientation`、`resizeableActivity`、`minAspectRatio` / `maxAspectRatio`、`setRequestedOrientation()` などの制約に依存していること。
- Opt-out condition: Android 16 では `android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` による opt-out があり得るが、Android 17 target では `DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT` により無効化される。

Compat framework:
- Change ID: `357141415L`
- 変更名: `UNIVERSAL_RESIZABLE_BY_DEFAULT`
- 既定状態: `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.VANILLA_ICE_CREAM)`。targetSdkVersion 36 以上で enabled。
- Change ID: `447301631L`
- 変更名: `DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT`
- 既定状態: `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`。targetSdkVersion 37 以上で enabled。
- テスト時に切り替え可能か: compat change として切り替え可能。

分類信頼度:
- High

分類根拠:
- 公式文書は Android 17 target で Android 16 opt-out が利用不可になると説明している。
- AOSPの`ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT`は固定方向 / aspect ratio / サイズ変更可否の制約を無視し、appがavailable areaをfillするchangeと説明している。
- AOSP `AppCompatResizeOverrides.DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT` は opt-out property が Android 17 / API 37 から効かなくなると comment している。
- AOSP `DisplayContent.isLargeScreen` は `smallestScreenWidthDp >= WindowManager.LARGE_SCREEN_SMALLEST_SCREEN_WIDTH_DP` を大画面条件に使う。
- AOSPの`ActivityRecord.canBeUniversalResizeable`はlarge screenかつ`UNIVERSAL_RESIZABLE_BY_DEFAULT` enabledの場合に、あらゆるウィンドウサイズへ変更可能とする判定の候補にする。

<a id="変更内容what-changed"></a>

#### 変更内容

公式文書上の変更点:
- Android 16 で targetSdkVersion 36 以上に `UNIVERSAL_RESIZABLE_BY_DEFAULT` 相当の制約無視が導入された。
- Android 16 / SDK 36 では opt-out が可能だった。
- Android 17 / targetSdkVersion 37 以上では opt-out が利用不可。
- `screenOrientation`、`resizeableActivity`、`minAspectRatio` / `maxAspectRatio`、`setRequestedOrientation()` / `getRequestedOrientation()` が大画面で無視され得る。
- game や user aspect ratio setting などの例外がある。

AOSP で確認した変更点:
- `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT`は固定方向 / aspect ratio / サイズ変更可否の制約を無視し、available areaをfillするchangeとして定義される。
- `UNIVERSAL_RESIZABLE_BY_DEFAULT` は `@EnabledAfter(VANILLA_ICE_CREAM)` で、Android 16 target 以上に対応する。
- `AppCompatResizeOverrides.DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT` は opt-out property を Android 17 / API 37 から無効化する。
- `DisplayContent.isLargeScreen` は `smallestScreenWidthDp >= 600dp` を大画面判定として使う。
- `DisplayContent.getIgnoreOrientationRequest`は大画面で画面の向きの要求を既定で無視する。
- `ActivityRecord.canBeUniversalResizeable` は game を除外し、大画面かつ `UNIVERSAL_RESIZABLE_BY_DEFAULT` enabled の場合に universal resizeable 候補にする。

#### 開発者影響

影響を受ける可能性が高いアプリ:
- portrait / landscape 固定を前提にしたアプリ
- `resizeableActivity=false` に依存するアプリ
- `minAspectRatio` / `maxAspectRatio` に依存するアプリ
- tablet / foldable / desktop windowing / multi-window で表示されるアプリ

対応候補:
- Android 16 opt-out property の利用を棚卸しする。
- `screenOrientation`、`resizeableActivity`、`minAspectRatio` / `maxAspectRatio`、`setRequestedOrientation()` 依存を確認する。
- `sw >= 600dp`、fold / unfold、multi-window resize、desktop windowing でレイアウトを検証する。
- game category や user aspect ratio setting 例外に依存する場合は端末別に確認する。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-instagram--tiktok--snapchat-の-portrait-前提画面"></a>

##### 例1: Instagram / TikTok / Snapchat の縦向き前提画面

- 具体サービス例: Instagram Reels、TikTok、Snapchat、LINE VOOM のような縦長動画・投稿画面。
- 影響を受ける実装パターン: `screenOrientation="portrait"`、固定 aspect ratio、`resizeableActivity=false`、Android 16 opt-out property に依存する実装。
- 発生条件: Android 17 / targetSdkVersion 37 以上、大画面 `sw >= 600dp`、game 例外などに該当せず、orientation / aspect ratio / resizability restriction が無視される場合。
- ユーザーに見える症状: tablet / foldable / desktop windowing で想定外の横長・可変サイズ表示になり、動画 crop、操作ボタンの位置ずれ、余白過多が起きる可能性。
- 技術的に起きていること: Android 16で導入された「あらゆるウィンドウサイズへ変更可能とする既定動作」へのopt-outがtargetSdkVersion 37で無効化される。
- 推奨対応シーン: portrait 固定前提の feed / story / camera / editor 画面。
- 検証観点: `sw >= 600dp`、fold / unfold、multi-window resize、desktop windowing、user aspect ratio setting。
- 根拠: `UNIVERSAL_RESIZABLE_BY_DEFAULT`、`DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT`、`allowRestrictedResizability`、`DisplayContent.isLargeScreen` evidence。
- Confidence（信頼度）: High。
- 注意: 上記サービスで発生確認した事実ではない。実際の影響は adaptive layout 実装と端末 policy に依存する。

<a id="例2example-2-paypay--銀行アプリ--証券アプリの固定レイアウト認証画面"></a>

##### 例2: PayPay / 銀行アプリ / 証券アプリの固定レイアウト認証画面

- 具体サービス例: PayPay、三井住友銀行、楽天銀行、SBI証券など、本人確認・取引確認・QR 決済画面を持つアプリ。
- 影響を受ける実装パターン: セキュリティ画面や QR / barcode 画面を portrait 固定・固定サイズ前提で設計している実装。
- 発生条件: targetSdkVersion 37 で large screen 上の orientation / resize / aspect ratio 制限が維持されない場合。
- ユーザーに見える症状: QR code が想定サイズより小さくなる、入力欄や確認ボタンが離れすぎる、本人確認画面のガイドが崩れる可能性。
- 技術的に起きていること: manifest 上の制約や opt-out property よりも WindowManager の大画面 policy が優先される。
- 推奨対応シーン: 決済、本人確認、カメラ撮影、QR / barcode、重要操作 confirmation。
- 検証観点: tablet / foldable、split-screen、freeform / desktop window、font scale、gesture nav。
- 根拠: 公式文書と AOSP の targetSdkVersion 37 opt-out removal / large screen runtime condition。
- Confidence（信頼度）: High。
- 注意: 上記サービスで発生確認した事実ではない。金融・決済アプリは個別のセキュリティ policy と UX 検証が必要。

### 対応と検証

<a id="テスト観点test-matrix"></a>

#### 検証観点

| 端末 OS | targetSdkVersion | Display | Opt-out property | 期待挙動 |
| --- | --- | --- | --- | --- |
| Android 16 | 36 | `sw >= 600dp` | enabled | 制約無視から opt out できる想定。 |
| Android 17 | 36 | `sw >= 600dp` | enabled | Android 16 互換として opt-out が効く想定。 |
| Android 17 | 37 | `sw >= 600dp` | enabled | opt-out property は無効。orientation / resizability / aspect ratio restrictions は無視される想定。 |
| Android 17 | 37 | `sw < 600dp` | enabled/disabled | large screen 条件外。小画面用 policy として別扱い。 |

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

ページタイトル:
- Behavior changes: Apps targeting Android 17 or higher

ページ URL:
- https://developer.android.com/about/versions/17/behavior-changes-17

セクションタイトル:
- Platform API changes to ignore orientation, resizability and aspect ratio constraints on large screens (sw>=600dp)

検証対象の原文:
- Android 16 では API level 36 以上を target するアプリについて、大画面で orientation / aspect ratio / resizability restrictions を無視する Platform API changes が導入された。
- SDK 36 では opt out できたが、Android 17 / API level 37 以上を target するアプリでは opt-out が利用できない。

<a id="解釈interpretation"></a>

##### 解釈

この変更は、large screen で app manifest / runtime API の固定表示制約よりも platform の resize / full area 表示を優先する large-screen compatibility change である。Android 17 target では、Android 16 で許されていた restricted resizability opt-out に依存できなくなる。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

##### チェックアウト状態

根拠利用前に確認したコマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list android-17.0.0_r1
```

結果:
- `frameworks-base` working tree: clean at the time of investigation.
- 比較元タグ: `android-16.0.0_r4` exists.
- 比較先タグ: `android-17.0.0_r1` exists.

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `core/java/android/content/pm/ActivityInfo.java`
- `services/core/java/com/android/server/wm/AppCompatResizeOverrides.java`
- `services/core/java/com/android/server/wm/ActivityRecord.java`
- `services/core/java/com/android/server/wm/DisplayContent.java`
- `services/core/java/com/android/server/wm/ActivityTaskManagerService.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 16 baseline | Android 17 behavior | 関連性 |
| --- | --- | --- | --- |
| `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT` | targetSdkVersion 36 以上で enabled。opt-out 可能 | 引き続き制約無視の中核 gate | 大画面で orientation / aspect ratio / resizability restrictions を無視する change。 |
| `AppCompatResizeOverrides.DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT` | targetSdkVersion 36 では disabled | targetSdkVersion 37 以上で enabled。opt-out property を無効化 | Android 17 target で opt-out 不可になる中核 evidence。 |
| `AppCompatResizeOverrides.allowRestrictedResizability` | opt-out property を読める | change enabled 時は property を読まず false を返す | Android 16 opt-out の無効化 path。 |
| `DisplayContent.isLargeScreen` | `sw >= 600dp` 判定 | 同じ | 大画面条件の implementation。 |
| `DisplayContent.getIgnoreOrientationRequest` | large screenで画面の向きの要求を無視 | 同じ | 大画面で要求した画面の向きを無視するWM path。 |
| `ActivityRecord.canBeUniversalResizeable` | game 以外、大画面かつ change enabled で候補 | 同じ | app category 例外と universal resizeable 判定。 |

Source context の補足:
- 入口 / 呼出元: Activity launch / configuration resolution / display policy / resize policy。
- 関連性: WM policy が display の smallest width、app category、compat change、opt-out property を見て orientation / resize / aspect ratio 制約を尊重するか決める。
- Baseline Android behavior: Android 16 targetでは、あらゆるウィンドウサイズへ変更可能とする判定は有効だがopt-out propertyも有効。
- Target Android behavior: Android 17 target では opt-out property が `DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT` により無効化される。
- Source diff type: changed condition / gate、changed default。
- Excluded code paths: wallpaper / camera output aspect ratio / notification image aspect ratio など、app Activity の大画面表示制約と無関係な aspect ratio code は除外した。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 観測した diff | 解釈 | Behavior Change との関連 | 信頼度 |
| --- | --- | --- | --- |
| `UNIVERSAL_RESIZABLE_BY_DEFAULT @EnabledAfter(VANILLA_ICE_CREAM)` | changed default | Android 16 target 以上で制約無視を有効化 | High |
| `DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT @EnabledAfter(BAKLAVA)` | changed condition / gate | Android 17 target 以上で opt-out property を無効化 | High |
| `allowRestrictedResizability` が change enabled 時に false | removed opt-out behavior | Android 17 target で restricted resizability opt-out が効かない | High |
| `DisplayContent.isLargeScreen` / `getIgnoreOrientationRequest` | runtime condition | `sw >= 600dp`で画面の向きの要求を既定で無視 | High |

<a id="事実観察仮説結論"></a>

#### 事実・観察・仮説・調査上の結論

<a id="事実facts"></a>

##### 事実

- `frameworks-base` の `android-16.0.0_r4` と `android-17.0.0_r1` tag は存在し、調査時点の working tree は clean。
- `ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT = 357141415L`は固定方向 / aspect ratio / サイズ変更可否の制約を無視するchange。
- `UNIVERSAL_RESIZABLE_BY_DEFAULT` は `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.VANILLA_ICE_CREAM)`。
- `AppCompatResizeOverrides.DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT = 447301631L` は Android 17 / API 37 から `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` が効かなくなると comment している。
- `DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT` は `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`。
- `DisplayContent.isLargeScreen` は `smallestScreenWidthDp >= WindowManager.LARGE_SCREEN_SMALLEST_SCREEN_WIDTH_DP` を使う。

<a id="観察observations"></a>

##### 観察

- 公式文書の Android 16 導入 / Android 17 opt-out removal は、AOSP の 2 段階の compat change と一致する。
- Android 17 で新しく「制約無視」が始まるのではなく、Android 16 target で始まった制約無視に対する opt-out が targetSdkVersion 37 で閉じられる。
- game categoryは、あらゆるウィンドウサイズへ変更可能とする判定の対象外として扱われる。

<a id="仮説hypotheses"></a>

##### 仮説

- device user aspect ratio settings で app default behavior を選んだ場合の例外は、`PackageManager` の user aspect ratio override と `OVERRIDE_ANY_ORIENTATION_TO_USER` 周辺 policy によって実装されている。

<a id="結論conclusions"></a>

##### 調査上の結論

- この Behavior Change は `TARGET_SDK_37_CONDITIONAL` と分類する。
- targetSdkVersion 37 以上では、大画面で orientation / resizability / aspect ratio 制約を維持するための Android 16 opt-out に依存できない。
- large screen / foldable / desktop windowing / multi-window で adaptive UI を検証する必要がある。
- 信頼度は High。AOSP gate、opt-out 無効化、large screen 判定、WM policy evidence が確認できた。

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
https://developer.android.com/about/versions/17/behavior-changes-17

関連文書:
- https://developer.android.com/about/versions/16/behavior-changes-16#ignore-orientation
- https://developer.android.com/about/versions/17/changes/ff-restrictions-ignored

セクション:
- Platform API changes to ignore orientation, resizability and aspect ratio constraints on large screens (sw>=600dp)

ページ種別:
- Android 17 以上をターゲットにするアプリ

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-18

<a id="信頼度confidence"></a>

##### 信頼度

- High

### 所有者の判断

<a id="人間の判断欄human-decision"></a>


最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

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

<a id="事実facts-1"></a>

##### 事実

- `android-16.0.0_r4` と `android-17.0.0_r1` は 2026-08-22 時点の最新通常リリースタグである。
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
- 全件再検証の横断記録は [`android17/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 17 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/target/device-form-factors/large-screen-orientation-resizability-aspect-ratio-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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
| Android 16 / targetSdkVersion 36 | large screen 制約無視は有効だが opt-out property が効く。 |
| Android 17 / targetSdkVersion 36 | Android 16 互換として opt-out が効く想定。 |
| Android 17 / targetSdkVersion 37 | opt-out property が無効。large screen で orientation / resizability / aspect ratio restrictions が無視される。 |

<a id="根拠evidence"></a>

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-17
- AOSP: `core/java/android/content/pm/ActivityInfo.java` の `UNIVERSAL_RESIZABLE_BY_DEFAULT = 357141415L`
- AOSP: `UNIVERSAL_RESIZABLE_BY_DEFAULT` は `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.VANILLA_ICE_CREAM)`
- AOSP: `services/core/java/com/android/server/wm/AppCompatResizeOverrides.java` の `DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT = 447301631L`
- AOSP: `DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT` は `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` で、Android 17 / API 37 から opt-out property が効かないと comment している。
- AOSP: `DisplayContent.isLargeScreen` は `smallestScreenWidthDp >= 600dp` を大画面条件にする。
- AOSP: `ActivityRecord.canBeUniversalResizeable`はgameを除外し、大画面かつchange enabledの場合に、あらゆるウィンドウサイズへ変更可能とする判定の候補にする。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](large-screen-orientation-resizability-aspect-ratio.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
