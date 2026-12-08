<a id="messagequeue-の新しい-lock-free-実装"></a>

# MessageQueueの新しいロックフリー実装

## 結論と対応

Android17ではtarget37以上を基本条件としてMessageQueueの新しい並行実装が選ばれる。r2は従来のuseConcurrentMessageQueueInApps overrideを削除する一方、Deli実装にはenableDeliqueueForAllApps overrideを持つため、旧targetは必ずlegacyとは断定しない。

- 主分類: TARGET_SDK_37
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 自社・SDKのMessageQueue非公開reflectionを調べ、公開APIへ移行する。
- target36/37と実際のqueue実装・flagを区別して検証する。

### 主な未確認・制約

- OEMで採用されるqueue実装/flag既定値とSDKごとの実害は未確認。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- USE_NEW_MESSAGEQUEUEのtarget37 default gate、ビルドが採用するCombined/Deli実装、core process/feature override。
- 非公開field/methodへのreflection依存は新実装と分けて評価。

### OS更新・targetSdkVersion・Compat条件

421623328、@EnabledAfter(BAKLAVA)。Combined.computeUseConcurrent=Compat OR coreUID（hostテスト除く）。Deli.computeUseDeliQueue=enableDeliqueueForAllApps OR Compat。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 自社・SDKのMessageQueue非公開reflectionを調べ、公開APIへ移行する。
- target36/37と実際のqueue実装・flagを区別して検証する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4にもCombinedMessageQueue/MessageQueue.javaが存在する。computeUseConcurrentはuseConcurrentMessageQueueInApps flag（Robolectric例外）やcore process条件で選ぶため、一律legacyとは断定しない。
- 比較先・旧target（36）の期待挙動: Android17/target36では421623328のdefaultは無効。ただしCombinedのcore-process経路やDeliのenableDeliqueueForAllApps overrideがあり、全てlegacyとは限らない。
- 比較先・新target（37）の期待挙動: Android17/target37は421623328がdefault有効になり新しい並行queueを選ぶ。採用Combined/Deli実装とoverrideを記録し、private reflection依存は実機/SDKごとに確認する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- OEMで採用されるqueue実装/flag既定値とSDKごとの実害は未確認。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [New lock-free implementation of MessageQueue](https://developer.android.com/about/versions/17/behavior-changes-17#lock-free-messagequeue)
- 検証対象の説明: target37以上ではMessageQueueのlock-free実装が使われ、private field/method reflection依存が壊れ得る。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/android/os/CombinedMessageQueue/MessageQueue.java` — `USE_NEW_MESSAGEQUEUE / computeUseConcurrent`。421623328のtarget37 default gateと、Compat無効時のhost/core-process分岐から実装を選択する。16r4にも同fileとfeature overrideが存在する。
- `platform/frameworks/base` / `core/java/android/os/CombinedDeliMessageQueue/MessageQueue.java` — `USE_NEW_MESSAGEQUEUE / setUseDeliQueue / computeUseDeliQueue`。target37 Compatに加えてenableDeliqueueForAllApps overrideでDeliを選択する。旧targetが必ずlegacyという断定を避ける直接根拠。

### 差分解釈

Android 16側の該当pathを明示diffし、Android 17で追加または更新された条件と比較した。

比較元で確認した挙動: Android16r4にもCombinedMessageQueue/MessageQueue.javaが存在する。computeUseConcurrentはuseConcurrentMessageQueueInApps flag（Robolectric例外）やcore process条件で選ぶため、一律legacyとは断定しない。

Android 17 r1 → r2で再確認した点: 両CombinedでuseConcurrentMessageQueueInApps ORを削除。DeliにenableDeliqueueForAllAppsを追加、setUseDeliQueue(false)も当flagが有効ならfalseを固定しない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「421623328、@EnabledAfter(BAKLAVA)。Combined.computeUseConcurrent=Compat OR coreUID（hostテスト除く）。Deli.computeUseDeliQueue=enableDeliqueueForAllApps OR Compat。」であり、分類 `TARGET_SDK_37` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

OEMで採用されるqueue実装/flag既定値とSDKごとの実害は未確認。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android17ではtarget37以上を基本条件としてMessageQueueの新しい並行実装が選ばれる。r2は従来のuseConcurrentMessageQueueInApps overrideを削除する一方、Deli実装にはenableDeliqueueForAllApps overrideを持つため、旧targetは必ずlegacyとは断定しない。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [MessageQueueの新しいロックフリー実装の要約](../../../summaries/target/core-functionality/messagequeue-lock-free-summary.md)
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
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/app/compat/CompatChanges.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/app/compat/CompatChanges.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/os/Handler.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/os/Handler.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/app/ActivityThread.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/app/ActivityThread.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/os/Looper.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/os/Looper.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/os/LegacyMessageQueue/MessageQueue.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/os/LegacyMessageQueue/MessageQueue.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/os/CombinedMessageQueue/MessageQueue.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/os/CombinedMessageQueue/MessageQueue.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/os/CombinedDeliMessageQueue/MessageQueue.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/os/CombinedDeliMessageQueue/MessageQueue.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/com/android/internal/compat/CompatibilityRules.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/com/android/internal/compat/CompatibilityRules.java
```

## 所有者の判断

最終優先度:
- 人間による判断が必要

最終影響度:
- 人間による判断が必要

リリース判断:
- 人間による判断が必要

顧客通知優先度:
- 人間による判断が必要

次に必要な人間の判断:
- targetSdkVersion 37 対応時に、MessageQueue private reflection 利用の棚卸しをどの優先度で顧客へ案内するかを判断する。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_37` → `TARGET_SDK_37`。信頼度: High → High。
- 今回の差分解釈: 両CombinedでuseConcurrentMessageQueueInApps ORを削除。DeliにenableDeliqueueForAllAppsを追加、setUseDeliQueue(false)も当flagが有効ならfalseを固定しない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、targetSdkVersion 37 以上のアプリに対して `android.os.MessageQueue` の新しい lock-free 実装が適用される、と公式 Behavior Change 文書は説明している。性能改善と missed frame 削減が目的だが、`MessageQueue` の private field / private method を reflection で参照しているアプリやライブラリは壊れる可能性がある。

AOSP では `USE_NEW_MESSAGEQUEUE = 421623328L` が `@EnabledAfter(targetSdkVersion = BAKLAVA)` として定義され、`MessageQueue.computeUseConcurrent()` がこの compat change を見て新しい concurrent implementation を選択する。したがって OS アップデートだけではなく、Android 17 上で targetSdkVersion 37 以上にしたときの変更として分類できる。

- 主分類: TARGET_SDK_37
- 信頼度: High

#### 最初に確認する対応候補

- `android.os.MessageQueue` の private field / private method へ reflection している自社コードがないか確認する。

- サードパーティ SDK に `MessageQueue` reflection、main thread hook、message queue instrumentation が含まれていないか確認する。

- targetSdkVersion 37 更新前に Android 17 device / emulator で起動、画面遷移、メインスレッド監視、performance monitoring をテストする。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- `Flags.useConcurrentMessageQueueInApps()`の端末設定の既定値がOEM imageでどう設定されるかと、非公開構造へのreflectionに依存するSDKごとの実害は未確認。
- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

#### 分類スナップショット

主分類:
- TARGET_SDK_37

公式文書からの初期適用条件判断:
- targetSdkVersion 37 以上のアプリに適用される変更として扱う。
- AOSP では `USE_NEW_MESSAGEQUEUE` Change ID が `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` として定義され、Android 16 / API 36 より後、すなわち targetSdkVersion 37 以上で デフォルト有効 になる。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | No | `USE_NEW_MESSAGEQUEUE` は `@EnabledAfter(targetSdkVersion = BAKLAVA)` の compat change。targetSdkVersion 36 では デフォルト有効 ではない。 |
| targetSdkVersion 37 以上が必要か | Yes | 公式文書と AOSP の `@EnabledAfter(BAKLAVA)` が一致する。 |
| 追加の実行時条件があるか | Yes | 互換性リスクは `MessageQueue` private field / private method への reflection に依存するコードで顕在化する。 |
| Compat Change ID が関係するか | Yes | `USE_NEW_MESSAGEQUEUE = 421623328L`。 |

#### 適用条件分類

適用される条件:
- [ ] Android 17 上の全アプリ（targetSdkVersion に依存しない）
- [x] Android 17 以上で targetSdkVersion >= 37
- [ ] targetSdkVersion >= 37, with additional runtime conditions
- [ ] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] 未確認 / 追加根拠が必要

必要な実行時条件:
- Androidバージョン: Android 17 以上。
- targetSdkVersion: 37 以上。AOSP の `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` により、Android 16 / API 36 より後で デフォルト有効。
- 端末・形態: 条件なし。
- 権限・API・コンポーネント条件: `android.os.MessageQueue` の private field / private method へ reflection している場合に互換性リスクがあると公式文書が述べる。
- アプリ・プロセス状態の条件: アプリプロセスで `MessageQueue` が生成されるときに実装選択が行われる。

Compat framework:
- Change ID: `421623328`
- 変更名: `USE_NEW_MESSAGEQUEUE`
- 既定状態: targetSdkVersion 37 以上で デフォルト有効。targetSdkVersion 36 では デフォルト無効。
- テスト時の切り替え可否: 公式 guidance は `adb am compat enable/disable USE_NEW_MESSAGEQUEUE <package>` を案内している。

分類信頼度:
- High

分類根拠:
- 公式ドキュメントページ: `behavior-changes-17`
- 検証対象の適用条件文: "apps targeting Android 17 (API level 37) or higher receive..."
- AOSPのtargetSdkVersion条件: `core/java/android/os/CombinedMessageQueue/MessageQueue.java` の `USE_NEW_MESSAGEQUEUE` が `@EnabledAfter(targetSdkVersion = android.os.Build.VERSION_CODES.BAKLAVA)`。
- Compat frameworkの項目: `USE_NEW_MESSAGEQUEUE = 421623328L`。`computeUseConcurrent()` が `CompatChanges.isChangeEnabled(USE_NEW_MESSAGEQUEUE)` を見て concurrent implementation を選択する。

#### 変更内容

公式文書上の変更点:
- Android 17 で `android.os.MessageQueue` に新しい lock-free 実装が導入される。
- 新実装は性能改善と missed frame 削減を目的としている。
- `MessageQueue` の private field / private method を reflection する client は壊れる可能性がある。

AOSP で確認した点:
- Android 17 tag には `core/java/android/os/CombinedMessageQueue/MessageQueue.java` があり、legacy implementation と concurrent implementation を同一 class 内で切り替える。
- `USE_NEW_MESSAGEQUEUE = 421623328L` は `@ChangeId` かつ `@EnabledAfter(targetSdkVersion = android.os.Build.VERSION_CODES.BAKLAVA)`。
- `computeUseConcurrent()` は `CompatChanges.isChangeEnabled(USE_NEW_MESSAGEQUEUE)` または `Flags.useConcurrentMessageQueueInApps()` が true の場合に concurrent implementation を選ぶ。
- `mMessages` は binary compatibility のため残るが、`@UnsupportedAppUsage(maxTargetSdk = Build.VERSION_CODES.BAKLAVA)` として legacy 互換性の境界が置かれている。

詳細 guidance で追加確認した点:
- legacy implementation では `MessageQueue.mMessages` などの private field を reflection で参照する実装が存在したが、新しい lock-free implementation では internal data structure が変わる。
- binary compatibility のため `mMessages` field は残るが、新実装では queue に message があるかどうかに関係なく常に `null` と説明されている。
- Espresso は 3.7.0 以上へ更新することが推奨されている。
- Robolectric は 4.17 以上へ更新し、`@LooperMode(LEGACY)` を使っている場合は `@LooperMode(PAUSED)` へ移行することが推奨されている。
- debuggable build では `adb am compat enable USE_NEW_MESSAGEQUEUE <package>` で targetSdkVersion を上げずに挙動を test できる。
- targetSdkVersion 37 以上では デフォルト有効 と説明されており、原因切り分けのため `adb am compat disable USE_NEW_MESSAGEQUEUE <package>` で一時的に legacy lock-based implementation へ戻せる。

##### 適用条件

この変更は、公式文書と AOSP の compat gate の両方から、Android 17 上で targetSdkVersion 37 以上のアプリに デフォルト有効 になる変更として扱う。

###### OS アップデート時の挙動

- Android 17 にアップデートしただけで適用されるか: No。targetSdkVersion 36 のままでは `USE_NEW_MESSAGEQUEUE` は デフォルト有効 ではない。
- targetSdkVersion に依存しない根拠: なし。AOSP は `@EnabledAfter(targetSdkVersion = BAKLAVA)` を使う。
- Android 16 以前での挙動: legacy `MessageQueue` implementation が基準。Android 17 の combined / concurrent implementation は `android-17.0.0_r1` で確認した差分。

###### targetSdkVersion 37 以上での挙動

- targetSdkVersion 37 以上で適用されるか: Yes。`USE_NEW_MESSAGEQUEUE` が `@EnabledAfter(BAKLAVA)` で デフォルト有効。
- Android 17 以外で targetSdkVersion 37 にした場合の挙動: Android 17 platform の `frameworks-base` 実装に依存する。Android 16 platform には本調査対象の new implementation はない。
- opt-out / temporary override の有無: debuggable build では `adb am compat disable USE_NEW_MESSAGEQUEUE <package>` で切り分けできる。公式 guidance と AOSP Change ID が一致する。

###### その他の条件

- 端末・形態: 公式抜粋では条件なし。
- permission: 公式抜粋では条件なし。
- API usage: `MessageQueue` private field / private method への reflection が互換性リスク条件。
- manifest attribute: なし。
- component boundary: アプリプロセス内の `MessageQueue` implementation selection。`Handler` / `Looper` の public API path から到達する。

#### 影響分析

##### 影響を受けるアプリ

影響を受ける可能性があるアプリ:
- targetSdkVersion 37 以上への更新を予定しているアプリ。
- `android.os.MessageQueue` の private field / private method を reflection で参照しているアプリ。
- メインスレッド監視、ANR 監視、フレーム落ち検知、message queue 計測などのために private implementation detail に依存しているアプリまたは SDK。
- 古い performance monitoring SDK、diagnostics SDK、hooking / instrumentation 系 SDK を組み込んでいるアプリ。

##### 影響を受けにくいアプリ

影響が限定的と考えられるケース:
- `Handler`、`Looper`、`MessageQueue` の public API のみを使っているアプリ。
- `MessageQueue` の private field / private method に reflection していないアプリ。
- targetSdkVersion 37 へ上げないアプリ。AOSP gate 上は targetSdkVersion 36 では デフォルト無効。

#### 顧客影響

##### 影響度

- 人間による判断が必要

※ 最終 severity / priority は人間が判断する。このレポートでは確定しない。

##### ビジネス影響

- ユーザー影響: private API reflection が壊れる場合、起動時 crash、監視機能の停止、UI thread 計測の不整合が発生する可能性がある。
- 運用影響: サードパーティ SDK が原因の場合、アプリ側では直接コードが見えにくく、SDK 更新や vendor 確認が必要になる可能性がある。
- 開発影響: targetSdkVersion 37 更新前に reflection usage の棚卸しと Android 17 テストが必要。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠 から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

##### 例1: LINE / Slack / Instagram のような高頻度 UI 更新アプリ

- 具体サービス例: LINE / Slack のチャット画面、Instagram / X の feed、メルカリ / Amazon Shopping の商品一覧。
- 影響を受ける実装パターン: `Handler` / `Looper` / `MessageQueue` の待機・dispatch timing に暗黙依存している実装。
- 発生条件: Android 17 の MessageQueue 実装変更が、アプリの timing assumption とずれる場合。
- ユーザーに見える症状: スクロール、タップ反応、画面遷移、アニメーションの timing が変わる可能性。
- 技術的に起きていること: message enqueue / dispatch / idle callback の timing 前提が変わり、race condition や flaky test が表面化する。
- 開発・運用への影響: flaky な UI test、race condition、main thread timing に依存した処理の再検証が必要になる可能性。
- 対応候補: main thread blocking、busy wait、implicit ordering 依存を棚卸しし、Android 17 で UI / instrumentation test を実施する。
- 根拠: 公式 Behavior Change statement、`USE_NEW_MESSAGEQUEUE` compat gate、`Handler` / `Looper` / `MessageQueue` の AOSP source context。
- 信頼度: Medium
- 注意: 上記サービスで発生確認した事実ではない。具体的な timing regression は個別アプリ / SDK のテストで確認する必要がある。

##### 例2: Sentry / Datadog / Firebase Performance を組み込む監視・計測連携

- 具体サービス例: Sentry、Datadog Real User Monitoring、Firebase Performance Monitoring、New Relic Mobile を組み込むアプリ。
- 影響を受ける実装パターン: `postAtFrontOfQueue`、synchronous barrier、idle handler、message ordering に強く依存する処理。
- 発生条件: MessageQueue の lock-free 化により、従来の timing / ordering 前提が露呈する場合。
- ユーザーに見える症状: callback の順序違い、初期化遅延、画面表示直後のイベント欠落。
- 技術的に起きていること: SDK 側の main-thread instrumentation が private timing 前提を持つ場合、イベント収集や frame timing の順序が変わる。
- 開発・運用への影響: SDK vendor への確認、race condition test、Android 17 beta / preview での回帰確認が必要になる可能性。
- 対応候補: SDK 更新、callback ordering を明示した test、メインスレッド依存の削減。
- 根拠: MessageQueue behavior change の公式説明、`mMessages` の legacy 互換境界、`USE_NEW_MESSAGEQUEUE` gate。
- 信頼度: Medium
- 注意: 上記 SDK で発生確認した事実ではない。具体的な broken pattern は SDK 実装と実機検証で確認する必要がある。

### 対応と検証

#### 対応候補

<a id="必須対応must"></a>

##### 必須対応

- `android.os.MessageQueue` の private field / private method へ reflection している自社コードがないか確認する。
- サードパーティ SDK に `MessageQueue` reflection、main thread hook、message queue instrumentation が含まれていないか確認する。
- targetSdkVersion 37 更新前に Android 17 device / emulator で起動、画面遷移、メインスレッド監視、performance monitoring をテストする。
- Espresso を使う場合は 3.7.0 以上へ更新する。
- Robolectric を使う場合は 4.17 以上へ更新し、`@LooperMode(LEGACY)` 依存があれば `@LooperMode(PAUSED)` へ移行する。

<a id="推奨対応recommended"></a>

##### 対応候補

- private implementation detail への依存を public API ベースの実装に置き換える。
- Android 17 の MessageQueue behavior change guidance を確認し、公式 mitigation strategy に沿って修正する。
- performance monitoring / diagnostics SDK を Android 17 対応版に更新する。
- reflection failure を crash ではなく機能無効化として扱えるように defensive coding を入れる。

<a id="任意対応optional"></a>

##### 任意対応

- UI jank / frame metrics の before / after を測定し、性能面の副作用がないか確認する。

#### 検証方法

##### 検証マトリクス

| 端末 OS | targetSdkVersion | Compat flag | 期待される挙動 |
| --- | --- | --- | --- |
| Android 16 | 36 | default | Android 16 baseline。lock-free implementation の Android 17 変更は適用されない想定。ただし本調査では AOSP baseline 未比較。 |
| Android 17 | 36 | default | `USE_NEW_MESSAGEQUEUE` は デフォルト無効。legacy implementation が維持される想定。 |
| Android 17 | 37 | default | 公式文書上は新しい lock-free `MessageQueue` 実装が適用される。private reflection client は破損リスクあり。 |
| Android 17 | 36 | force-enabled | `adb am compat enable USE_NEW_MESSAGEQUEUE <package>` で new implementation を検証できる。 |
| Android 17 | 37 | force-disabled | `adb am compat disable USE_NEW_MESSAGEQUEUE <package>` で legacy implementation に戻して原因切り分けできる。 |

##### 手順

- targetSdk変更: test app を targetSdkVersion 36 と 37 で build し、Android 17 上の挙動差を確認する。
- Compat framework コマンド: 公式 guidance 上は debuggable build で次の command を使える。

```bash
adb am compat enable USE_NEW_MESSAGEQUEUE <your-package-name>
adb am compat disable USE_NEW_MESSAGEQUEUE <your-package-name>
```

- テスト方法: `MessageQueue` private reflection を行う最小再現コードと、public API のみを使う control app を比較する。
- 再現手順: Android 17 上で targetSdkVersion 36 / 37 の両 APK を実行し、reflection 成否、crash、main thread monitoring の結果を比較する。
- 期待結果: targetSdkVersion 37 で新実装により private field / method の reflection 前提が崩れる可能性がある。targetSdkVersion 36 の結果は AOSP gate 確認待ち。

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

Page title:
- Behavior changes: Apps targeting Android 17 or higher

Page URL:
- https://developer.android.com/about/versions/17/behavior-changes-17

ページ種別:
- apps targeting Android 17

Section title:
- New lock-free implementation of MessageQueue

検証対象の原文:

> apps targeting Android 17 (API level 37) or higher receive a new lock-free implementation

同じセクションでは、新しい `android.os.MessageQueue` 実装が性能改善と missed frame 削減を目的としており、`MessageQueue` の private fields / methods を reflection している client は壊れる可能性があると説明している。また、mitigation strategies について MessageQueue behavior change guidance を参照するよう案内している。

##### 解釈

公式文書は、この変更を「Android 17 以上を targetSdkVersion として指定するアプリ向けの Behavior Change」として掲載している。原文も `apps targeting Android 17 (API level 37) or higher` と述べているため、一次分類は targetSdkVersion 37 以上で有効になる変更と考えられる。

互換性リスクは、通常の public API 利用ではなく、`MessageQueue` の private field / private method に reflection しているコードに集中する。該当する可能性があるのは、独自のメインスレッド監視、フレーム落ち検知、メッセージキュー計測、古い互換性回避コード、またはそれらを含むサードパーティ SDK である。

#### AOSP 調査

<a id="checkout-状態"></a>

##### チェックアウト状態

根拠を採用する前に確認したコマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list 'android-17*'
```

結果:
- `frameworks-base` working tree: 調査時点で clean。
- 比較元タグ: `android-16.0.0_r4` exists.
- 比較先タグ: `android-17.0.0_r1` exists.

根拠上の制約:
- ソース根拠 は `android-16.0.0_r4` と `android-17.0.0_r1` の明示的なタグ比較、および `android-17.0.0_r1` 上の該当 symbol 確認に限定した。
- `frameworks-base` working tree は clean のため、ローカル作業ツリーの変更 を platform 根拠 として誤採用するリスクは確認されていない。

##### 関連ファイル

- `core/java/android/os/CombinedMessageQueue/MessageQueue.java`
- `core/java/android/os/CombinedDeliMessageQueue/MessageQueue.java`
- `core/java/android/os/LegacyMessageQueue/MessageQueue.java`
- `core/java/android/os/Looper.java`
- `core/java/android/os/Handler.java`
- `core/java/android/app/ActivityThread.java`
- `core/java/android/app/compat/CompatChanges.java`
- `core/java/com/android/internal/compat/CompatibilityRules.java`

##### 確認したソース文脈

| ファイル / シンボル | Android 16 基準挙動 | Android 17 挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `core/java/android/os/CombinedMessageQueue/MessageQueue.java` / `USE_NEW_MESSAGEQUEUE` | Android 16 tag にはこの combined concurrent implementation file は存在しない。legacy queue が既定。 | `@ChangeId` `USE_NEW_MESSAGEQUEUE = 421623328L` が追加され、`@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` で デフォルト有効 条件を定義する。 | 公式文書の「targetSdkVersion 37 以上で新 MessageQueue 実装」を直接 gate する compat change である。 |
| `CombinedMessageQueue/MessageQueue.java` / `computeUseConcurrent()` | legacy implementation を使う。 | `CompatChanges.isChangeEnabled(USE_NEW_MESSAGEQUEUE)` または `Flags.useConcurrentMessageQueueInApps()` が true の場合に concurrent implementation を選ぶ。 | アプリプロセスでどの MessageQueue implementation が使われるかを決める実行時 gate である。 |
| `CombinedMessageQueue/MessageQueue.java` / `mMessages` | legacy queue の private linked-list head として reflection 依存が成立しうる。 | `mMessages` は binary compatibility のため残るが、`@UnsupportedAppUsage(maxTargetSdk = Build.VERSION_CODES.BAKLAVA)` により legacy 互換境界が置かれる。 | 公式文書が警告する private field reflection 破損リスクと対応する。 |
| `core/java/android/app/ActivityThread.java` / process start | Android 16 では combined queue 選択のための初期化 path はない。 | process startup で `Looper.prepareMainLooper()` より前に MessageQueue 関連の process-level 初期化が行われる。 | `MessageQueue` は app main looper 作成時に生成されるため、process lifetime の早い段階で implementation が決まる。 |
| `core/java/android/os/Handler.java` / `enqueueMessage()` | legacy queue へ message を enqueue する。 | `onBeforeEnqueue()` の呼び出し位置変更と sentinel handler 追加が入り、new queue 実装に合わせた内部処理が追加される。 | public `Handler` 利用から changed queue implementation へ到達する通常のアプリ API path である。 |
| `core/java/android/os/Looper.java` / dispatch path | legacy `MessageQueue.next()` から取得した message を dispatch する。 | dispatch path 周辺に新しい内部処理が追加されるが、`USE_NEW_MESSAGEQUEUE` の gate 本体は `MessageQueue` 側にある。 | `MessageQueue` の変更が app main thread dispatch path と結びつくことを確認するためにレビューした。 |

必須記入項目:
- 入口 / 呼出元: app code の `Handler.post()` / `sendMessage()` などから `Handler.enqueueMessage()` を経由し、`MessageQueue.enqueueMessage()` と `Looper.loopOnce()` の dispatch path に到達する。
- 関連クラス・サービスの責務: `MessageQueue` は `Looper` に紐づく thread-local message dispatch queue で、UI thread / background looper thread の message scheduling を担う。
- アプリAPI・システムイベントから変更箇所への経路: app API / framework event -> `Handler` -> `MessageQueue` -> `Looper.loopOnce()` -> `Handler.dispatchMessage()`。
- 除外した無関係なコードパス: `Looper.LOOPER_CLEARS_THREAD_INTERRUPTED` は同じ `Looper.java` 差分に含まれる別 Change ID であり、本件の `USE_NEW_MESSAGEQUEUE` gate とは別変更として除外した。

##### 差分解釈

| 確認した差分 | 解釈 | 挙動変更との関係 | 信頼度 |
| --- | --- | --- | --- |
| `CombinedMessageQueue/MessageQueue.java` と `CombinedDeliMessageQueue/MessageQueue.java` が Android 17 tag に存在し、`USE_NEW_MESSAGEQUEUE` compat change を定義する。 | added behavior / changed default gate | Android 17 で新しい concurrent / lock-free queue implementation を導入し、targetSdkVersion 37 以上で デフォルト有効 にする。 | High |
| `computeUseConcurrent()` が `CompatChanges.isChangeEnabled(USE_NEW_MESSAGEQUEUE)` を確認する。 | changed condition / gate | targetSdkVersion 36 と 37 で expected behavior が分かれる根拠。 | High |
| `mMessages` に `maxTargetSdk = BAKLAVA` の unsupported app usage 境界が置かれる。 | changed compatibility boundary | private field reflection 依存が targetSdkVersion 37 で互換性リスクになる説明を補強する。 | High |
| `Handler.java` / `Looper.java` に MessageQueue 周辺の内部変更がある。 | implementation support changes | public API path から新 implementation に到達することを補強するが、gate の主根拠ではない。 | Medium |

必須分類:
- Added behavior: new concurrent / lock-free MessageQueue implementation。
- Removed behavior: public API の削除は確認していない。
- Changed condition / gate: `USE_NEW_MESSAGEQUEUE` compat change が targetSdkVersion 37 以上で デフォルト有効。
- Changed default: targetSdkVersion 37 以上では legacy implementation ではなく new implementation が default。
- No behavior change found: 該当しない。

##### 事実

事実:
- 公式 Behavior Change 文書は、Android 17 から targetSdkVersion 37 以上のアプリが新しい lock-free `MessageQueue` 実装を受け取ると述べている。
- 公式文書は、新実装が性能改善と missed frame 削減を目的とすると述べている。
- 公式文書は、`MessageQueue` の private field / private method に reflection する client が壊れる可能性を述べている。
- ローカル `frameworks-base` には `android-16.0.0_r4` タグがある。
- ローカル `frameworks-base` には `android-17.0.0_r1` タグがある。
- 調査時点で `frameworks-base` working tree は clean。
- AOSP では `USE_NEW_MESSAGEQUEUE = 421623328L` が `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` として定義されている。
- `computeUseConcurrent()` は `CompatChanges.isChangeEnabled(USE_NEW_MESSAGEQUEUE)` を使って new implementation を選ぶ。

観察:
- 公式ページ種別と原文は targetSdkVersion 37 以上の変更を示している。
- AOSP gate も Android 16 / API 36 より後の targetSdkVersion で有効化されるため、公式文書と一致する。
- `Flags.useConcurrentMessageQueueInApps()` による flag override path も存在するが、顧客向け primary classification は compat change の default state に基づき `TARGET_SDK_37` とする。

仮説:
- private API reflection をしていない通常の `Handler` / `Looper` 利用アプリでは、互換性破壊より性能面の影響が中心になる可能性がある。

結論:
- 公式文書と AOSP gate が一致するため、主分類は `TARGET_SDK_37` とする。
- Android 17 / targetSdkVersion 36 では デフォルト無効、Android 17 / targetSdkVersion 37 では デフォルト有効 と説明できる。

##### 適用ゲート根拠

- targetSdkVersion 適用ゲート: `@EnabledAfter(targetSdkVersion = android.os.Build.VERSION_CODES.BAKLAVA)`。Android 17 の targetSdkVersion 37 以上で デフォルト有効。
- CompatChanges.isChangeEnabled / ChangeId: `CompatChanges.isChangeEnabled(USE_NEW_MESSAGEQUEUE)`、Change ID `421623328L`。
- @EnabledAfter / @EnabledSince / default state: `@EnabledAfter(BAKLAVA)`。targetSdkVersion 36 では デフォルト無効、37 以上では デフォルト有効。
- Build.VERSION / SDK_INT 適用ゲート: 明示的な SDK_INT runtime gate は主根拠として確認していない。AOSP tag 自体が Android 17 platform 実装。
- DeviceConfig / resources config: `Flags.useConcurrentMessageQueueInApps()` による platform flag path は存在するが、公式 Behavior Change の targetSdkVersion ゲートとは別の override path として扱う。
- Permission/AppOps 適用ゲート: なし。
- Manifest/property 適用ゲート: なし。
- 適用ゲート未検出: 該当しない。
- 適用ゲートの結論: Android 17 上で targetSdkVersion 37 以上のアプリに デフォルト有効。
- ソース文脈からの推論: app の `Handler` / `Looper` 利用は `MessageQueue` に到達し、queue implementation selection は process-level に評価される。

確認済み:
- `frameworks-base` checkout status。
- `android-16.0.0_r4` tag の存在。
- `android-17.0.0_r1` tag の存在。
- `USE_NEW_MESSAGEQUEUE` Change ID と default state。
- `computeUseConcurrent()` の compat gate。

未確認:
- `Flags.useConcurrentMessageQueueInApps()` の device/config default が OEM image でどう設定されるか。
- private reflection 依存 SDK ごとの実害有無。

#### 結論

公式文書は、Android 17 で targetSdkVersion 37 以上のアプリに新しい lock-free `android.os.MessageQueue` 実装が適用されると説明している。AOSP でも `USE_NEW_MESSAGEQUEUE = 421623328L` が `@EnabledAfter(targetSdkVersion = BAKLAVA)` として定義され、`computeUseConcurrent()` がこの compat change を見て new implementation を選択することを確認した。

主な互換性リスクは、`MessageQueue` private field / private method への reflection に依存するコードである。主分類は `TARGET_SDK_37`、信頼度は High とする。

### 調査情報と参照

#### 基本情報

##### 調査対象 Android バージョン

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

以前の targetSdkVersion:
- 36

対象 targetSdkVersion:
- 37

<a id="behavior-change-文書"></a>

##### 挙動変更の公式文書

文書:
https://developer.android.com/about/versions/17/behavior-changes-17

関連文書:
- https://developer.android.com/about/versions/17/changes/messagequeue
- https://developer.android.com/reference/android/os/MessageQueue

セクション:
New lock-free implementation of MessageQueue

ページ種別:
- Apps targeting Android 17 or higher

##### 調査日

2026-06-18

##### 信頼度

- High

### 所有者の判断

<a id="人間の判断欄"></a>


最終優先度:
- 人間による判断が必要

最終影響度:
- 人間による判断が必要

リリース判断:
- 人間による判断が必要

顧客通知優先度:
- 人間による判断が必要

次に必要な人間の判断:
- targetSdkVersion 37 対応時に、MessageQueue private reflection 利用の棚卸しをどの優先度で顧客へ案内するかを判断する。

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date"></a>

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

[関連要約](../../../summaries/target/core-functionality/messagequeue-lock-free-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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
| Android 17 / targetSdkVersion 36 | default では旧 `MessageQueue` implementation が維持される。 |
| Android 17 / targetSdkVersion 37 | 新しい lock-free `MessageQueue` 実装が適用されると公式文書は説明。private reflection は破損リスクあり。 |
| Android 17 / targetSdkVersion 37 + 必須条件 | `MessageQueue` private field / private method を reflection している場合、crash や監視機能不具合の可能性がある。 |

<a id="テストマトリクス"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 16 | 36 | Android 16 baseline。Android 17 の lock-free implementation は対象外。 |
| Android 17 | 36 | `USE_NEW_MESSAGEQUEUE` は デフォルト無効。旧 implementation が維持される想定。 |
| Android 17 | 37 | `USE_NEW_MESSAGEQUEUE` が デフォルト有効 になり、新しい `MessageQueue` implementation が適用される。 |
| Android 17 | 36 / debuggable | `adb am compat enable USE_NEW_MESSAGEQUEUE <package>` で新実装を test できると公式 guidance は説明。 |

#### 顧客向け説明

Android 17 では、targetSdkVersion 37 以上のアプリに対して `MessageQueue` の内部実装が変わる予定です。性能改善が目的の変更ですが、`MessageQueue` の private field や private method を reflection で参照しているコードは、内部構造の変更により壊れる可能性があります。まず自社コードと組み込み SDK の reflection 利用を確認し、targetSdkVersion 37 更新前に Android 17 で実機または emulator テストを行う必要があります。

詳細 guidance では、新実装でも binary compatibility のため `mMessages` field は残るが常に `null` になると説明されています。`USE_NEW_MESSAGEQUEUE` compat flag を使って enable / disable し、原因切り分けを行えます。

Android 17 AOSP tag `android-17.0.0_r1` では、`USE_NEW_MESSAGEQUEUE = 421623328L` が `@EnabledAfter(targetSdkVersion = BAKLAVA)` として定義されています。`MessageQueue.computeUseConcurrent()` はこの compat change を見て new implementation を選択するため、targetSdkVersion 37 以上で有効になる変更として説明できます。

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-17
- Related guidance: https://developer.android.com/about/versions/17/changes/messagequeue
- API reference: https://developer.android.com/reference/android/os/MessageQueue
- 検証対象の原文: Android 17 から targetSdkVersion 37 以上のアプリが新しい lock-free `MessageQueue` 実装を受け取り、private field / method reflection client が壊れる可能性がある。
- AOSP ファイル: `core/java/android/os/CombinedMessageQueue/MessageQueue.java`, `core/java/android/os/Handler.java`, `core/java/android/os/Looper.java`, `core/java/android/app/ActivityThread.java`
- AOSP ソース文脈: `USE_NEW_MESSAGEQUEUE` Change ID、`computeUseConcurrent()` の `CompatChanges.isChangeEnabled(USE_NEW_MESSAGEQUEUE)`、`mMessages` の `maxTargetSdk = BAKLAVA` 互換境界を確認。
- 差分解釈: added behavior / changed condition / changed default。新 implementation の追加と targetSdkVersion 37 デフォルト有効化ゲート。
- 適用ゲートの結論: Android 17 上で targetSdkVersion 37 以上にすると デフォルト有効。targetSdkVersion 36 では デフォルト無効。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](messagequeue-lock-free.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
