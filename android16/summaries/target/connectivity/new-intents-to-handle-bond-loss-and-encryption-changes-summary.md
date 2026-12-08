# ボンド喪失・暗号化変更に対応する新しいIntent 調査レポート：要約

## 結論

ACTION_KEY_MISSINGとACTION_ENCRYPTION_CHANGEを使い、remote bond lossと暗号化変化を把握できる。 条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- Android 16 / API 36 対応時に `ACTION_KEY_MISSING` receiver を追加し、remote bond loss の primary signal として扱う。
- `ACTION_ENCRYPTION_CHANGE` receiver を追加し、`EXTRA_ENCRYPTION_STATUS`、`EXTRA_ENCRYPTION_ENABLED`、`EXTRA_KEY_SIZE`、`EXTRA_ENCRYPTION_ALGORITHM` を記録・判定する。
- `ACTION_KEY_MISSING` を受け取った後の自動 reconnect は慎重に扱い、remote device 側で bond が消えている可能性をユーザーに案内する。

## 対象条件

- Android16で対象Bluetoothイベントを受信。公式はAndroid16対象（targetSdkVersion 36以上）のアプリ向けに案内。 確認したnative/RemoteDevices経路にtarget36 gateはない。BLUETOOTH_CONNECT、bond済み状態、Bluetooth flags、IOP例外とSettings flagは別条件。

確認したnative/RemoteDevices経路にtarget36 gateはない。BLUETOOTH_CONNECT、bond済み状態、Bluetooth flags、IOP例外とSettings flagは別条件。

## 検証と未確認

- 公式の「Android 16対象アプリ」とする説明を実行時ゲートと同一視しない。対象SDK 35の受信可否やOEMごとの通知差は、原調査のAOSP解釈だけで実機確認済みとはしない。
- OEMのボンド削除・UI・モジュール配信状態と、flagged reason/count APIの製品SDK/flag状態は実機未確認。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/connectivity/new-intents-to-handle-bond-loss-and-encryption-changes.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [New intents to handle bond loss and encryption changes](https://developer.android.com/about/versions/16/behavior-changes-16#new-intents-to-handle-bond-loss)
- 主レポート: [ボンド喪失・暗号化変更に対応する新しいIntent 調査レポート](../../../behavior-changes/target/connectivity/new-intents-to-handle-bond-loss-and-encryption-changes.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
