<a id="improved-bond-loss-handling-調査レポート"></a>

# ボンド喪失時の処理改善 調査レポート

## 結論と対応

再接続で認証できない既存Bluetoothボンドはリンクを切断し、ローカルのボンド情報を保持してシステムが再ペアリングを案内する。 条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- remote bond loss を `BOND_NONE` だけで検出しない。`ACTION_KEY_MISSING`、authentication failure、GATT disconnect status、profile disconnect、connection retry failure を組み合わせて扱う。
- Android 16 では system dialog が表示され得るため、app 独自 re-pair UI を即時表示して二重 dialog にしない。
- retry loop は aggressive にしない。key missing / auth failure 後は backoff し、ユーザーに remote device の状態確認と re-pair を促す。

### 主な未確認・制約

- 当初調査でAndroid 15のボンド自動削除とペアリング継続を確認したのはBR/EDRの着信ペアリング経路であり、LE/GATTへ同じ処理を一般化しない。OEMの通知・Settings画面はAOSPと異なる可能性がある。
- OEMのボンド削除・UI・モジュール配信状態と、flagged reason/count APIの製品SDK/flag状態は実機未確認。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16上の再接続時のremote bond loss。target36専用ではない。 確認したnative/RemoteDevices経路にtarget36 gateはない。BLUETOOTH_CONNECT、bond済み状態、Bluetooth flags、IOP例外とSettings flagは別条件。

### OS更新・targetSdkVersion・Compat条件

確認したnative/RemoteDevices経路にtarget36 gateはない。BLUETOOTH_CONNECT、bond済み状態、Bluetooth flags、IOP例外とSettings flagは別条件。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- remote bond loss を `BOND_NONE` だけで検出しない。`ACTION_KEY_MISSING`、authentication failure、GATT disconnect status、profile disconnect、connection retry failure を組み合わせて扱う。
- Android 16 では system dialog が表示され得るため、app 独自 re-pair UI を即時表示して二重 dialog にしない。
- retry loop は aggressive にしない。key missing / auth failure 後は backoff し、ユーザーに remote device の状態確認と re-pair を促す。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android 15 r36にはKEY_MISSING通知の準備実装がある。BR/EDRの着信ペアリングでは、既存ボンドを削除してペアリング処理へ進む経路があり、認証失敗・LE暗号化失敗の通知や切断は個別フラグの影響を受ける。LEの全経路が自動でボンドを削除するとは確認していない。
- 比較先・旧target（35）の期待挙動: Android 16 r4／targetSdkVersion 35でも、ボンド済み機器の鍵喪失を検出するとbtm_sec_report_bond_loss()から通知・切断へ進み、通常はローカルのボンド情報を保持する。特定機器・アプリ向けIOP回避処理ではボンド削除もあり得る。
- 比較先・新target（36）の期待挙動: Android 16 r4／targetSdkVersion 36でも、35と同じ鍵喪失・切断・ボンド保持経路を使う。target36固有のゲートは確認できず、通知・再接続・例外はBluetoothの状態、フラグ、機器条件に依存する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 当初調査でAndroid 15のボンド自動削除とペアリング継続を確認したのはBR/EDRの着信ペアリング経路であり、LE/GATTへ同じ処理を一般化しない。OEMの通知・Settings画面はAOSPと異なる可能性がある。
- OEMのボンド削除・UI・モジュール配信状態と、flagged reason/count APIの製品SDK/flag状態は実機未確認。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Improved bond loss handling](https://developer.android.com/about/versions/16/behavior-changes-all#improved-bond-loss-handling)
- 検証対象の説明: 再接続で認証できない既存Bluetoothボンドはリンクを切断し、ローカルのボンド情報を保持してシステムが再ペアリングを案内する。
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

比較元で確認した挙動: Android 15 r36にはKEY_MISSING通知の準備実装がある。BR/EDRの着信ペアリングでは、既存ボンドを削除してペアリング処理へ進む経路があり、認証失敗・LE暗号化失敗の通知や切断は個別フラグの影響を受ける。LEの全経路が自動でボンドを削除するとは確認していない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「確認したnative/RemoteDevices経路にtarget36 gateはない。BLUETOOTH_CONNECT、bond済み状態、Bluetooth flags、IOP例外とSettings flagは別条件。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

当初調査でAndroid 15のボンド自動削除とペアリング継続を確認したのはBR/EDRの着信ペアリング経路であり、LE/GATTへ同じ処理を一般化しない。OEMの通知・Settings画面はAOSPと異なる可能性がある。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

再接続で認証できない既存Bluetoothボンドはリンクを切断し、ローカルのボンド情報を保持してシステムが再ペアリングを案内する。 条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [ボンド喪失時の処理改善 調査レポートの要約](../../../summaries/all/connectivity/improved-bond-loss-handling-summary.md)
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
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

顧客説明優先度:
- TBD by human

リリース判定（Release readiness decision）:
- TBD by human

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: High → High。
- 今回の差分解釈: 条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 では、以前ペアリング済みの Bluetooth device が再接続時に認証できない場合、Bluetooth stack は remote bond loss として扱い、link を切断し、local bond information を保持する。アプリが従来のように「remote bond loss 直後に `BOND_NONE` へ落ちる」「system が自動で再ペアリングを開始する」と仮定している場合、retry、re-pairing UI、analytics、support log の挙動がずれる可能性がある。

Android 16 AOSP では、native stack に `btm_sec_report_bond_loss()` が追加され、BR/EDR authentication failure、BR/EDR incoming pairing、LE encryption failure、LE incoming pairing の key missing reason を Java 層へ渡す。Java 層では `ACTION_KEY_MISSING` を送出し、key missing count を bonded device metadata に記録する。Bumble test では remote が bond を削除した後、Android が `ACTION_KEY_MISSING` と ACL disconnect を受け、対象 device が bonded devices に残ることを検証している。

この変更は targetSdkVersion 36 化だけの影響ではない。Android 16 OS 上で bonded Bluetooth device の remote bond loss が起きる場合に、targetSdkVersion 35 / 36 の両方で影響し得る。

Android 15 と Android 16 で、同じ remote bond loss と自動接続契機がどの状態遷移になるかは、
[Android 15 → 16 挙動比較](improved-bond-loss-handling-android15-to-16-behavior-comparison.md)
にまとめた。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: High

#### 最初に確認する対応候補

- remote bond loss を `BOND_NONE` だけで検出しない。`ACTION_KEY_MISSING`、authentication failure、GATT disconnect status、profile disconnect、connection retry failure を組み合わせて扱う。

- Android 16 では system dialog が表示され得るため、app 独自 re-pair UI を即時表示して二重 dialog にしない。

- retry loop は aggressive にしない。key missing / auth failure 後は backoff し、ユーザーに remote device の状態確認と re-pair を促す。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 当初調査でAndroid 15のボンド自動削除とペアリング継続を確認したのはBR/EDRの着信ペアリング経路であり、LE/GATTへ同じ処理を一般化しない。OEMの通知・Settings画面はAOSPと異なる可能性がある。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `OS_UPDATE_ALL_APPS`

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで適用されるか | Yes / Conditional | 公式 all apps ページ掲載。AOSP Bluetooth stack の remote bond loss / key missing path で Android 16 runtime behavior を確認した。影響は bonded Bluetooth device の remote bond loss / authentication failure 時に限られる。 |
| targetSdkVersion 36 以上が必要か | No | Bluetooth stack / Java service / JNI / native stack の確認範囲で targetSdkVersion 36 gate は見つからない。 |
| 追加の実行時条件があるか | Yes | previously bonded Bluetooth device が reconnection 時に remote bond loss / key missing / authentication failure になること。 |
| Compat Change ID が関係するか | No / Not found | Android 16 compat framework changes page で bond loss / key missing / Bluetooth 関連の該当 compat change は見つからない。AOSP confirmed path でも compat gate は見つからない。 |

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
- Androidバージョン: Android 16
- targetSdkVersion: 条件なし。targetSdkVersion 35 / 36 の両方が影響対象になり得る。
- Device/API condition: previously bonded Bluetooth device を扱うこと。
- Runtime condition: remote device 側の bond reset / key loss / factory reset 等により、reconnection 時に Android 側が認証できないこと。
- Transport/profile condition: AOSP evidence では BR/EDR と LE encryption failure の両方に key missing path がある。アプリ観点では Bluetooth Classic、BLE / GATT、profile 接続、CompanionDeviceManager 併用 device が確認対象。

Compat framework:
- Change ID: 見つからない。
- 変更名: N/A
- 既定状態: N/A
- テスト時の切替可否: N/A

分類信頼度:
- High

分類根拠:
- 公式文書ページ: `behavior-changes-all` の Connectivity section。
- 適用条件の公式記述: Android 16 の Bluetooth stack 変更として説明されている。
- AOSPのtargetSdkVersion条件: 見つからない。
- Compat frameworkの項目: 見つからない。

<a id="変更内容what-changed"></a>

#### 変更内容

##### 変更点

- Android 15の基準動作:
  - BR/EDR / LE の key missing path で `bta_dm_remote_key_missing(...)` と link disconnect が行われる箇所は存在する。
  - `ACTION_KEY_MISSING` は flag 条件や permission 条件つきで扱われ、reason extra や key missing count はない。
  - `btm_io_capabilities_req()` は bonded device の incoming pairing request を受けると `bta_dm_process_remove_device(...)` を呼び、その後 `btm_find_or_alloc_dev()` 以降の pairing request 処理へ進む。これは公式文書の「previously, the system would automatically remove the bond and initiate a new pairing process」に対応する baseline evidence。
  - Settings `BluetoothKeyMissingDialogFragment` は positive button で `BluetoothDevice#removeBond()` を直接呼ぶ。
- Android 16の調査対象動作:
  - native stack に `btm_sec_report_bond_loss(...)` が追加され、remote bond loss detection を理由コードつきで集約する。
  - `btm_sec_report_bond_loss(...)` は `bta_dm_remote_key_missing(...)` を呼び、link が残っていれば `HCI_ERR_AUTH_FAILURE` で disconnect する。
  - Java 層 `RemoteDevices#keyMissingCallback(...)` は bonded device のみを対象に `ACTION_KEY_MISSING` を ordered broadcast し、`EXTRA_BOND_LOSS_REASON` を追加できる。
  - `DatabaseManager` は bonded device metadata に `key_missing_count` を保持し、bond loss 検出で increment、successful encrypted connection で reset する。
  - ACL / GATT disconnect callback は key missing count がある場合、native の local host disconnect reason を app には auth failure として見せる。
  - Settings は `ACTION_KEY_MISSING` を受け、foreground / interactive 条件と key missing count に応じて system dialog、notification、toast を出す。Android 16 r4 の dialog は positive button で device settings へ誘導し、device details 側で re-pair / forget を判断する flow に寄せている。
  - default path では local bond を保持する。例外として、AOSP には特定 package / device name 向けの temporary IOP workaround があり、その場合だけ `removeBond()` が呼ばれ得る。
  - `BondLossTest` は BR/EDR remote bond loss 後に `ACTION_KEY_MISSING`、ACL disconnect、bonded devices list に device が残ることを検証している。

<a id="適用条件applicability"></a>

##### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

###### OS アップデート時の挙動

- Android 16 に OS アップデートしただけで適用されるか: Yes / Conditional。
- targetSdkVersion に依存しない根拠: AOSP confirmed path に targetSdkVersion 36 gate は見つからない。公式文書も all apps ページ。
- Android 15 以前での挙動: Android 15 baseline では key missing path はあるが、Android 16 の `btm_sec_report_bond_loss()`、bond loss reason、key missing count、default retained-bond test は確認できない。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

###### targetSdkVersion 36 以上での挙動

- targetSdkVersion 36 以上で適用されるか: targetSdkVersion 36 は必要条件ではない。
- Android 16 / targetSdkVersion 35: remote bond loss 時の system-managed handling の対象になり得る。
- Android 16 / targetSdkVersion 36: targetSdkVersion 35 と同様に対象になり得る。
- Android 15 / targetSdkVersion 36: Android 16 の Bluetooth stack 差分は OS 側にないため、この all-apps behavior と同じ挙動になる根拠はない。

<a id="その他の条件other-conditions"></a>

###### その他の条件

- Bluetooth Classic: BR/EDR auth failure / incoming pairing path に `btm_sec_report_bond_loss()` がある。
- BLE / GATT: LE encryption failure path に `btm_sec_report_bond_loss()` があり、GATT app callback は auth failure に変換され得る。
- Local unpair / forget device: user または app / privileged path が local bond を削除する場合は別挙動であり、remote bond loss ではない。
- Normal disconnect: authentication failure / key missing がない通常 disconnect は今回の retained bond / bond loss dialog path とは別。
- App-facing broadcast: Android 16 target-only documentation によると `ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` の受信は targetSdkVersion 36 関連項目として扱われる。all-apps behavior の存在と、app が新 intent を受けられる条件は分けて検証する必要がある。

<a id="期待挙動マトリクスrequired-behavior-matrix"></a>

#### 期待挙動マトリクス

| OS / targetSdkVersion | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 35 | remote bond loss 時、Android 16 Bluetooth stack の system-managed handling が適用され得る。targetSdkVersion 36 は不要。 |
| Android 16 / targetSdkVersion 36 | targetSdkVersion 35 と同様。追加で target-only の `ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` 受信条件は別途確認対象。 |
| Android 15 / targetSdkVersion 36 | Android 16 の `btm_sec_report_bond_loss()` / retained-bond test path はない。targetSdkVersion 36 だけで同じ behavior になる根拠はない。 |

##### 詳細マトリクス

| シナリオ | 期待影響（Expected impact） |
| --- | --- |
| Android 16 / targetSdkVersion 35 / previously bonded Bluetooth device | remote bond loss が起きると system-managed handling の対象になり得る。 |
| Android 16 / targetSdkVersion 36 / previously bonded Bluetooth device | targetSdkVersion 35 と同様。 |
| Android 16 / targetSdkVersion 35 / remote bond loss on reconnect | link disconnect、local bond retained、system dialog 表示が期待される。 |
| Android 16 / targetSdkVersion 36 / remote bond loss on reconnect | targetSdkVersion 35 と同様。 |
| Android 16 / authentication failure on reconnection | key missing count がある場合、ACL / GATT callback で auth failure として見える。 |
| Android 16 / normal disconnect without bond loss | 今回の bond loss retained-bond path ではない。 |
| Android 16 / local user forgets / unpairs device | local bond removal なので `BOND_NONE` transition が期待される。remote bond loss とは別。 |
| Android 16 / system disconnects link | `btm_sec_report_bond_loss()` は link が有効なら `HCI_ERR_AUTH_FAILURE` で disconnect する。 |
| Android 16 / local bond information retained | default path では bonded device list に残る。`BondLossTest` が検証している。 |
| Android 16 / system dialog displayed | Settings `BluetoothKeyMissingReceiver` / `BluetoothKeyMissingDialog` が `ACTION_KEY_MISSING` から dialog / notification / toast を出す。 |
| Android 16 / user follows dialog to re-pair | app 独自 flow と重複しないか確認が必要。 |
| Android 16 / app expects automatic bond removal | `BOND_NONE` を即時前提にすると誤判定の可能性。 |
| Android 16 / app expects automatic pairing process | system-managed user-directed re-pairing へ変わるため確認が必要。 |
| Android 16 / app listens to ACTION_BOND_STATE_CHANGED | remote bond loss 直後に `BOND_NONE` が来ない可能性がある。 |
| Android 16 / app receives BOND_NONE | local unpair、manual `removeBond()`、IOP workaround など限定条件で発生し得る。 |
| Android 16 / app does not receive BOND_NONE because local bond is retained | default retained-bond path ではこの想定が妥当。 |
| Android 16 / app calls createBond() after dialog | user-driven re-pairing flow として確認対象。 |
| Android 16 / app calls removeBond() manually | local unpair path として `BOND_NONE` transition を確認。 |
| Android 16 / Bluetooth Classic device | BR/EDR auth failure / incoming pairing path で対象。 |
| Android 16 / BLE / GATT device | LE encryption failure path と GATT disconnect auth failure conversion が対象。 |
| Android 16 / HID / audio profile device | profile-specific retry / reconnect と system-managed bond loss dialog の相互作用を確認。 |
| Android 16 / CompanionDeviceManager-managed Bluetooth device | CDM association と Bluetooth bond state の両方を確認。 |
| Android 15 / targetSdkVersion 35 / remote bond loss behavior | Android 15 baseline として比較。Android 16 retained-bond path と混同しない。 |
| Android 15 / targetSdkVersion 36 / same app behavior if technically comparable | targetSdkVersion 36 だけでは Android 16 stack behavior は入らない。 |
| app updates retry / re-pair flow for system-managed bond loss dialog | 推奨。system UI と競合しない retry / re-pair 導線へ調整。 |
| app continues relying on automatic bond removal / automatic re-pairing | Android 16 で互換性リスク。 |

<a id="影響対象affected-apps"></a>

#### 影響対象

- bonded Bluetooth device を扱うアプリ。
- Bluetooth Classic device と接続するアプリ。
- BLE / GATT device と接続するアプリ。
- CompanionDeviceManager と Bluetooth device を併用するアプリ。
- wearable / earbuds / health device / IoT / camera / tracker / automotive accessory を扱うアプリ。
- remote device 側の bond reset / factory reset / key loss が発生し得るアプリ。
- `ACTION_BOND_STATE_CHANGED` / `BOND_NONE` に依存するアプリ。
- authentication failure を独自 UI / retry / re-pair flow で扱うアプリ。
- automatic bond removal / automatic re-pairing を前提にしているアプリ。
- connection failure analytics / customer support logs を持つアプリ。
- Bluetooth permission / nearby devices permission / location privacy の影響に敏感なアプリ。

<a id="影響が低いケースlower-impact--non-impact-cases"></a>

##### 影響が低いケース

- Bluetooth bonded device を使わないアプリ。
- scan only / unbonded connection のみを使うアプリ。
- remote bond loss 時に system-managed re-pairing UI を許容できるアプリ。
- automatic bond removal を前提にしないアプリ。
- authentication failure と user-driven re-pairing を graceful に扱えるアプリ。
- Android 15 以前のみで動くアプリ。ただし Android 16 へ OS update される可能性がある device は確認対象。

### 対応と検証

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- remote bond loss を `BOND_NONE` だけで検出しない。`ACTION_KEY_MISSING`、authentication failure、GATT disconnect status、profile disconnect、connection retry failure を組み合わせて扱う。
- Android 16 では system dialog が表示され得るため、app 独自 re-pair UI を即時表示して二重 dialog にしない。
- retry loop は aggressive にしない。key missing / auth failure 後は backoff し、ユーザーに remote device の状態確認と re-pair を促す。
- analytics / support log は `BOND_NONE`、auth failure、key missing、manual removeBond、system dialog dismissal を分けて記録する。
- targetSdkVersion 36 へ移行する場合は、target-only の `ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` 項目も別途確認する。
- Bluetooth Classic と BLE / GATT の両方を扱うアプリは transport ごとに再接続・再ペアリング動線を検証する。

<a id="テスト観点test-plan"></a>

#### テスト観点

必須比較:
- Android 15 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 36。
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較。

機能テスト:
- previously bonded device。
- remote device bond deleted / factory reset / key missing。
- reconnect authentication failure。
- normal disconnect / reconnect。
- local user unpair / forget。
- Bluetooth Classic pairing。
- BLE / GATT bonding。
- CompanionDeviceManager-managed pairing, if applicable。
- `ACTION_BOND_STATE_CHANGED` broadcast。
- `BOND_BONDED` / `BOND_NONE` state transitions。
- `ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` 受信可否。
- `createBond()` / `removeBond()`。
- system bond loss dialog display。
- user re-pair flow from dialog。
- app custom re-pair UI interaction with system dialog。
- automatic retry / backoff behavior。
- connection failure / pairing failure analytics。
- logcat / `dumpsys bluetooth_manager` / `dumpsys bluetooth_manager --proto` / bugreport。
- Bluetooth module logs / btsnoop if available。
- user-visible failure / silent failure / duplicate dialogs。
- regression testing for pairing success, bond loss, re-pairing, and normal reconnect。

観察すべき結果:
- Android 16 default path で local bond が retained されるか。
- `BOND_NONE` が remote bond loss 直後に出ないか。
- GATT / profile callback が auth failure として見えるか。
- system dialog と app UI が競合しないか。
- OEM device で `ACTION_KEY_MISSING` broadcast / dialog 表示に差がないか。

<a id="evidence-gaps--limitations"></a>

#### 不足している根拠と制約

- Android 15 baseline の automatic remove + pairing continuation は BR/EDR incoming pairing path で確認した。LE / GATT では key missing notification / disconnect path は確認したが、同じ automatic remove + pairing continuation としては扱わない。
- OEM Bluetooth UI / Settings / Pixel-specific implementation は AOSP Bluetooth module / AOSP Settings と異なる可能性がある。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

公式文書は以下を説明している。

- Starting in Android 16, Bluetooth stack は remote bond loss 検出時の security と user experience を改善する。
- 以前は system が bond を自動削除し、新しい pairing process を開始することがあり、unintentional re-pairing につながり得た。
- 多くのケースで app が bond loss event を一貫して扱っていなかった。
- Android 16 は bond loss handling を system 側に改善・統一する。
- previously bonded Bluetooth device が再接続時に認証できない場合、system は link を切断し、local bond information を保持し、bond loss を通知して re-pair を促す system dialog を表示する。

##### 公式文書との差分確認

- requested anchor `#improved-bond-loss-handling` は現在の公式 HTML 上で確認できた。
- 公式文書の該当 section は 2026-06-24 UTC 更新の Android 16 all apps ページに存在する。
- 依頼の Original statements は現在の公式本文と一致する。

<a id="解釈interpretation"></a>

##### 解釈

この Behavior Change は、remote device 側で bond が失われたときに Android が自動で local bond を削除して再ペアリングへ進むのではなく、system が bond loss を検出・通知し、user-driven な再ペアリングへ誘導する変更である。

API surface 上は Android 16 target-only ページに「New intents to handle bond loss and encryption changes」があり、`ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` の受信は targetSdkVersion 36 の関連項目として扱われている。ただし、本 report の対象は all-apps ページの runtime behavior であり、target-only の新 intent 受信要件とは分けて扱う。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `tmp/aosp-checkouts/Bluetooth/system/stack/btm/btm_sec.cc`
- `tmp/aosp-checkouts/Bluetooth/system/bta/dm/bta_dm_sec.cc`
- `tmp/aosp-checkouts/Bluetooth/system/btif/src/bluetooth.cc`
- `tmp/aosp-checkouts/Bluetooth/android/app/jni/com_android_bluetooth_btservice_AdapterService.cpp`
- `tmp/aosp-checkouts/Bluetooth/android/app/src/com/android/bluetooth/btservice/RemoteDevices.java`
- `tmp/aosp-checkouts/Bluetooth/android/app/src/com/android/bluetooth/btservice/AdapterService.java`
- `tmp/aosp-checkouts/Bluetooth/android/app/src/com/android/bluetooth/btservice/storage/DatabaseManager.java`
- `tmp/aosp-checkouts/Bluetooth/android/app/src/com/android/bluetooth/gatt/GattService.java`
- `tmp/aosp-checkouts/Bluetooth/framework/java/android/bluetooth/BluetoothDevice.java`
- `tmp/aosp-checkouts/Bluetooth/framework/api/current.txt`
- `tmp/aosp-checkouts/Bluetooth/framework/tests/bumble/src/android/bluetooth/pairing/BondLossTest.java`
- `tmp/aosp-checkouts/Settings/AndroidManifest.xml`
- `tmp/aosp-checkouts/Settings/src/com/android/settings/bluetooth/BluetoothKeyMissingReceiver.java`
- `tmp/aosp-checkouts/Settings/src/com/android/settings/bluetooth/BluetoothKeyMissingDialog.java`
- `tmp/aosp-checkouts/Settings/src/com/android/settings/bluetooth/BluetoothKeyMissingDialogFragment.java`
- `tmp/aosp-checkouts/Settings/res/layout/bluetooth_key_missing.xml`
- `tmp/aosp-checkouts/Settings/res/values/strings.xml`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15 の基準挙動（baseline） | Android 16 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `btm_sec.cc` / BR/EDR incoming pairing | bonded device の incoming pairing request で `bta_dm_process_remove_device()` を呼び、その後 pairing request 処理へ進む path がある。bonded かつ非 encrypted の場合は flag 条件で key missing 通知 / disconnect path がある。 | bonded かつ非 encrypted なら pairing request を reject し、`btm_sec_report_bond_loss(... BREDR_INCOMING_PAIRING)` に集約し、key missing event と disconnect を行う。 | remote bond loss / incoming pairing 検出、および以前の automatic remove + pairing continuation から Android 16 の bond loss handling への差分根拠。 |
| `btm_sec.cc` / auth complete `HCI_ERR_KEY_MISSING` | flag 条件つきで `bta_dm_remote_key_missing(...)` と disconnect。 | `btm_sec_report_bond_loss(... BREDR_AUTH_FAILURE)` に集約。 | previously bonded device が reconnection auth failure になる中心 path。 |
| `btm_sec.cc` / LE encryption failure | `HCI_ERR_KEY_MISSING` で key missing 通知し、flag 条件で disconnect。 | `btm_sec_report_bond_loss(... LE_ENCRYPT_FAILURE)` に集約し、disconnect。 | BLE / GATT device への影響根拠。 |
| `bta_dm_sec.cc#bta_dm_remote_key_missing` | `bd_addr` のみを event に載せる。 | `bd_addr` と `reason` を event に載せる。 | native から Java callback へ bond loss reason を伝える根拠。 |
| `AdapterService.cpp#key_missing_callback` | address のみを Java callback に渡す。 | address と reason を Java callback に渡す。 | JNI 境界の差分根拠。 |
| `RemoteDevices#keyMissingCallback` | `ACTION_KEY_MISSING` を送る。reason extra / count / retained bond tracking はない。 | bonded device のみを対象に `ACTION_KEY_MISSING` を ordered broadcast し、`EXTRA_BOND_LOSS_REASON` と key missing count を扱う。 | app-facing signal と local bond retained state tracking の Java layer 根拠。 |
| `RemoteDevices#keyMissingCallback` IOP workaround | 該当なし。 | 特定 package / device name で `device.removeBond()` する temporary workaround がある。 | Android 16 でも例外的に local bond が削除され得る条件。 |
| `DatabaseManager#updateKeyMissingCount` | 該当なし。 | bonded device metadata に key missing count を保存し、成功時に reset。 | local bond information を保持したまま bond loss state を追跡する根拠。 |
| `RemoteDevices#aclStateChangeCallback` | local host disconnect reason を auth failure に変換する key missing count 条件はない。 | key missing count がある場合、app callback へ `HCI_ERR_AUTH_FAILURE` 相当を通知。 | app-managed reconnect / retry behavior への影響根拠。 |
| `GattService#onDisconnected` | key missing count による disconnect status 変換はない。 | key missing count がある場合、GATT callback へ auth failure status を返す。 | BLE / GATT app への影響根拠。 |
| `BluetoothDevice.java` / API surface | `ACTION_KEY_MISSING` は Android 15 に存在するが flagged / permission 条件が異なる。 | `EXTRA_BOND_LOSS_REASON` と `BOND_LOSS_REASON_*`、`getKeyMissingCount()` が追加される。 | API surface 追加と runtime behavior の関係整理。 |
| `BondLossTest` | 該当 test は Android 15 baseline にない。 | remote が bond を削除した後、Android が `ACTION_KEY_MISSING` と disconnect を受け、bonded device list に残ることを検証。 | retained local bond behavior の最も直接的な test evidence。 |
| Settings `BluetoothKeyMissingReceiver` / `BluetoothKeyMissingDialog` | `ACTION_KEY_MISSING` receiver / dialog は存在し、dialog の positive button は `removeBond()` を直接呼ぶ。 | `ACTION_KEY_MISSING` 受信後、first key-missing なら foreground dialog または notification を出す。dialog は device details へ誘導し、2 回目以降は toast へ変える。 | 公式文書の system dialog / re-pair guidance の UI path 根拠。 |
| Settings strings / layout | title は device not connected、message は forget then pair again。 | title は can not connect、message は device settings への誘導。device details 用の key missing guidance string も追加。 | Android 16 で user-guided handling へ寄せた UI 差分の根拠。 |

必須記入項目（Required context）:
- 入口 / 呼出元: Bluetooth controller / remote device reconnect -> native security manager `btm_sec.cc` -> BTA / BTIF callback -> JNI `AdapterService.cpp` -> Java `RemoteDevices#keyMissingCallback` -> app-facing broadcast / callbacks。
- 関連クラス・サービスの責務: native stack は key missing / authentication failure / encryption failure を検出し、Java Bluetooth service は broadcast、metadata、disconnect callback reason を app-facing signal に変換する。
- アプリAPI・システムイベントから変更箇所への経路: app が bonded device へ connect / GATT connect / profile connect する、または remote が再接続する。remote 側で bond が失われていると authentication / encryption が失敗し、Android 16 stack が bond loss として disconnect し、local bond を保持する。
- 関連しない経路を除外した理由: local user unpair、normal disconnect、initial pairing、temporary pairing、PBAP specific re-pair notification、CompanionDeviceManager association creation は remote bond loss handling の中心挙動ではないため、補助情報としてのみ扱った。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| `btm_sec_report_bond_loss()` 追加 | BR/EDR / LE の remote bond loss handling を native stack に集約。 | 公式文書の「improved the bond loss handling to the system」に対応。 | High |
| `bta_dm_remote_key_missing` / JNI callback が reason を受け渡す | bond loss reason を Java 層へ伝える added behavior。 | Android 16 で system / app-facing signal が具体化された根拠。 | High |
| `RemoteDevices#keyMissingCallback` が `EXTRA_BOND_LOSS_REASON` と key missing count を扱う | local bond を削除せず、bond loss state を bonded metadata として追跡する。 | 公式文書の「retain local bond information」に対応。 | High |
| `BondLossTest` が bonded devices list に残ることを assert | remote bond loss 後も local bond が保持されることを test で確認。 | retained local bond behavior の直接根拠。 | High |
| `RemoteDevices` / `GattService` が disconnect reason を auth failure に変換 | app callback では authentication failure として見える可能性が高い。 | app retry / analytics / failure handling への影響根拠。 | High |
| `device.removeBond()` が IOP workaround に限定される | Android 16 でも特定 app / device 例外はあるが general path ではない。 | 「常に retained」と断定しないための例外条件。 | High |
| Settings に `BluetoothKeyMissingReceiver` / `BluetoothKeyMissingDialog` が存在 | Bluetooth module の `ACTION_KEY_MISSING` を Settings が受け、dialog / notification / toast を出す。Android 16 r4 では device details へ誘導する。 | 公式文書の system dialog / user-directed re-pair guidance に対応。 | High |
| targetSdkVersion / compat gate が見つからない | OS update all-apps behavior として解釈。 | classification を `OS_UPDATE_ALL_APPS` とする根拠。 | High |

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式文書は Android 16 all apps page の Connectivity section にこの項目を掲載している。
- 公式文書は remote bond loss 検出時に link disconnect、local bond information retention、system dialog による re-pair 誘導を説明している。
- Android 16 AOSP Bluetooth stack には `btm_sec_report_bond_loss()` が存在し、BR/EDR auth failure、BR/EDR incoming pairing、LE encryption failure、LE incoming pairing を key missing reason として扱う。
- Android 16 `RemoteDevices#keyMissingCallback()` は bonded device に対して `ACTION_KEY_MISSING` を ordered broadcast し、key missing count を increment する。
- Android 16 Settings `BluetoothKeyMissingReceiver` は `ACTION_KEY_MISSING` を受け、`enableBluetoothKeyMissingDialog` flag が有効な場合に key missing dialog / notification / toast を出す。
- Android 16 `BondLossTest` は remote が bond を削除した後、Android が `ACTION_KEY_MISSING` と ACL disconnect を受け、対象 device が bonded devices list に残ることを検証している。
- targetSdkVersion 36 gate と compat framework Change ID は確認できない。

<a id="observations"></a>

##### 観察

- Android 15 にも key missing notification / disconnect path はあるが、Android 16 は reason、count、test coverage、app-facing auth failure conversion を追加し、system-managed handling として整理している。
- Android 15 の BR/EDR incoming pairing path には bonded device の自動 remove と pairing continuation がある。一方 Android 16 の非 encrypted bonded path は pairing request を reject して bond loss として扱う。
- Android 16 でも temporary IOP workaround として特定 package / device name に対して `removeBond()` が呼ばれる可能性がある。
- target-only ページには `ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` の新 intent 受信に関する説明があるため、all-apps runtime behavior と app が新 intent を受ける条件は混同しない。
- Android 15 Settings の key-missing dialog は positive button で `removeBond()` を直接呼ぶが、Android 16 r4 の dialog は device details へ誘導する。これにより、Android 16 の「local bond を保持してユーザーに状況を説明する」方向と整合する。

<a id="hypotheses"></a>

##### 仮説

- OEM 実装差により、`ACTION_KEY_MISSING` の broadcast 有無や user-facing dialog 表示にはばらつきがあり得る。公式 target-only ページも OEM 実装差に注意を促している。
- `ACTION_BOND_STATE_CHANGED` / `BOND_NONE` に依存する legacy app は、Android 16 default path では remote bond loss を即座に検出できない可能性がある。

<a id="conclusions"></a>

##### 調査上の結論

- この Behavior Change の primary classification は `OS_UPDATE_ALL_APPS`。
- targetSdkVersion 36 化そのものではなく、Android 16 OS 上の Bluetooth stack behavior が主因である。
- bonded Bluetooth device を扱う app は、remote bond loss 時に automatic bond removal / automatic re-pairing / immediate `BOND_NONE` を前提にしない設計へ見直す必要がある。
- app の re-pair flow は、system-managed dialog と競合しないよう、authentication failure、`ACTION_KEY_MISSING`、disconnect callback、manual `removeBond()` / `createBond()` の順序を Android 16 実機で確認する必要がある。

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
- AOSP checkout `frameworks-base`、`tmp/aosp-checkouts/Bluetooth`、`tmp/aosp-checkouts/Settings` は clean で、`android-15.0.0_r36` / `android-16.0.0_r4` tag の存在を確認した。

以前のtargetSdkVersion:
- 35

対象targetSdkVersion:
- 36

<a id="behavior-change-文書behavior-change-source"></a>

##### Behavior Change 文書

文書:
- https://developer.android.com/about/versions/16/behavior-changes-all#improved-bond-loss-handling

Page:
- Behavior changes: all apps

カテゴリ:
- Connectivity

セクション:
- Improved bond loss handling

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-06

<a id="信頼度confidence"></a>

##### 信頼度

- High

理由:
- 公式文書は Android 16 all apps / Connectivity section として、targetSdkVersion に関係なく Android 16 上の Bluetooth stack の挙動変更を説明している。
- AOSP Bluetooth module では、Android 16 で `btm_sec_report_bond_loss()` による remote bond loss の統一処理、link disconnect、`ACTION_KEY_MISSING` 送出、key missing count 記録、GATT / ACL disconnect reason の `HCI_ERR_AUTH_FAILURE` 変換、bonded device list に残ることを検証する `BondLossTest` を確認した。
- AOSP Settings では、`ACTION_KEY_MISSING` を受ける `BluetoothKeyMissingReceiver`、`BluetoothKeyMissingDialog`、`BluetoothKeyMissingDialogFragment` を確認した。Android 16 r4 では初回 key missing 時に dialog / notification を出し、device details へ誘導する path がある。
- targetSdkVersion gate / compat framework gate は確認できない。
- Android 15 baseline の bonded incoming pairing path では、`btm_io_capabilities_req()` が bonded device を検出して `bta_dm_process_remove_device()` を呼び、その後 `btm_find_or_alloc_dev()` から pairing request 処理へ進む経路を確認した。Android 16 r4 では同じ非 encrypted bonded device path が `btm_sec_report_bond_loss(... BREDR_INCOMING_PAIRING)` に変わり、pairing request を reject して bond loss として通知・切断する。
- Android 15 Settings dialog では positive button が `removeBond()` を直接呼ぶ一方、Android 16 r4 Settings dialog は device settings へ誘導する。native stack と Settings UI の両方で、Android 16 が automatic removal ではなく user-guided handling に寄っていることを確認した。

### 所有者の判断

<a id="人間の判断欄human-decision"></a>


最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

顧客説明優先度:
- TBD by human

リリース判定（Release readiness decision）:
- TBD by human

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


###### `platform/packages/modules/Bluetooth`

- AOSPプロジェクト: `platform/packages/modules/Bluetooth`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/modules/Bluetooth`
- チェックアウト先: `tmp/aosp-checkouts/Bluetooth/`
- 作業ツリー: 展開中
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `810eacb8454c957255fec9328e6e41b30a054033`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `5323f31677c7dfa04de2e6e9fce1012ef4edaff2`
- 比較コマンド: `git -C tmp/aosp-checkouts/Bluetooth diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
- 作業ツリーの変更リスク・制約: 部分クローンの working tree 展開中。根拠は解決済みタグの object 比較だけを使用し、展開途中のファイルを含めない。


###### `platform/packages/apps/Settings`

- AOSPプロジェクト: `platform/packages/apps/Settings`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/apps/Settings`
- チェックアウト先: `tmp/aosp-checkouts/Settings/`
- 作業ツリー: 展開中
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `d56148b315549a7f9759e32565cff83cc9bcc3c1`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `f6ec09afb00fb635e247687e032c39ed0c1ec21b`
- 比較コマンド: `git -C tmp/aosp-checkouts/Settings diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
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

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/all/connectivity/improved-bond-loss-handling-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

Behavior Change:
- Improved bond loss handling

公式文書:
- https://developer.android.com/about/versions/16/behavior-changes-all#improved-bond-loss-handling

カテゴリ:
- Connectivity

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 影響 |
| --- | --- |
| Android 16 / targetSdkVersion 35 | remote bond loss 時の system-managed handling が適用され得る |
| Android 16 / targetSdkVersion 36 | targetSdkVersion 35 と同様。targetSdkVersion 36 固有ではない |
| Android 15 / targetSdkVersion 36 | Android 16 Bluetooth stack 差分はない。targetSdkVersion 36 だけでは同じ挙動にならない |
| remote bond loss on reconnect | link disconnect、local bond retained、system dialog による re-pair 誘導 |
| normal disconnect | 今回の bond loss path ではない |
| local user forget / unpair | local bond removal なので `BOND_NONE` transition が期待される |
| app expects automatic bond removal | Android 16 で互換性リスク |
| app expects automatic re-pairing | Android 16 で user-directed re-pairing へ変わる可能性 |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 OS（Device OS） | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 15 | 35 | baseline。remote bond loss 時の従来挙動を記録 |
| Android 16 | 35 | link disconnect、local bond retained、system-managed bond loss handling |
| Android 16 | 36 | targetSdkVersion 35 と同様。新 intent 受信条件は別途確認 |
| Android 15 | 36 | 技術的に検証可能なら比較。Android 16 OS update impact と混同しない |

追加テスト:
- remote device bond deleted / factory reset / key missing
- reconnect authentication failure
- normal disconnect / reconnect
- local user unpair / forget
- Bluetooth Classic / BLE / GATT
- `ACTION_BOND_STATE_CHANGED` / `BOND_BONDED` / `BOND_NONE`
- `ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE`
- `createBond()` / `removeBond()`
- system bond loss dialog and app custom re-pair UI
- logcat / dumpsys / bugreport / btsnoop

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

この変更は targetSdkVersion 36 化だけで発生するものではなく、Android 16 OS 上で bonded Bluetooth device の remote bond loss が発生した場合の Bluetooth stack 挙動です。Android 16 では system が local bond を保持し、ユーザーに re-pair を促すため、アプリ側で immediate `BOND_NONE` や automatic re-pairing を前提にした flow は見直しが必要です。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: Android 16 all apps / Connectivity / Improved bond loss handling
- AOSP files:
  - `system/stack/btm/btm_sec.cc`
  - `system/bta/dm/bta_dm_sec.cc`
  - `android/app/jni/com_android_bluetooth_btservice_AdapterService.cpp`
  - `android/app/src/com/android/bluetooth/btservice/RemoteDevices.java`
  - `android/app/src/com/android/bluetooth/btservice/storage/DatabaseManager.java`
  - `android/app/src/com/android/bluetooth/gatt/GattService.java`
  - `framework/java/android/bluetooth/BluetoothDevice.java`
  - `framework/tests/bumble/src/android/bluetooth/pairing/BondLossTest.java`
  - `Settings/AndroidManifest.xml`
  - `Settings/src/com/android/settings/bluetooth/BluetoothKeyMissingReceiver.java`
  - `Settings/src/com/android/settings/bluetooth/BluetoothKeyMissingDialog.java`
  - `Settings/src/com/android/settings/bluetooth/BluetoothKeyMissingDialogFragment.java`
- 差分解釈:
  - added behavior: `btm_sec_report_bond_loss()`、bond loss reason、key missing count
  - changed behavior: local host disconnect reason を app-facing auth failure に変換
  - UI behavior: `ACTION_KEY_MISSING` から Settings の dialog / notification / toast と device settings 誘導につながる
  - retained behavior: default path で local bond を保持
  - exception: selected IOP workaround では `removeBond()` が呼ばれ得る
- Gate conclusion:
  - Android 16 OS 上、bonded Bluetooth device の remote bond loss 時に targetSdkVersion と無関係に影響し得る。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](improved-bond-loss-handling.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
