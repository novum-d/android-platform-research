# ボンド喪失時の処理改善 調査レポート：要約

## 結論

再接続で認証できない既存Bluetoothボンドはリンクを切断し、ローカルのボンド情報を保持してシステムが再ペアリングを案内する。 条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High

## 必要な対応

- remote bond loss を `BOND_NONE` だけで検出しない。`ACTION_KEY_MISSING`、authentication failure、GATT disconnect status、profile disconnect、connection retry failure を組み合わせて扱う。
- Android 16 では system dialog が表示され得るため、app 独自 re-pair UI を即時表示して二重 dialog にしない。
- retry loop は aggressive にしない。key missing / auth failure 後は backoff し、ユーザーに remote device の状態確認と re-pair を促す。

## 対象条件

- Android16上の再接続時のremote bond loss。target36専用ではない。 確認したnative/RemoteDevices経路にtarget36 gateはない。BLUETOOTH_CONNECT、bond済み状態、Bluetooth flags、IOP例外とSettings flagは別条件。

確認したnative/RemoteDevices経路にtarget36 gateはない。BLUETOOTH_CONNECT、bond済み状態、Bluetooth flags、IOP例外とSettings flagは別条件。

## 検証と未確認

- 当初調査でAndroid 15のボンド自動削除とペアリング継続を確認したのはBR/EDRの着信ペアリング経路であり、LE/GATTへ同じ処理を一般化しない。OEMの通知・Settings画面はAOSPと異なる可能性がある。
- OEMのボンド削除・UI・モジュール配信状態と、flagged reason/count APIの製品SDK/flag状態は実機未確認。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/connectivity/improved-bond-loss-handling.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Improved bond loss handling](https://developer.android.com/about/versions/16/behavior-changes-all#improved-bond-loss-handling)
- 主レポート: [ボンド喪失時の処理改善 調査レポート](../../../behavior-changes/all/connectivity/improved-bond-loss-handling.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
