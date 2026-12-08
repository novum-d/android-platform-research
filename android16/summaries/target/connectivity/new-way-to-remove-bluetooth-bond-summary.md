# CompanionDeviceManagerによるBluetoothボンド削除API：要約

## 結論

CDM associationで管理しているBluetooth機器をremoveBond(int)でunpairし、bond state broadcastで監視できる。 API_ADDITION_ONLYの説明を維持するが、removeBond method/bodyはr36とr4で同じflagged準備実装。初公開時点をソース存在だけで断定しない。

- 主分類: API_ADDITION_ONLY
- 信頼度: Medium

## 必要な対応

- associationId が現在の package / user の association か。
- association に Bluetooth MAC address があるか。
- `BLUETOOTH_CONNECT` の grant 状態。

## 対象条件

- Android16上でCDMに関連付いた機器に新APIを明示使用。 BLUETOOTH_CONNECT、既存CDM association、呼出元ownership、MAC address。実runtimeにtarget36 gateなし。

BLUETOOTH_CONNECT、既存CDM association、呼出元ownership、MAC address。実runtimeにtarget36 gateなし。

## 検証と未確認

- Android 15タグにflag付き定義があっても、一般向けSDKでの公開状態は確定しない。原調査ではSDKの実物による確認を追加事項としており、非同期処理の完了も戻り値だけでは判断しない。
- Android15/16の製品android.jarによる公開面と、削除完了broadcastの実機受信は未検証。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/connectivity/new-way-to-remove-bluetooth-bond.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [New way to remove bluetooth bond](https://developer.android.com/about/versions/16/behavior-changes-16#bond-removal-api)
- 主レポート: [CompanionDeviceManagerによるBluetoothボンド削除API](../../../behavior-changes/target/connectivity/new-way-to-remove-bluetooth-bond.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。API_ADDITION_ONLYの説明を維持するが、removeBond method/bodyはr36とr4で同じflagged準備実装。初公開時点をソース存在だけで断定しない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
