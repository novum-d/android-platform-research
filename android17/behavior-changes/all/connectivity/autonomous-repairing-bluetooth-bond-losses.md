<a id="autonomous-re-pairing-for-bluetooth-bond-losses"></a>

# Bluetoothのボンド喪失時の自動再ペアリング

## 結論と対応

Android 17では、ボンド喪失時にシステムが利用者の同意を伴う再ペアリングを開始する。アプリが先回りしてペアリング解除する設計は見直し、PAIRING_CONTEXT_REPAIRINGと遅延するACTION_KEY_MISSINGを区別する。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 再ペアリングを待たずremoveBondする復旧処理とKEY_MISSING受信時の処理を確認する。
- 成功・拒否・失敗時の再接続、UI、broadcast順序を実機で確認する。

### 主な未確認・制約

- 周辺機器とOEMのUI・セキュリティレベル別の実機検証は未実施。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android 17以上。targetSdkVersion 37は必須ではない。
- 保存済みボンドの喪失、対応する認証・暗号化失敗、再接続と利用者の同意が関係する。

### OS更新・targetSdkVersion・Compat条件

BondStateMachine/RemoteDevices: SdkLevel.isAtLeastC()とisBondLost()。対象経路にtargetSdkVersion gateなし。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 再ペアリングを待たずremoveBondする復旧処理とKEY_MISSING受信時の処理を確認する。
- 成功・拒否・失敗時の再接続、UI、broadcast順序を実機で確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16ではボンド喪失の通知と利用者による復旧が基本。17のSdkLevel.isAtLeastC()で囲まれた自動再ペアリング・PAIRING_CONTEXT_REPAIRING付与を同じ条件で実行しない。
- 比較先・旧target（36）の期待挙動: Android17/target36でもOS C・ボンド喪失条件でシステム再ペアリングを試行する。未回復で全transportが切断された場合にKEY_MISSINGを送る。
- 比較先・新target（37）の期待挙動: Android17/target37も同じOS/ボンド条件。target更新だけで異なる再ペアリング条件にはならない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 周辺機器とOEMのUI・セキュリティレベル別の実機検証は未実施。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Autonomous re-pairing initiation for Bluetooth bond losses](https://developer.android.com/about/versions/17/behavior-changes-all#autonomous-repairing-initiation)
- 検証対象の説明: 利用者の同意後にシステムがBluetoothボンド再確立を試み、成功時は同等以上のセキュリティ水準でkeyを更新する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/packages/modules/Bluetooth` / `framework/java/android/bluetooth/BluetoothDevice.java` — `EXTRA_PAIRING_CONTEXT / PAIRING_CONTEXT_REPAIRING / ACTION_KEY_MISSING`。アプリへ公開される再ペアリング識別値と通知名を確認する。実行gateはこのAPI定義ではなく以下のservice経路で確認。
- `platform/packages/modules/Bluetooth` / `android/app/src/com/android/bluetooth/btservice/BondStateMachine.java` — `createBond / sendPairingRequestIntent / sspRequestCallback / pinRequestCallback`。bond-loss状態でもcreateBondを許し、OS C以上でPAIRING_CONTEXT_REPAIRINGをACTION_PAIRING_REQUESTへ載せる。再ペアリング中の通常BOND_STATE_CHANGEDとの相違を確認。
- `platform/packages/modules/Bluetooth` / `android/app/src/com/android/bluetooth/btservice/RemoteDevices.java` — `bondLossCallback / aclStateChangeCallback / sendKeyMissingIntent`。認証・暗号化失敗から再ペアリングを開始し、未回復かつLE/BR-EDR双方が切断された場合にKEY_MISSINGをACL_DISCONNECTEDより先に送る入口・出口。
- `platform/packages/modules/Bluetooth` / `system/btif/src/btif_dm.cc` — `is_repairing / compare_pairing_type_for_downgrade呼出し`。既存security levelを下げるpairingを拒否するnative条件を確認。security keysを無条件に置換する挙動ではない。

### 差分解釈

Android 16はボンド喪失通知と利用者主導の復旧が基本。17のNative/Java両層の再ペアリング経路・通知タイミング差を確認。

比較元で確認した挙動: Android16ではボンド喪失の通知と利用者による復旧が基本。17のSdkLevel.isAtLeastC()で囲まれた自動再ペアリング・PAIRING_CONTEXT_REPAIRING付与を同じ条件で実行しない。

Android 17 r1 → r2で再確認した点: Utils.isAutonomousRepairingSupported()からSdkLevel.isAtLeastC()へ置換。RemoteDevices.keyMissingCallbackはbondLossCallbackへ変更。再ペアリング中のボンド一覧更新・broadcastを抑止し、全transport切断かつ未回復の場合にKEY_MISSINGを送る。native btif_dm.ccにpairing security downgrade拒否を確認。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「BondStateMachine/RemoteDevices: SdkLevel.isAtLeastC()とisBondLost()。対象経路にtargetSdkVersion gateなし。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

周辺機器とOEMのUI・セキュリティレベル別の実機検証は未実施。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android 17では、ボンド喪失時にシステムが利用者の同意を伴う再ペアリングを開始する。アプリが先回りしてペアリング解除する設計は見直し、PAIRING_CONTEXT_REPAIRINGと遅延するACTION_KEY_MISSINGを区別する。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [Bluetoothのボンド喪失時の自動再ペアリングの要約](../../../summaries/all/connectivity/autonomous-repairing-bluetooth-bond-losses-summary.md)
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
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- packages/SettingsLib/src/com/android/settingslib/bluetooth/BluetoothEventManager.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- packages/SettingsLib/src/com/android/settingslib/bluetooth/BluetoothEventManager.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- packages/SettingsLib/src/com/android/settingslib/bluetooth/CachedBluetoothDevice.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- packages/SettingsLib/src/com/android/settingslib/bluetooth/CachedBluetoothDevice.java
```

#### `platform/packages/modules/Bluetooth`

- 公式リモートURL: https://android.googlesource.com/platform/packages/modules/Bluetooth
- チェックアウト先: `tmp/aosp-checkouts/Bluetooth`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `5323f31677c7dfa04de2e6e9fce1012ef4edaff2`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `7b79fed755a8431b61c86e899833e188a9999aba`
- 旧比較先タグ・解決済みコミット: `android-17.0.0_r1` → `c77db469de80f86660bc053bec4dee0c5d4b947c`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/Bluetooth diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- android/app/src/com/android/bluetooth/btservice/BondStateMachine.java
git -C tmp/aosp-checkouts/Bluetooth diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- android/app/src/com/android/bluetooth/btservice/BondStateMachine.java
git -C tmp/aosp-checkouts/Bluetooth diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- framework/java/android/bluetooth/BluetoothDevice.java
git -C tmp/aosp-checkouts/Bluetooth diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- framework/java/android/bluetooth/BluetoothDevice.java
git -C tmp/aosp-checkouts/Bluetooth diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- android/app/src/com/android/bluetooth/btservice/RemoteDevices.java
git -C tmp/aosp-checkouts/Bluetooth diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- android/app/src/com/android/bluetooth/btservice/RemoteDevices.java
git -C tmp/aosp-checkouts/Bluetooth diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- system/btif/src/btif_dm.cc
git -C tmp/aosp-checkouts/Bluetooth diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- system/btif/src/btif_dm.cc
```

## 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: High → High。
- 今回の差分解釈: Utils.isAutonomousRepairingSupported()からSdkLevel.isAtLeastC()へ置換。RemoteDevices.keyMissingCallbackはbondLossCallbackへ変更。再ペアリング中のボンド一覧更新・broadcastを抑止し、全transport切断かつ未回復の場合にKEY_MISSINGを送る。native btif_dm.ccにpairing security downgrade拒否を確認。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、Bluetooth bond loss を system が自動的に回復する autonomous re-pairing が導入される。従来は users が Settings で peripheral を unpair / re-pair する必要があったが、Android 17 では system が background で bond の再確立を試行できる。

多くのアプリでは code change は不要とされている。ただし Bluetooth companion app、peripheral manufacturer app、wearable / audio / IoT / health device app など、pairing や key missing broadcast を扱うアプリは、`EXTRA_PAIRING_CONTEXT`、`ACTION_KEY_MISSING` の timing、system-managed notification / dialog と app 側 recovery UI の整合を確認する必要がある。

信頼度は High とする。追加 checkout の `platform/packages/modules/Bluetooth` で、Android 17 tag における API surface、pairing context、bond-loss state、`ACTION_KEY_MISSING` broadcast path を確認できた。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High

#### 最初に確認する対応候補

- 手動でのペアリング解除 / 再ペアリング手順を棚卸しする。

- `EXTRA_PAIRING_CONTEXT` を使い、通常のペアリングと自動再ペアリングを区別する。

- `ACTION_KEY_MISSING` は自動再ペアリングに失敗した場合だけ届くことを前提にテストする。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- OS_UPDATE_ALL_APPS

公式文書からの初期適用条件判断:
- 公式文書は Android 17 の all apps ページにこの項目を掲載し、targetSdkVersion 条件を示していない。
- Android 17 では Bluetooth bond loss 後に system が background で autonomous re-pairing を試行できる。
- `ACTION_PAIRING_REQUEST` に `EXTRA_PAIRING_CONTEXT` が追加され、standard pairing と autonomous system-initiated re-pairing attempt を区別できる。
- 公式文書によると、既存のセキュリティ鍵が置き換えられるのは、再ペアリングに成功し、新しい接続が以前の bond と同等以上のセキュリティレベルを満たす場合に限られる。
- `ACTION_KEY_MISSING` は autonomous re-pairing が失敗した場合だけ broadcast される。
- `frameworks-base` と追加 checkout の `platform/packages/modules/Bluetooth` で、feature flag、`BluetoothDevice` API、`BondStateMachine` / `RemoteDevices` の bond-loss recovery path を確認した。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | Yes / Conditional | all apps ページで、targetSdkVersion 条件なし。Bluetooth module 側でも targetSdkVersion ゲートは見つからず、feature flag と bond loss 条件で分岐する。 |
| targetSdkVersion 37 以上が必要か | 公式文書上は不要 | targetSdkVersion 条件は示されていない。 |
| 追加の実行時条件があるか | ある | Bluetooth peripheral bond loss が発生し、system が re-pairing を試行する場合。 |
| Compat Change ID が関係するか | 確認できず | Bluetooth module の該当 path は aconfig flag と bond loss state を参照しており、targetSdkVersion compat gate は見つからない。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [x] targetSdkVersion に関係なく Android 17 の全アプリへ適用
- [ ] Android 17 以上かつ targetSdkVersion 37 以上で適用
- [ ] targetSdkVersion 37 以上かつ追加の実行時条件を満たす場合に適用
- [ ] Mainline / Google Play system update に依存
- [ ] API 追加のみであり、挙動変更ではない
- [ ] 追加 evidence が必要

必要な実行時条件:
- Androidバージョン: Android 17 以上。
- targetSdkVersion: 公式文書上は条件なし。
- Device condition: Bluetooth peripheral と bond / pairing する Android device。
- Runtime condition: bond loss が発生し、system が autonomous re-pairing を試行する。
- App condition: companion app / peripheral app が pairing request、key missing broadcast、manual unpair / re-pair guidance を扱う。

Compat framework:
- Change ID: 確認できず
- 変更名: 該当なし
- 既定状態: `autonomous_repairing_initiation` feature flag に依存
- テスト時に切り替え可能か: feature flag / Bluetooth stack test config に依存

分類信頼度:
- High

分類根拠:
- 公式 Behavior Change 文書は Android 17 all apps change として autonomous re-pairing を説明している。
- `frameworks-base` Android 17 tag では `core/java/android/net/flags.aconfig` に `autonomous_repairing_initiation` flag が追加されている。
- `platform/packages/modules/Bluetooth` Android 17 tag では `BluetoothDevice.EXTRA_PAIRING_CONTEXT`、`PAIRING_CONTEXT_REPAIRING`、`ACTION_KEY_MISSING` の API surface と、`BondStateMachine` / `RemoteDevices` の bond-loss / re-pairing path を確認した。
- Bluetooth module の該当 path では targetSdkVersion ゲートは見つからず、`Utils.isAutonomousRepairingSupported()` と bond loss state が主な条件である。

#### 開発者影響

影響を受ける可能性が高いアプリ:
- Bluetooth companion app
- peripheral manufacturer app
- wearable / audio / IoT / health device app
- カメラ連携アプリ
- pairing / bond loss recovery / key missing broadcast を扱うアプリ

コード変更が必要になる可能性が低いアプリ:
- Bluetooth のペアリングと復旧を Settings / システム UI に任せ、接続後の通信だけを行うアプリ。
- `ACTION_PAIRING_REQUEST`、`ACTION_BOND_STATE_CHANGED`、`ACTION_KEY_MISSING` を処理しないアプリ。
- bond loss 発生時に独自の `createBond()`、手動でのペアリング解除 / 再ペアリング手順、ペアリング UI を提供しないアプリ。

多くのアプリではコード変更は不要と考えられる。ただし、接続復旧を独自に行う連携アプリについては「問題がない」と断定せず、システムによる自動修復とアプリによる復旧処理が競合しないことを確認する。特に、`BOND_NONE` を受けると直ちに `createBond()` や独自のペアリング UI を開始する実装は、Android 17 の自動再ペアリングと同時に動く可能性がある。

対応候補:
- 手動でのペアリング解除 / 再ペアリング手順を棚卸しする。
- `ACTION_PAIRING_REQUEST` の `EXTRA_PAIRING_CONTEXT` を参照し、通常のペアリングと自動再ペアリングを区別する。
- 自動修復に成功した場合は `ACTION_KEY_MISSING` が届かないことを前提に、エラー処理を見直す。
- Android 17 端末で bond loss、再ペアリングの成功 / 失敗、ユーザー確認の流れをテストする。

既存実装の検索観点:

```bash
rg -n "ACTION_BOND_STATE_CHANGED|EXTRA_BOND_STATE|EXTRA_PREVIOUS_BOND_STATE|getBondState|BOND_NONE|BOND_BONDING|BOND_BONDED|createBond|ACTION_PAIRING_REQUEST|ACTION_KEY_MISSING|EXTRA_PAIRING_CONTEXT|PAIRING_CONTEXT_REPAIRING"
```

- `BOND_NONE`: bond loss、ペアリング解除、ペアリング失敗の後に、アプリが独自の復旧処理を開始していないかを最優先で確認する。
- `BOND_BONDING`: システムによる自動修復中に、アプリが通常の初回ペアリング UI、タイムアウト処理、失敗時の処理を開始しないか確認する。
- `BOND_BONDED`: 自動修復の成功後に、アプリの状態、登録済みデバイス、通信が正常に復旧するか確認する。
- 定数名が直接使われていない実装もあるため、`ACTION_BOND_STATE_CHANGED` receiver と `getBondState()` call site から状態分岐を追う。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-fitbit--garmin-connect--oura-のような-wearable-companion"></a>

##### 例1: Fitbit / Garmin Connect / Oura のような ウェアラブル機器の連携アプリ

- 具体サービス例: Fitbit、Garmin Connect、Oura、Galaxy Wearable。
- 影響を受ける実装パターン: bond loss 時にアプリ独自の「一度ペアリング解除して再ペアリング」案内や key missing broadcast を前提に復旧 UI を出す実装。
- 発生条件: Android 17 Bluetooth module で autonomous re-pairing が成功し、従来なら app が扱っていた key missing / manual recovery flow が system-managed flow で処理される場合。
- ユーザーに見える症状: アプリ側の再ペアリング案内と system dialog / notification が重複する、または app 側が復旧完了を検知しにくい可能性。
- 技術的に起きていること: pairing / bond state broadcast に `EXTRA_PAIRING_CONTEXT=PAIRING_CONTEXT_REPAIRING` が付与され、successful repairing では `ACTION_KEY_MISSING` の timing が従来前提と変わる。
- 推奨対応シーン: wearable / health device / companion app の bond loss recovery。
- 検証観点: successful repairing、failed repairing、user confirmation、app 独自 recovery UI、`ACTION_KEY_MISSING` 受信有無。
- 根拠: 公式文書、`BluetoothDevice.EXTRA_PAIRING_CONTEXT`、`PAIRING_CONTEXT_REPAIRING`、`BondStateMachine` / `RemoteDevices` evidence。
- Confidence（信頼度）: High。
- 注意: 上記サービスで発生確認した事実ではない。実際の影響は peripheral と companion app の recovery 実装に依存する。

<a id="例2example-2-sony-headphones-connect--bose--jbl-のような-bluetooth-audio-companion"></a>

##### 例2: Sony Headphones Connect / Bose / JBL のような Bluetooth音声機器の連携アプリ

- 具体サービス例: Sony Headphones Connect、Bose、JBL Headphones、Sennheiser Smart Control。
- 影響を受ける実装パターン: headphones / earbuds の bond loss をアプリ側で検知し、firmware update、device settings、reconnect guidance を出す実装。
- 発生条件: Android 17 が autonomous re-pairing を試み、pairing context や key missing broadcast の扱いが変わる場合。
- ユーザーに見える症状: 接続復旧中の表示、設定画面の device state、再ペアリング案内が一時的に実状態とずれる可能性。
- 技術的に起きていること: system が bond loss 後の re-pairing initiation を管理し、app-facing broadcast に repairing context を付ける。
- 推奨対応シーン: headphones / earbuds companion の reconnect、firmware update 前後、multi-device pairing。
- 検証観点: bond loss から復旧までの app state machine、system dialog と app UI の整合、failed recovery 時の fallback。
- 根拠: Bluetooth module の autonomous repairing path と SettingsLib の pairing context handling。
- Confidence（信頼度）: High。
- 注意: 上記サービスで発生確認した事実ではない。device firmware と Bluetooth stack の組み合わせで検証が必要。

<a id="例3example-3-panasonic-lumix-sync--image-app-のようなカメラ連携アプリ"></a>

##### 例3: Panasonic LUMIX Sync / Image App のようなカメラ連携アプリ

公開仕様で確認できる事実:
- LUMIX Sync は、カメラと Bluetooth Low Energy でペアリングし、ペアリング済みのカメラを登録済みデバイスとして保持する。ペアリング済みの場合は、Bluetooth を起点に Wi-Fi 接続を確立し、カメラがスリープから復帰した後には Bluetooth 接続を自動的に再確立すると説明されている。
- LUMIX Sync の従来の復旧手順では、ペアリングに時間がかかる場合、スマートフォンとカメラの両方からペアリング情報を削除して再登録する。
- Panasonic Image App の接続方式は機種によって異なる。QR コード / NFC / SSID による Wi-Fi のみの接続は Android の Bluetooth bond を使わないため、直接影響を受けにくい。一方、Bluetooth 対応カメラでは、ペアリング後に Wi-Fi へ自動接続し、リモートシャッター、リモート起動、自動転送、位置情報の記録、時刻同期などに Bluetooth 接続を使う。

調査上の推定:
- LUMIX Sync と、Bluetooth 対応カメラを利用する Image App は、Android の Bluetooth bond を実際に作成している場合、自動再ペアリングの確認対象になる。
- アプリ内の「カメラ登録」がアプリ内だけの登録、または bond を作らない GATT 接続にとどまり、`BluetoothDevice.getBondState()` が `BOND_NONE` のままであれば、この Behavior Change の直接的な影響は小さい。
- システムによる自動修復中に、アプリが従来の手動再登録を開始すると、システムの通知 / ダイアログとアプリ UI の重複、登録処理のループ、Bluetooth 復旧後の Wi-Fi 接続への引き継ぎ失敗が起こる可能性がある。

確認項目:
- カメラ登録後に Android 側の状態が `BOND_BONDED` になるのか、それとも bond を作らない GATT 接続またはアプリ内だけの登録なのかを確認する。
- スマートフォン側の登録を残したまま、カメラ側のペアリング情報だけを削除し、接続先で発生する bond loss を再現する。
- システムによる自動修復の成功後に、Bluetooth の再接続、Wi-Fi 接続への引き継ぎ、リモート撮影、画像転送が正常に復旧することを確認する。
- テスト用周辺機器でセキュリティレベルを変更できる場合は、以前より低いセキュリティレベルで再ペアリングしても、既存の鍵が置き換えられないことを確認する。
- システムによる自動修復の失敗後、またはユーザーが拒否した後に、`ACTION_KEY_MISSING` と手動登録の案内が適切な順序で動くことを確認する。
- Image App は、Wi-Fi のみで接続する機種と Bluetooth 対応機種を分けてテストする。

外部公式資料:
- LUMIX Sync の Bluetooth ペアリング: https://av.jpn.support.panasonic.com/support/global/cs/soft/lumix_sync/en/DC-BS1H/connect_bt.html
- LUMIX Sync の対応 OS / 対応機種: https://av.jpn.support.panasonic.com/support/global/cs/soft/lumix_sync/en/index.html
- Image App の Wi-Fi 接続: https://av.jpn.support.panasonic.com/support/global/cs/soft/image_app/dsc/android/android01.html
- Image App の Bluetooth ペアリング: https://av.jpn.support.panasonic.com/support/spn/global/dsc/help/image_app/en/camera/shared_1/connect_1.html?css=style1&no=1

注意:
- Panasonic アプリのソースコードは確認していない。上記は公開された接続仕様から導いた影響の仮説であり、特定のバージョンですでに問題が発生していることを示すものではない。
- LUMIX Sync の公式サポートページは、調査時点で Android 10〜16 を対応 OS として掲載している。そのため、Android 17 全体との互換性テストも別途必要である。

### 対応と検証

<a id="検証計画testing"></a>

#### 検証計画

| ケース | 操作 | 期待結果 |
| --- | --- | --- |
| 通常のペアリング | 通常の初回ペアリングを行う | 通常のペアリングとして完了し、自動修復と誤認しない。 |
| 自動修復の成功 | 周辺機器側の bond 情報だけを削除する | システム UI / pairing context を経て `BOND_BONDED` に復旧し、`ACTION_KEY_MISSING` は届かない。 |
| 自動修復の失敗 | 周辺機器を応答不能にするか、ペアリングを失敗させる | 自動再ペアリングの失敗後に `ACTION_KEY_MISSING` が届き、アプリが手動復旧へ切り替えられる。 |
| ユーザーによる拒否 | システムの確認画面で拒否する | アプリの状態が自動修復中のまま残らず、手動での復旧を案内できる。 |
| アプリとシステムの競合 | システムによる自動修復中にアプリの復旧経路を観測する | アプリが `createBond()`、手動のペアリング解除、ダイアログを重複して開始しない。 |

期待する状態遷移の一例は `bond loss detection -> repairing context -> BOND_BONDING -> BOND_BONDED` である。ただし、最初にアプリから観測できる `BOND_NONE` が broadcast されるかどうかや、各 broadcast の順序とタイミングは、端末、周辺機器、Bluetooth module の設定に依存する。そのため、実機で観測した順序を記録する。

公式文書が示す bond loss の再現方法は、周辺機器側の bond 情報を削除する方法、または Android の Settings > Connected devices からデバイスのペアリングを手動で解除する方法である。接続先で bond 情報が失われた場合の復旧を重点的に確認するには、スマートフォン側の bond 情報を残したまま、周辺機器側だけを削除する方法を優先する。

### 調査の根拠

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

frameworks-base で確認:
- `core/java/android/net/flags.aconfig`
- `core/api/current.txt`
- `packages/SettingsLib/src/com/android/settingslib/bluetooth/BluetoothEventManager.java`
- `packages/SettingsLib/src/com/android/settingslib/bluetooth/CachedBluetoothDevice.java`

追加で必要な AOSP project:
- なし。`tmp/aosp-checkouts/Bluetooth` に `platform/packages/modules/Bluetooth` の Android 16 / Android 17 tag を取得して確認済み。

差分確認メモ:
- 広域の `frameworks-base` tag diff では rename detection が skipped される警告が出るため、根拠確認では `--no-renames` と対象 path 限定の diff を併用した。
- `packages/SettingsLib` には `EXTRA_PAIRING_CONTEXT` / `PAIRING_CONTEXT_REPAIRING` を使って Bluetooth 診断 UI の bonding failure 表示を調整する差分がある。
- ただし、この差分は SettingsLib 側の表示 / 診断状態更新であり、bond loss 検知、autonomous re-pairing 実行、`ACTION_KEY_MISSING` broadcast の本体ではない。
- `platform/packages/modules/Bluetooth` では `framework/java/android/bluetooth/BluetoothDevice.java`、`android/app/src/com/android/bluetooth/btservice/BondStateMachine.java`、`RemoteDevices.java`、`Utils.java`、`flags/framework.aconfig` を確認した。

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 16 baseline | Android 17 behavior | 関連性 |
| --- | --- | --- | --- |
| `core/java/android/net/flags.aconfig` / `autonomous_repairing_initiation` | flag なし | `namespace: "bluetooth"`、description は Android Bluetooth autonomous repairing changes を有効化する flag と説明 | Android 17 で Bluetooth autonomous repairing feature が追加された frameworks-base 側 evidence。 |
| `SettingsLib` / `BluetoothEventManager`、`CachedBluetoothDevice` | pairing context を bonding failure 判定に使わない | `EXTRA_PAIRING_CONTEXT` を読み取り、`PAIRING_CONTEXT_REPAIRING` の場合は通常の pairing failure と区別 | autonomous re-pairing の存在を UI 側から補強するが、Bluetooth stack 実装ではない。 |
| `BluetoothDevice.EXTRA_PAIRING_CONTEXT` | なし | `ACTION_PAIRING_REQUEST` / `ACTION_BOND_STATE_CHANGED` に pairing context extra を追加 | app が通常 pairing と autonomous re-pairing を区別する API surface。 |
| `BluetoothDevice.PAIRING_CONTEXT_REPAIRING` | なし | autonomous system-initiated re-pairing を示す定数を追加 | 公式文書の re-pairing context に対応。 |
| `BondStateMachine.sendPairingRequestIntent` | pairing context extra なし | autonomous repairing supported 時に `EXTRA_PAIRING_CONTEXT` を broadcast に付与 | app-facing pairing request の変更本体。 |
| `BondStateMachine.broadcastBondStateChangeIntent` | bond state broadcast に pairing context なし | repairing initiator の場合に `PAIRING_CONTEXT_REPAIRING` を付与 | bond state change でも repairing context を伝える path。 |
| `RemoteDevices` / bond-loss path | manual recovery 中心 | bond loss 検知時に autonomous re-pairing を開始し、失敗時に `ACTION_KEY_MISSING` を送る path を追加 | 公式文書の key missing timing と recovery flow に対応。 |

Source context の補足:
- 入口 / 呼出元: Bluetooth stack の bond loss detection、pairing request generation、key missing broadcast、system UI notification / dialog。
- 関連性: Bluetooth module の `BondStateMachine` と `RemoteDevices` が bond transition / repairing context / key missing broadcast を担当する。
- Baseline Android behavior: Android 16 tag には `EXTRA_PAIRING_CONTEXT`、`PAIRING_CONTEXT_REPAIRING`、autonomous repairing initiation path がない。
- Target Android behavior: Android 17 tag では feature flag 有効時、bond loss state で autonomous re-pairing を開始し、pairing/bond state broadcast に repairing context を付与する。
- Source diff type: added behavior / API addition / added feature flag。
- Excluded code paths: SettingsLib の Bluetooth 診断 UI は implementation evidence ではないため補助 evidence に留めた。device repair mode、fingerprint repair strings、CompanionDeviceManager discovery は Bluetooth bond loss recovery ではないため除外した。

<a id="事実観察仮説結論"></a>

##### 事実・観察・仮説・調査上の結論

事実:
- `frameworks-base` の `android-16.0.0_r4` と `android-17.0.0_r1` tag は存在し、調査時点の working tree は clean。
- 公式文書は Android 17 all apps change として autonomous re-pairing を説明し、targetSdkVersion 条件を示していない。
- `frameworks-base` Android 17 tag には `autonomous_repairing_initiation` flag がある。
- `platform/packages/modules/Bluetooth` Android 17 tag には `autonomous_repairing_initiation` flag、`BluetoothDevice.EXTRA_PAIRING_CONTEXT`、`PAIRING_CONTEXT_REPAIRING`、`BondStateMachine` / `RemoteDevices` の autonomous repairing path がある。

観察:
- 適用条件は targetSdkVersion ではなく、Android 17 Bluetooth module、feature flag、bond loss state、device pairing flow に依存する。
- `ACTION_KEY_MISSING` は bond loss path の失敗 / disconnect path と結びついている。

結論:
- `OS_UPDATE_ALL_APPS` と分類する。
- Android 17 OS update + Bluetooth bond loss + autonomous repairing feature enabled 条件で targetSdkVersion 非依存に適用される。
- Confidence は High。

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
- https://developer.android.com/reference/android/bluetooth/BluetoothDevice#ACTION_PAIRING_REQUEST
- https://developer.android.com/reference/android/bluetooth/BluetoothDevice#EXTRA_PAIRING_CONTEXT
- https://developer.android.com/reference/android/bluetooth/BluetoothDevice#ACTION_KEY_MISSING

セクション:
- Autonomous re-pairing for Bluetooth bond losses

ページ種別:
- Behavior changes: all apps

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-19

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

<a id="追加調査-todo"></a>

#### 初回調査時の追加確認項目

- 実機または Bluetooth module test で successful re-pairing / failed re-pairing / user rejection の broadcast timing を確認する。
- release config における `autonomous_repairing_initiation` flag default を確認する。
- device vendor / peripheral ごとの bond loss reason と retry behavior を確認する。
- 再ペアリング後のセキュリティレベルの比較と、既存の鍵が置き換えられる条件を Bluetooth module / テスト用周辺機器で確認する。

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


###### `platform/packages/modules/Bluetooth`

- AOSPプロジェクト: `platform/packages/modules/Bluetooth`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/modules/Bluetooth`
- チェックアウト先: `tmp/aosp-checkouts/Bluetooth/`
- 作業ツリー: 展開中
- 比較元タグ / 解決済みコミット: `android-16.0.0_r4` / `5323f31677c7dfa04de2e6e9fce1012ef4edaff2`
- 比較先タグ / 解決済みコミット: `android-17.0.0_r1` / `c77db469de80f86660bc053bec4dee0c5d4b947c`
- 比較コマンド: `git -C tmp/aosp-checkouts/Bluetooth diff --no-renames --name-only android-16.0.0_r4 android-17.0.0_r1`
- 作業ツリーの変更リスク・制約: 部分クローンの working tree 展開中。根拠は解決済みタグの object 比較だけを使用し、展開途中のファイルを含めない。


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

[関連要約](../../../summaries/all/connectivity/autonomous-repairing-bluetooth-bond-losses-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

#### 対象

Android 17 Behavior Change

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

<a id="根拠evidence"></a>

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-all
- AOSP checkout: `frameworks-base` と `tmp/aosp-checkouts/Bluetooth` の `android-16.0.0_r4` / `android-17.0.0_r1` tag を確認。
- AOSP: `platform/packages/modules/Bluetooth` の `BluetoothDevice.java` に `EXTRA_PAIRING_CONTEXT`、`PAIRING_CONTEXT_USER_PARTICIPATION_REQUESTED`、`PAIRING_CONTEXT_USER_APPROVAL_REQUESTED`、`PAIRING_CONTEXT_REPAIRING` が追加。
- AOSP: `BondStateMachine.java` は autonomous repairing 時に pairing context を `ACTION_PAIRING_REQUEST` / bond state change intent に含める。
- AOSP: `RemoteDevices.java` は bond loss 検出時に autonomous repairing を開始し、repairing 失敗時に `ACTION_KEY_MISSING` を送る path を持つ。
- AOSP: `flags/framework.aconfig` の `autonomous_repairing_initiation` flag は bond loss 検出時の autonomous re-pairing initiation を説明する。
- AOSP: `packages/SettingsLib` に `EXTRA_PAIRING_CONTEXT` / `PAIRING_CONTEXT_REPAIRING` を Bluetooth 診断表示で扱う差分があるが、Bluetooth stack 実装ではない。
- 残る確認事項: release build での flag default / device config override と、実機での peripheral 別 recovery 結果。

#### カメラ連携アプリの例

- LUMIX Sync は、Bluetooth ペアリング、登録済みカメラ、Bluetooth を起点とした Wi-Fi 接続、スリープ復帰後の再接続を公開仕様としている。そのため、Android の Bluetooth bond を作成する機種では優先して確認する必要がある。
- Panasonic Image App は、Wi-Fi のみで接続する機種では直接影響を受けにくい。Bluetooth ペアリングを使う機種は、LUMIX Sync と同様に確認対象となる。
- カメラ側のペアリング情報だけを削除し、Bluetooth の自動修復後に、Wi-Fi 接続への引き継ぎ、リモート撮影、画像転送、手動登録への切り替えが正常に動くことを確認する。
- Panasonic アプリのソースコードは未確認であり、公開されている接続仕様に基づく影響の仮説である。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](autonomous-repairing-bluetooth-bond-losses.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
