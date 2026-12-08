# RFCOMM における BluetoothSocket read() 挙動の一貫化：要約

## 結論

Android17/target37以上ではRFCOMM readがEOFを検出した時に-1を返す。r2では既にCLOSEDのsocketへのreadはIOExceptionになるため、戻り値-1とIOExceptionの両方でread loopを終了する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- -1とIOExceptionのどちらでもloopを終了し、finallyでcloseする。
- remote EOF・local close・切断・再readを分けて確認する。

## 対象条件

- RFCOMM BluetoothSocketのInputStream.read、Android C以上、Compat enabled。
- 最初のEOF検出とclosed後の再read/local closeを区別する。

MAKE_SOCKET_READ_BEHAVIOR_CONSISTENT=383671392、@EnabledSince(CINNAMON_BUN)、SdkLevel.isAtLeastC()。

## 検証と未確認

- 実機/RFCOMM周辺機器でのsocket切断テスト未実施。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/connectivity/consistent-bluetoothsocket-read-rfcomm.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Consistent BluetoothSocket read() behavior for RFCOMM](https://developer.android.com/about/versions/17/behavior-changes-17#bluetooth-rfcomm-socket-change)
- 主レポート: [RFCOMM における BluetoothSocket read() 挙動の一貫化](../../../behavior-changes/target/connectivity/consistent-bluetoothsocket-read-rfcomm.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。makeSocketReadBehaviorConsistent flag条件を撤去。read前のmSocketState==CLOSED時IOExceptionを追加。EOFで-1後にCLOSEDを設定するため再readも例外となりうる。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
