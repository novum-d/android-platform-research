# ボンド喪失処理におけるOEM実装差への対応 調査レポート：要約

## 結論

ACTION_KEY_MISSINGが来る場合はlink切断/ボンド保持、来ないOEMでは従来のbond loss処理を継続する。 条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- `ACTION_KEY_MISSING` を受信した場合は bond loss の primary signal とし、ユーザーに remote device 側の bond / range / re-pairing 状態確認を促す。
- `ACTION_KEY_MISSING` 後の自動 reconnect は、remote device が system と bonded ではない可能性を考慮して抑制または user confirmation を挟む。
- `ACTION_KEY_MISSING` が来ない端末では、従来の `ACTION_BOND_STATE_CHANGED`、ACL disconnect、connection failure、app protocol error による bond loss detection を使い続ける。

## 対象条件

- Android16のBluetooth remote bond loss時。OEMごとに実装/送信が異なる。 確認したnative/RemoteDevices経路にtarget36 gateはない。BLUETOOTH_CONNECT、bond済み状態、Bluetooth flags、IOP例外とSettings flagは別条件。

確認したnative/RemoteDevices経路にtarget36 gateはない。BLUETOOTH_CONNECT、bond済み状態、Bluetooth flags、IOP例外とSettings flagは別条件。

## 検証と未確認

- 公式文書の対象SDKに関する表現と、確認したAOSP経路に対象SDKゲートがないことの関係には解釈を含む。通知・切断・ボンド保持の順序はOEMやBluetooth実装に依存し、AOSPと同一とは限らない。
- OEMのボンド削除・UI・モジュール配信状態と、flagged reason/count APIの製品SDK/flag状態は実機未確認。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/connectivity/adapting-to-varying-oem-implementations-bond-loss.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Adapting to varying OEM implementations](https://developer.android.com/about/versions/16/behavior-changes-16#bond-loss-oem-impletations)
- 主レポート: [ボンド喪失処理におけるOEM実装差への対応 調査レポート](../../../behavior-changes/target/connectivity/adapting-to-varying-oem-implementations-bond-loss.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
