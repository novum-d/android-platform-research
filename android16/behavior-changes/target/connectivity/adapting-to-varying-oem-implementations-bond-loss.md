<a id="adapting-to-varying-oem-implementations-調査レポート"></a>

# ボンド喪失処理におけるOEM実装差への対応 調査レポート

## 結論と対応

ACTION_KEY_MISSINGが来る場合はlink切断/ボンド保持、来ないOEMでは従来のbond loss処理を継続する。 条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- `ACTION_KEY_MISSING` を受信した場合は bond loss の primary signal とし、ユーザーに remote device 側の bond / range / re-pairing 状態確認を促す。
- `ACTION_KEY_MISSING` 後の自動 reconnect は、remote device が system と bonded ではない可能性を考慮して抑制または user confirmation を挟む。
- `ACTION_KEY_MISSING` が来ない端末では、従来の `ACTION_BOND_STATE_CHANGED`、ACL disconnect、connection failure、app protocol error による bond loss detection を使い続ける。

### 主な未確認・制約

- 公式文書の対象SDKに関する表現と、確認したAOSP経路に対象SDKゲートがないことの関係には解釈を含む。通知・切断・ボンド保持の順序はOEMやBluetooth実装に依存し、AOSPと同一とは限らない。
- OEMのボンド削除・UI・モジュール配信状態と、flagged reason/count APIの製品SDK/flag状態は実機未確認。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16のBluetooth remote bond loss時。OEMごとに実装/送信が異なる。 確認したnative/RemoteDevices経路にtarget36 gateはない。BLUETOOTH_CONNECT、bond済み状態、Bluetooth flags、IOP例外とSettings flagは別条件。

### OS更新・targetSdkVersion・Compat条件

確認したnative/RemoteDevices経路にtarget36 gateはない。BLUETOOTH_CONNECT、bond済み状態、Bluetooth flags、IOP例外とSettings flagは別条件。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- `ACTION_KEY_MISSING` を受信した場合は bond loss の primary signal とし、ユーザーに remote device 側の bond / range / re-pairing 状態確認を促す。
- `ACTION_KEY_MISSING` 後の自動 reconnect は、remote device が system と bonded ではない可能性を考慮して抑制または user confirmation を挟む。
- `ACTION_KEY_MISSING` が来ない端末では、従来の `ACTION_BOND_STATE_CHANGED`、ACL disconnect、connection failure、app protocol error による bond loss detection を使い続ける。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36にもKEY_MISSING／ENCRYPTION_CHANGEのflagged通知定義と鍵喪失処理がある。BR/EDR着信ペアリングのボンド削除経路もあり、OEMやフラグ状態を無視して「全端末が同じ通知順・同じボンド削除」を前提にはできない。
- 比較先・旧target（35）の期待挙動: Android16 r4／targetSdkVersion 35でもKEY_MISSING、認証失敗、GATT／profile切断、ボンド状態を組み合わせて回復を判断する。通常は鍵喪失でもローカルボンドを保持するがIOP削除例外があり、OEM UIや通知順の実測は未確認。
- 比較先・新target（36）の期待挙動: Android16 r4／targetSdkVersion 36でも35と同じ確認範囲で、target36だけを条件にボンド削除・回復方式が切り替わるゲートはない。OEM別の切断・通知・利用者操作を個別に検証する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 公式文書の対象SDKに関する表現と、確認したAOSP経路に対象SDKゲートがないことの関係には解釈を含む。通知・切断・ボンド保持の順序はOEMやBluetooth実装に依存し、AOSPと同一とは限らない。
- OEMのボンド削除・UI・モジュール配信状態と、flagged reason/count APIの製品SDK/flag状態は実機未確認。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Adapting to varying OEM implementations](https://developer.android.com/about/versions/16/behavior-changes-16#bond-loss-oem-impletations)
- 検証対象の説明: ACTION_KEY_MISSINGが来る場合はlink切断/ボンド保持、来ないOEMでは従来のbond loss処理を継続する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/packages/modules/Bluetooth` / `system/stack/btm/btm_sec.cc` — `btm_sec_report_bond_loss|BREDR_INCOMING_PAIRING|LE_ENCRYPT_FAILURE`。BR/EDR/LEのkey missing検出→通知→切断。比較元のremove+pair継続と区別。
- `platform/packages/modules/Bluetooth` / `android/app/src/com/android/bluetooth/btservice/RemoteDevices.java` — `keyMissingCallback|BOND_BONDED|EXTRA_BOND_LOSS_REASON|updateKeyMissingCount|bondLossIopFixNeeded|ACTION_ENCRYPTION_CHANGE`。アプリ可視broadcast、bond保持・例外IOP削除、成功時カウントreset。
- `platform/packages/modules/Bluetooth` / `framework/java/android/bluetooth/BluetoothDevice.java` — `ACTION_KEY_MISSING =|ACTION_ENCRYPTION_CHANGE =|FLAG_ADD_BOND_LOSS_REASON|getKeyMissingCount|BAKLAVA`。public/flagged APIとBLUETOOTH_CONNECT条件。
- `platform/packages/modules/Bluetooth` / `framework/tests/bumble/src/android/bluetooth/pairing/BondLossTest.java` — `getBondedDevices|ACTION_KEY_MISSING|testBondBredrBondLoss`。既存テストソースはbond保持をassertする。テストを実行した証拠ではない。
- `platform/packages/apps/Settings` / `src/com/android/settings/bluetooth/BluetoothKeyMissingReceiver.java` — `getKeyMissingCount|keyMissingFirstTime|enableBluetoothKeyMissingDialog|shouldShowDialog`。Settingsはflag+初回/表示状態でdialog/notification/toastへ分岐。OEM保証ではない。

### 差分解釈

条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。

比較元で確認した挙動: Android15 r36にもKEY_MISSING／ENCRYPTION_CHANGEのflagged通知定義と鍵喪失処理がある。BR/EDR着信ペアリングのボンド削除経路もあり、OEMやフラグ状態を無視して「全端末が同じ通知順・同じボンド削除」を前提にはできない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「確認したnative/RemoteDevices経路にtarget36 gateはない。BLUETOOTH_CONNECT、bond済み状態、Bluetooth flags、IOP例外とSettings flagは別条件。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

公式文書の対象SDKに関する表現と、確認したAOSP経路に対象SDKゲートがないことの関係には解釈を含む。通知・切断・ボンド保持の順序はOEMやBluetooth実装に依存し、AOSPと同一とは限らない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

ACTION_KEY_MISSINGが来る場合はlink切断/ボンド保持、来ないOEMでは従来のbond loss処理を継続する。 条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [ボンド喪失処理におけるOEM実装差への対応 調査レポートの要約](../../../summaries/target/connectivity/adapting-to-varying-oem-implementations-bond-loss-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/packages/modules/Bluetooth`

- 公式リモートURL: https://android.googlesource.com/platform/packages/modules/Bluetooth
- チェックアウト先: `tmp/aosp-checkouts/Bluetooth`
- 比較元タグ・解決済みコミット: `android-15.0.0_r36` → `810eacb8454c957255fec9328e6e41b30a054033`
- 比較先タグ・解決済みコミット: `android-16.0.0_r4` → `5323f31677c7dfa04de2e6e9fce1012ef4edaff2`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/Bluetooth diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- system/stack/btm/btm_sec.cc
git -C tmp/aosp-checkouts/Bluetooth diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- android/app/src/com/android/bluetooth/btservice/RemoteDevices.java
git -C tmp/aosp-checkouts/Bluetooth diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- framework/java/android/bluetooth/BluetoothDevice.java
git -C tmp/aosp-checkouts/Bluetooth diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- framework/tests/bumble/src/android/bluetooth/pairing/BondLossTest.java
```

#### `platform/packages/apps/Settings`

- 公式リモートURL: https://android.googlesource.com/platform/packages/apps/Settings
- チェックアウト先: `tmp/aosp-checkouts/Settings`
- 比較元タグ・解決済みコミット: `android-15.0.0_r36` → `d56148b315549a7f9759e32565cff83cc9bcc3c1`
- 比較先タグ・解決済みコミット: `android-16.0.0_r4` → `f6ec09afb00fb635e247687e032c39ed0c1ec21b`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/Settings diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- src/com/android/settings/bluetooth/BluetoothKeyMissingReceiver.java
```

## 所有者の判断

最終優先度:
- 未判断

判断:
- Human decision required

確認事項:
- 対象アプリが bonded Bluetooth device と reconnect / re-pairing flow を持つか
- `ACTION_KEY_MISSING` が届かない端末での fallback があるか
- 顧客向けに OEM 差分をどの程度説明するか
- 複数 OEM / chipset の実機テストを必須にするか

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: Medium → Medium。
- 今回の差分解釈: 条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 では remote bond loss 検出時に `ACTION_KEY_MISSING` を broadcast し、ACL link を切断しつつ local bond information を保持する AOSP path が追加・整理されている。一方、公式文書は OEM によってこの intent の実装・broadcast が異なる可能性を明記している。

この項目の要点は、新 intent の追加そのものではなく、`ACTION_KEY_MISSING` が届く場合と届かない場合の両方に対応する必要がある点である。`ACTION_KEY_MISSING` が届く場合は primary signal として扱い、届かない場合は Android 15 と同様に `ACTION_BOND_STATE_CHANGED`、ACL disconnect、connection failure など既存の bond loss handling を継続する。

顧客向けには、Android 16 OS 側の Bluetooth behavior と targetSdkVersion 36 で public API として採用できることを分けて説明する必要がある。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

#### 最初に確認する対応候補

- `ACTION_KEY_MISSING` を受信した場合は bond loss の primary signal とし、ユーザーに remote device 側の bond / range / re-pairing 状態確認を促す。

- `ACTION_KEY_MISSING` 後の自動 reconnect は、remote device が system と bonded ではない可能性を考慮して抑制または user confirmation を挟む。

- `ACTION_KEY_MISSING` が来ない端末では、従来の `ACTION_BOND_STATE_CHANGED`、ACL disconnect、connection failure、app protocol error による bond loss detection を使い続ける。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 公式文書の対象SDKに関する表現と、確認したAOSP経路に対象SDKゲートがないことの関係には解釈を含む。通知・切断・ボンド保持の順序はOEMやBluetooth実装に依存し、AOSPと同一とは限らない。

### 対象条件と影響

#### 分類スナップショット

主分類:
- `OS_UPDATE_ALL_APPS`

補足:
- ユーザー指定の初期仮説は `TARGET_SDK_36_CONDITIONAL_WITH_OEM_VARIABILITY` だが、`android16/behavior-changes/APPLICABILITY_CLASSIFICATION.md` にこの exact label はない。
- 公式文書は target apps ページ上で「Apps targeting Android 16 can now receive」と説明する。しかし AOSP の broadcast path には `targetSdkVersion >= 36` gate が見つからない。
- そのため、primary classification は `OS_UPDATE_ALL_APPS` とし、Android 16 Bluetooth stack、Bluetooth bonded device、remote bond loss、receiver / permission、OEM implementation variability を追加条件として扱う。

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで適用されるか | Conditional | Android 16 Bluetooth stack は targetSdk gate なしに `ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` を送る path を持つ。 |
| targetSdkVersion 36 以上が必要か | No / API adoption には Yes | AOSP に targetSdk 36 gate は見つからない。API 36 では action constants が flag なし public API になる。 |
| 追加の実行時条件があるか | Yes | bonded Bluetooth device、remote bond loss、OEM が `ACTION_KEY_MISSING` を broadcast するか、receiver / permission 条件。 |
| Compat Change ID が関係するか | No | Bluetooth `ChangeIds.java` と公式 compat framework で該当 Change ID なし。 |

#### 変更内容

<a id="aosp-defined-behavior"></a>

##### AOSPで定義された挙動

- Android 16 `btm_sec_report_bond_loss()` は remote bond loss を検出すると `bta_dm_remote_key_missing()` を呼び、その後 HCI disconnect を送る。
- Android 16 `RemoteDevices.keyMissingCallback(byte[] address, int reason)` は、対象 device が `BOND_BONDED` である場合に `BluetoothDevice.ACTION_KEY_MISSING` を作成し、`BLUETOOTH_CONNECT` permission の ordered broadcast として送信する。
- Android 16 `RemoteDevices.encryptionChangeCallback()` は `ACTION_ENCRYPTION_CHANGE` を送信し、`EXTRA_ENCRYPTION_STATUS`、`EXTRA_ENCRYPTION_ENABLED`、`EXTRA_KEY_SIZE`、`EXTRA_ENCRYPTION_ALGORITHM` を付与する。
- Android 16 では encryption enabled かつ key missing count が残っている場合、`ACTION_KEY_MISSING_TO_ENCRYPTION_CHANGE` transition を記録し、key missing count を reset する。これは後続の successful encryption を bond restored と扱う根拠になる。

<a id="oem--implementation-dependent-behavior"></a>

##### OEM・実装に依存する挙動

- 公式文書は、Android 16 が新 intent を導入しても implementation / broadcasting は OEM により異なる可能性があると明記している。
- AOSP には `ACTION_KEY_MISSING` が broadcast される標準 path があるが、OEM が同じ path を完全に採用する保証は AOSP だけでは確認できない。
- AOSP 内にも app / device 相性向けの `bondLossIopFixNeeded()` があり、特定 package / device name では `device.removeBond()` を呼ぶ workaround が存在する。これは標準 path とは別に、実装差・相性差があり得ることを示す補助 evidence である。

<a id="android-15-baseline"></a>

##### Android 15の基準動作

- Android 15 tag では `ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` は `@FlaggedApi` 付き API surface として存在する。
- Android 15 `RemoteDevices.keyMissingCallback()` は flags により `BLUETOOTH_CONNECT` broadcast または `BLUETOOTH_CONNECT` + `BLUETOOTH_PRIVILEGED` broadcast に分岐する。
- Android 15 LE encryption failure path では `HCI_ERR_KEY_MISSING` 等で LE link key flag と key type を削除する分岐がある。これは公式文書が説明する「ACTION_KEY_MISSING が来ない場合は Android 15 と同様に bond information が removed」の baseline と整合する。

#### 適用条件

##### OS アップデート時の挙動

- Android 16 の Bluetooth stack に更新されると、AOSP-defined path では remote bond loss 時に `ACTION_KEY_MISSING` broadcast と ACL disconnect が行われる。
- この path に `targetSdkVersion >= 36` gate は見つからない。
- したがって、targetSdkVersion 35 のアプリでも、action string を直接扱い、receiver と permission が適切なら、Android 16 端末上で broadcast を受信する可能性がある。
- ただし実際には OEM implementation、Bluetooth event、receiver visibility、`BLUETOOTH_CONNECT` permission に依存する。

##### targetSdkVersion 36 以上での挙動

- targetSdkVersion 36 以上にしたこと自体で `ACTION_KEY_MISSING` broadcast path が有効化される AOSP gate は確認できない。
- targetSdkVersion / compile SDK 36 では `BluetoothDevice.ACTION_KEY_MISSING` と `ACTION_ENCRYPTION_CHANGE` が flag なし public API として参照できるため、新 signal を正式 API として実装しやすくなる。
- Android 15 端末上で targetSdkVersion 36 にしても、Android 16 の標準 bond loss handling は保証されない。

##### その他の条件

- Bluetooth bonded device を扱う。
- remote device 側の bond loss、key missing、encryption failure、または bonded unencrypted pairing request が発生する。
- `ACTION_KEY_MISSING` を受け取る receiver と `BLUETOOTH_CONNECT` permission がある。
- OEM / vendor / controller / Bluetooth module が AOSP path と同等に `ACTION_KEY_MISSING` を broadcast する。
- `ACTION_KEY_MISSING` が来ない場合の fallback が実装されている。

<a id="期待挙動マトリクス"></a>

#### 期待挙動の比較

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 35 | target gate は見つからないため、receiver / permission / event 条件を満たせば broadcast を受ける可能性がある。API constants としての正式利用は API 36 で行う。 |
| Android 16 / targetSdkVersion 36 | `ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` を public API として実装可能。OEM implementation により受信有無は変動し得る。 |
| Android 15 / targetSdkVersion 36 | Android 16 の AOSP-defined bond loss path はない。Android 15 tag では flagged / flags dependent path と legacy key removal path が中心。 |

##### 詳細マトリクス

| 条件 | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 36 / `ACTION_KEY_MISSING` broadcast あり | primary bond loss signal として扱う。ACL link は system により disconnect、bond information は原則 retained。 |
| Android 16 / targetSdkVersion 36 / `ACTION_KEY_MISSING` broadcast なし | Android 15 と同様の fallback handling が必要。公式文書では ACL link は残り、bond information は removed。 |
| Android 16 / targetSdkVersion 36 / `ACTION_ENCRYPTION_CHANGE` received / encryption success | bond restored とみなし、key missing 状態や user guidance を解除する候補。 |
| Android 16 / targetSdkVersion 36 / `ACTION_ENCRYPTION_CHANGE` received / encryption failure | bond loss / reconnect failure / re-pair guidance の候補 signal として扱う。 |
| Android 16 / targetSdkVersion 36 / ACL disconnected after `ACTION_KEY_MISSING` | AOSP-defined path。自動 reconnect は慎重に扱う。 |
| Android 16 / targetSdkVersion 36 / ACL remains connected without `ACTION_KEY_MISSING` | legacy / OEM-dependent path。bond state と connection failure を併用して検出する。 |
| Android 16 / targetSdkVersion 36 / bond information retained | `ACTION_KEY_MISSING` path の期待値。ただし IOP workaround や OEM 差に注意。 |
| Android 16 / targetSdkVersion 36 / bond information removed | no `ACTION_KEY_MISSING` / legacy path、または workaround path。 |
| Android 16 / targetSdkVersion 36 / OEM implementation broadcasts new intents | AOSP path に近い。new intent を primary signal とする。 |
| Android 16 / targetSdkVersion 36 / OEM implementation does not broadcast `ACTION_KEY_MISSING` | legacy fallback 必須。new intent 受信前提の state machine は避ける。 |
| Android 16 / targetSdkVersion 36 / app handles only `ACTION_BOND_STATE_CHANGED` | Android 16 の primary signal を取りこぼす可能性がある。 |
| Android 16 / targetSdkVersion 36 / app handles `ACTION_KEY_MISSING` and `ACTION_ENCRYPTION_CHANGE` | Android 16 path と bond restored path を扱える。fallback は残す。 |

#### 影響対象

- bonded Bluetooth device を扱うアプリ
- BLE / Classic Bluetooth peripheral と reconnect するアプリ
- `ACTION_BOND_STATE_CHANGED` のみに依存するアプリ
- `ACTION_ACL_CONNECTED` / `ACTION_ACL_DISCONNECTED` に依存するアプリ
- `ACTION_KEY_MISSING` を新たに利用するアプリ
- `ACTION_ENCRYPTION_CHANGE` を新たに利用するアプリ
- remote bond loss を user guidance / re-pairing flow に反映するアプリ
- 自動 reconnect / retry / re-pairing を行うアプリ
- Companion Device Manager と Bluetooth bonding を併用するアプリ
- OEM device 差を吸収する必要がある Bluetooth アプリ

#### Compat framework

- Change ID: 該当なし
- 変更名: 該当なし
- 既定状態: 該当なし
- テスト時の切替可否: 該当なし

根拠:
- Bluetooth module の `android/app/change-ids/com/android/bluetooth/ChangeIds.java` には `ENFORCE_CONNECT = 211757425L` のみで、この behavior 専用 Change ID はない。
- Android 16 compat framework 公式ページで `KEY_MISSING` / `ENCRYPTION_CHANGE` / Bluetooth bond loss に一致する entry は確認できなかった。

#### 顧客向け説明

Android 16 では、remote device の bond loss を検出した場合に `ACTION_KEY_MISSING` を通知し、system が ACL link を切断しながら local bond information を保持する path が用意されています。この intent が届く端末では、アプリはそれを bond loss の primary signal として扱うべきです。

ただし、公式文書は OEM によって implementation / broadcasting が異なる可能性を明記しています。`ACTION_KEY_MISSING` が届かない端末では、Android 15 と同様に bond information が削除される path があり得るため、既存の bond state / disconnect / reconnect failure handling を残してください。Android 16 への OS update の影響と、targetSdkVersion 36 で新 API を採用する影響は分けて説明する必要があります。

### 対応と検証

<a id="推奨対応候補"></a>

#### 対応候補

- `ACTION_KEY_MISSING` を受信した場合は bond loss の primary signal とし、ユーザーに remote device 側の bond / range / re-pairing 状態確認を促す。
- `ACTION_KEY_MISSING` 後の自動 reconnect は、remote device が system と bonded ではない可能性を考慮して抑制または user confirmation を挟む。
- `ACTION_KEY_MISSING` が来ない端末では、従来の `ACTION_BOND_STATE_CHANGED`、ACL disconnect、connection failure、app protocol error による bond loss detection を使い続ける。
- `ACTION_ENCRYPTION_CHANGE` の successful encryption を bond restored signal として扱う。
- OEM / Bluetooth chipset / device model ごとの broadcast sequence をテストし、new intent が届かない場合でも UX が破綻しないようにする。

<a id="テスト観点"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 36
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較
- `ACTION_KEY_MISSING` broadcast の受信有無
- `ACTION_ENCRYPTION_CHANGE` broadcast の受信有無
- encryption status / algorithm / key size extra の内容
- remote device 側で bond を削除した後の reconnect
- Android 側で bond retained / removed の確認
- ACL connected / disconnected broadcast sequence
- `ACTION_BOND_STATE_CHANGED` sequence
- `ACTION_KEY_MISSING` 後に app が reconnect した場合の挙動
- `ACTION_KEY_MISSING` が来ない OEM / device での fallback behavior
- 複数 OEM / device / Bluetooth chipset での behavior 差
- user feedback / re-pairing / forgetting flow の UX
- app process が background の場合の broadcast 受信可否
- receiver manifest / runtime registration の違い
- permission requirement / Bluetooth runtime permission の確認

### 調査の根拠

#### 公式ドキュメント確認

<a id="original-statements"></a>

##### 検証する公式記述

- Android 16 は新 intent を導入するが、implementation / broadcasting は OEM によって異なる可能性がある。
- アプリは bond loss handling をこれらの variation に適応できるよう設計すべきである。
- `ACTION_KEY_MISSING` が broadcast される場合、ACL link は system により切断されるが、bond information は保持される。
- アプリは `ACTION_KEY_MISSING` を bond loss detection の primary signal として使うべきである。
- `ACTION_KEY_MISSING` の後に device が disconnect した場合、device が system とまだ bonded とは限らないため reconnect は慎重に行うべきである。
- `ACTION_KEY_MISSING` が broadcast されない場合、ACL link は接続されたまま、bond information は Android 15 と同様に削除される。
- その場合、以前の Android release と同様の既存 bond loss handling を続けるべきである。

##### 公式本文との差分

- 調査開始時点の公式 HTML はユーザー提示の statements と一致していた。
- 公式 anchor は `bond-loss-oem-impletations` であり、綴りは公式 URL のまま記録する。
- 公式ページの Last updated は 2026-06-24 UTC。

#### AOSP 調査

##### 使用 checkout

- `frameworks-base`: clean。`android-15.0.0_r36` と `android-16.0.0_r4` tag を確認済み。
- `tmp/aosp-checkouts/Bluetooth`: clean。`android-15.0.0_r36` と `android-16.0.0_r4` tag を確認済み。

##### 関連ファイル

- `packages/modules/Bluetooth/framework/api/current.txt`
- `packages/modules/Bluetooth/framework/java/android/bluetooth/BluetoothDevice.java`
- `packages/modules/Bluetooth/android/app/src/com/android/bluetooth/btservice/RemoteDevices.java`
- `packages/modules/Bluetooth/system/stack/btm/btm_sec.cc`
- `packages/modules/Bluetooth/system/bta/dm/bta_dm_sec.cc`
- `packages/modules/Bluetooth/system/btif/src/btif_dm.cc`
- `packages/modules/Bluetooth/system/btif/src/bluetooth.cc`
- `packages/modules/Bluetooth/android/app/change-ids/com/android/bluetooth/ChangeIds.java`
- `frameworks/base/core/res/AndroidManifest.xml`

##### 確認したソース文脈

| ファイル / シンボル | Android 15 の基準挙動 | Android 16 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `BluetoothDevice.ACTION_KEY_MISSING` | `@FlaggedApi(key_missing_public)` 付き。 | flag なし public API。 | 新 signal をアプリが扱える API surface の根拠。 |
| `RemoteDevices.keyMissingCallback()` | flag により permission / broadcast path が分岐。 | `BOND_BONDED` の場合に `ACTION_KEY_MISSING` ordered broadcast を送信。 | `ACTION_KEY_MISSING` broadcast path のアプリ到達点。 |
| `btm_sec_report_bond_loss()` | Android 15 では分散・flag dependent path。 | `bta_dm_remote_key_missing()` 後に `btm_sec_disconnect()`。 | `ACTION_KEY_MISSING` 時の ACL disconnect の native 根拠。 |
| Android 15 `btm_sec.cc` LE key missing branch | `sec_flags` から LE link key known を落とし、key type を none にする branch。 | Android 16 では `btm_sec_report_bond_loss()` により key missing event / disconnect path へ進む。 | no `ACTION_KEY_MISSING` / legacy path で bond information が removed される説明の baseline。 |
| `RemoteDevices.encryptionChangeCallback()` | flag が true の時だけ broadcast。 | flag gate なしで `ACTION_ENCRYPTION_CHANGE` を broadcast。 | bond restored 判定に使う後続 signal の根拠。 |
| `RemoteDevices.bondLossIopFixNeeded()` | なし。 | 特定 app/device 向けに `device.removeBond()` workaround。 | AOSP 標準 path 以外の相性差処理があることの補助 evidence。 |
| `ChangeIds.java` | Bluetooth behavior 専用 Change ID なし。 | 同左。 | compat framework gate がない根拠。 |

入口 / 呼出元:
- HCI security event / encryption change -> `btm_sec_report_bond_loss()` または `bta_dm_on_encryption_change()` -> `BTA_DM_KEY_MISSING_EVT` / `BTA_DM_ENCRYPTION_CHANGE_EVT` -> `btif_dm.cc` -> JNI -> `RemoteDevices` -> Android broadcast。

Unrelated / excluded code paths:
- Bluetooth socket、A2DP、LE subrate など同じ Bluetooth API diff に含まれる変更は、bond loss OEM variation の適用条件判断に直接関係しないため除外した。
- DevicePolicyManager の `THROW_EXCEPTION_WHEN_KEY_MISSING` は Bluetooth bond loss intent ではないため除外した。

#### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| Android 16 `btm_sec_report_bond_loss()` が `bta_dm_remote_key_missing()` 後に disconnect | added / consolidated behavior | `ACTION_KEY_MISSING` broadcast 時に ACL link が disconnected される根拠 | High |
| Android 16 `RemoteDevices.keyMissingCallback()` が `BOND_BONDED` のみ broadcast | changed condition | bond information retained 状態で key missing signal を出す根拠 | High |
| Android 15 LE key missing branch が key flags / key type を消す | baseline behavior | `ACTION_KEY_MISSING` が来ない場合に Android 15 と同様 bond information removed とされる根拠 | Medium |
| Android 16 `RemoteDevices.encryptionChangeCallback()` が status / enabled / key size / algorithm を broadcast | added / changed gate | successful encryption を bond restored と扱う後続 signal の根拠 | High |
| `targetSdkVersion >= 36` gate が見つからない | no target SDK gate found | primary classification を `TARGET_SDK_36_CONDITIONAL` にしない根拠 | Medium |
| OEM variation は公式文書に明記、AOSP では全 OEM を検証不可 | implementation-dependent | AOSP-defined behavior と OEM-dependent behavior を分ける根拠 | Medium |

<a id="facts"></a>

#### 事実

- 公式文書は、`ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` の implementation / broadcasting が OEM によって異なる可能性を明記している。
- Android 16 AOSP には `ACTION_KEY_MISSING` を broadcast する path がある。
- Android 16 AOSP では `ACTION_KEY_MISSING` path が `BOND_BONDED` の device に限定される。
- Android 16 AOSP では `btm_sec_report_bond_loss()` が `bta_dm_remote_key_missing()` の後に ACL disconnect を実行する。
- Android 16 AOSP では `ACTION_ENCRYPTION_CHANGE` に status / enabled / key size / algorithm が含まれる。
- Android 15 AOSP には key missing 時に LE bond key 情報を消す legacy branch がある。
- この behavior 専用の compat Change ID は見つからない。

<a id="observations"></a>

#### 観察

- 公式文書が示す `ACTION_KEY_MISSING` あり / なしの二分岐は、AOSP-defined path と legacy path の両方をアプリが考慮すべきという実装指針として読める。
- AOSP-defined path では `ACTION_KEY_MISSING` が先に出て、ACL disconnect は system 側で行われる。したがって disconnect だけを bond loss と扱う実装は、Android 16 では signal の解釈順序を見直す必要がある。
- `ACTION_KEY_MISSING` が来ない場合は、公式文書どおり従来の bond state / disconnect / reconnect failure based handling が必要になる。
- `bondLossIopFixNeeded()` のような app/device specific workaround は、標準 path から外れる例外が現実にあることを示している。

<a id="hypotheses"></a>

#### 仮説

- 公式文書の targetSdkVersion 36 applicability は API 36 で public constants として実装できることを主に指し、runtime broadcast gate を意味していない可能性が高い。
- OEM が `ACTION_KEY_MISSING` を broadcast しない場合、Android 15 と同様の bond removal / reconnect failure sequence が観測される可能性がある。
- Bluetooth controller / vendor stack / device-specific workaround により、ACL disconnect、bond retention、bond removal、broadcast sequence は端末ごとに差が出る可能性がある。

<a id="conclusions"></a>

#### 調査上の結論

- この項目の primary classification は `OS_UPDATE_ALL_APPS`。ただし実影響は Bluetooth bonded device を扱い、remote bond loss handling を実装しているアプリに限定される。
- `ACTION_KEY_MISSING` が broadcast される場合は primary signal として扱うべきだが、全端末で必ず届く前提にしてはいけない。
- `ACTION_KEY_MISSING` が来ない場合に備え、Android 15 と同様の existing bond loss handling を残す必要がある。
- 顧客向け説明では、Android 16 への OS update で Bluetooth stack behavior が変わる可能性と、targetSdkVersion 36 で新 API を正式利用できることを分離する。

### 調査情報と参照

#### 基本情報

##### 調査対象 Android バージョン

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

調査範囲の補足:

##### Behavior Change 文書

文書:
- https://developer.android.com/about/versions/16/behavior-changes-16#bond-loss-oem-impletations

セクション:
- Adapting to varying OEM implementations

Parent section:
- New intents to handle bond loss and encryption changes

カテゴリ:
- Connectivity

##### 調査日

2026-07-03

##### 信頼度

- Medium

理由:
- AOSP の `ACTION_KEY_MISSING` broadcast path、ACL disconnect path、Android 15 legacy key removal path、`ACTION_ENCRYPTION_CHANGE` restoration path は確認できた。
- ただし OEM / vendor / controller 実装差は AOSP では完全に検証できないため、OEM variability の範囲は公式文書と AOSP の境界整理に留まる。

### 所有者の判断

<a id="human-decision"></a>


最終優先度:
- 未判断

判断:
- Human decision required

確認事項:
- 対象アプリが bonded Bluetooth device と reconnect / re-pairing flow を持つか
- `ACTION_KEY_MISSING` が届かない端末での fallback があるか
- 顧客向けに OEM 差分をどの程度説明するか
- 複数 OEM / chipset の実機テストを必須にするか

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date"></a>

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


###### `platform/packages/modules/Bluetooth`

- AOSPプロジェクト: `platform/packages/modules/Bluetooth`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/modules/Bluetooth`
- チェックアウト先: `tmp/aosp-checkouts/Bluetooth/`
- 作業ツリー: 展開中
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `810eacb8454c957255fec9328e6e41b30a054033`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `5323f31677c7dfa04de2e6e9fce1012ef4edaff2`
- 比較コマンド: `git -C tmp/aosp-checkouts/Bluetooth diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
- 作業ツリーの変更リスク・制約: 部分クローンの working tree 展開中。根拠は解決済みタグの object 比較だけを使用し、展開途中のファイルを含めない。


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

<a id="human-decision-1"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/target/connectivity/adapting-to-varying-oem-implementations-bond-loss-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

#### 対象

Android 16 Behavior Change

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

文書:
- https://developer.android.com/about/versions/16/behavior-changes-16#bond-loss-oem-impletations

<a id="早見マトリクス"></a>

#### 早見表

| シナリオ | 影響 |
| --- | --- |
| Android 16 / targetSdkVersion 35 | target gate は見つからない。action string と receiver 条件を満たせば受信可能性あり。 |
| Android 16 / targetSdkVersion 36 | `ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` を public API として実装可能。OEM により broadcast 有無は変動し得る。 |
| Android 15 / targetSdkVersion 36 | Android 16 の標準 bond loss path はない。Android 15 tag では flagged / flags dependent path と legacy key removal path。 |

<a id="テストマトリクス"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 15 | 35 | 従来挙動。legacy bond loss handling を確認。 |
| Android 16 | 35 | target gate なしのため受信可能性あり。OEM 差分を確認。 |
| Android 16 | 36 | new intent を public API として実装し、fallback と併用。 |

追加テスト:
- `ACTION_KEY_MISSING` broadcast あり / なし
- `ACTION_ENCRYPTION_CHANGE` success / failure
- ACL link disconnected / retained
- bond information retained / removed
- `ACTION_BOND_STATE_CHANGED` sequence
- `ACTION_KEY_MISSING` 後の reconnect
- OEM / device / Bluetooth chipset 差
- background receiver と runtime receiver
- `BLUETOOTH_CONNECT` permission

#### 顧客向け説明

Android 16 では、remote bond loss 検出時に `ACTION_KEY_MISSING` が届く場合があります。この場合、アプリはそれを primary signal として扱い、すぐに自動 reconnect するのではなく、ユーザーに remote device 側の bond 状態確認や re-pair を案内するのが安全です。

ただし、すべての OEM/device で `ACTION_KEY_MISSING` が届くとは限りません。届かない場合に備えて、Android 15 と同様の `ACTION_BOND_STATE_CHANGED`、ACL disconnect、connection failure による fallback handling を残す必要があります。

#### 根拠

- 公式文書: Android 16 target apps / Connectivity / Adapting to varying OEM implementations
- AOSP files: `BluetoothDevice.java`, `RemoteDevices.java`, `btm_sec.cc`, `framework/api/current.txt`, `ChangeIds.java`
- AOSP source context: HCI key missing / encryption change -> Bluetooth stack callback -> `RemoteDevices` -> Android broadcast
- 差分解釈: Android 16 AOSP path は `ACTION_KEY_MISSING` broadcast + ACL disconnect。Android 15 baseline は flagged / legacy key removal path。
- Gate conclusion: targetSdkVersion 36 runtime gate は未確認。OEM variation は公式文書上の追加条件。

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

事実:
- 公式文書は OEM により implementation / broadcasting が異なる可能性を明記。
- Android 16 AOSP には `ACTION_KEY_MISSING` broadcast と ACL disconnect path がある。
- Android 15 AOSP には key missing 時に bond key 情報を消す legacy branch がある。
- Compat Change ID は確認できない。

観察:
- `ACTION_KEY_MISSING` が届く場合と届かない場合で app state machine を分ける必要がある。
- AOSP 内にも app/device specific workaround があり、実装差への注意が必要。

仮説:
- 公式の targetSdkVersion 36 条件は public API 採用条件を指し、runtime broadcast gate ではない可能性が高い。

調査上の結論:
- New intent を primary signal として使いつつ、legacy fallback を必ず残すべき。
- OS update 影響と targetSdkVersion 36 化による API 採用を分けて説明する。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](adapting-to-varying-oem-implementations-bond-loss.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
