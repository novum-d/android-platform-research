# Bluetoothのボンド喪失時の自動再ペアリング：要約

## 結論

Android 17では、ボンド喪失時にシステムが利用者の同意を伴う再ペアリングを開始する。アプリが先回りしてペアリング解除する設計は見直し、PAIRING_CONTEXT_REPAIRINGと遅延するACTION_KEY_MISSINGを区別する。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High

## 必要な対応

- 再ペアリングを待たずremoveBondする復旧処理とKEY_MISSING受信時の処理を確認する。
- 成功・拒否・失敗時の再接続、UI、broadcast順序を実機で確認する。

## 対象条件

- Android 17以上。targetSdkVersion 37は必須ではない。
- 保存済みボンドの喪失、対応する認証・暗号化失敗、再接続と利用者の同意が関係する。

BondStateMachine/RemoteDevices: SdkLevel.isAtLeastC()とisBondLost()。対象経路にtargetSdkVersion gateなし。

## 検証と未確認

- 周辺機器とOEMのUI・セキュリティレベル別の実機検証は未実施。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/connectivity/autonomous-repairing-bluetooth-bond-losses.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Autonomous re-pairing initiation for Bluetooth bond losses](https://developer.android.com/about/versions/17/behavior-changes-all#autonomous-repairing-initiation)
- 主レポート: [Bluetoothのボンド喪失時の自動再ペアリング](../../../behavior-changes/all/connectivity/autonomous-repairing-bluetooth-bond-losses.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。Utils.isAutonomousRepairingSupported()からSdkLevel.isAtLeastC()へ置換。RemoteDevices.keyMissingCallbackはbondLossCallbackへ変更。再ペアリング中のボンド一覧更新・broadcastを抑止し、全transport切断かつ未回復の場合にKEY_MISSINGを送る。native btif_dm.ccにpairing security downgrade拒否を確認。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
