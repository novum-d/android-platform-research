# RFCOMM における BluetoothSocket read() 挙動の一貫化 - 1ページ要約

## 結論

Android 17 / targetSdkVersion 37 では、RFCOMM-based `BluetoothSocket` の `InputStream.read()` が socket close / connection dropped 時に `-1` を返す。Bluetooth module の `BluetoothSocket.java` で ChangeId `383671392`、targetSdkVersion 37 gate、RFCOMM EOF handling を確認した。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- 必須対応: RFCOMM read loop で `read()` の戻り値 `-1` を EOF / disconnect として扱う。
- 対応候補: remote disconnect、local close、Bluetooth off、range out で loop 終了と再接続をテストする。
- 不要: RFCOMM `BluetoothSocket` を使わないアプリ、または `-1` handling 済みのアプリでは直接影響は限定的。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ: 非該当。AOSP gate は targetSdkVersion 37 以上で有効。
- targetSdkVersion 37 以上: 該当。`BluetoothSocket.read()` の EOF 戻り値が `-1` になる。
- その他の必須条件: RFCOMM-based `BluetoothSocket`、`InputStream.read()`、socket closed / connection dropped、read loop 実装。
- Compat Change ID: `383671392` (`MAKE_SOCKET_READ_BEHAVIOR_CONSISTENT`)
- Compat既定状態: `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.CINNAMON_BUN)`
- 信頼度: High

### 顧客影響

- `IOException` だけに依存する RFCOMM read loop は、切断時に終了しない可能性がある。
- printer、scanner、IoT、serial data transfer など Bluetooth Classic / RFCOMM 連携で read loop の終了条件確認が必要。

### 影響対象

- 対象アプリ: Bluetooth Classic / RFCOMM / SPP 相当の通信を行うアプリ。
- 対象機能: printer、scanner、IoT、embedded device、serial data transfer、Bluetooth peripheral 連携。
- 対象条件: targetSdkVersion 37、RFCOMM `BluetoothSocket`、read loop が `IOException` catch だけで終了する実装。

## 検証と未確認

- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/connectivity/consistent-bluetoothsocket-read-rfcomm.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/connectivity/consistent-bluetoothsocket-read-rfcomm.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/connectivity/consistent-bluetoothsocket-read-rfcomm.md#要約の補足記録)を参照する。

<a id="人間の判断欄"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
