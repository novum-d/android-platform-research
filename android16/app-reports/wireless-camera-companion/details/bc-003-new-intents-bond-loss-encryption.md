<a id="bc-003-new-intents-to-handle-bond-loss-and-encryption-changes"></a>

# BC-003: ボンド喪失・暗号化変更に対応する新しいIntent

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。

## 結論と対応

- remote bond loss / encryption change をより明示的に扱える。

この影響は既存調査の条件に基づく候補である。対象アプリの確認範囲と信頼度を以下で確認する。

- 主分類: 既存調査では `OS_UPDATE_ALL_APPS`。API 採用面では compile / target SDK 36 が関係する。
- 信頼度: Medium。OEM implementation variation が公式に示されているため。

## アプリ影響

想定される影響:
- remote bond loss / encryption change をより明示的に扱える。
- 既存の `ACTION_BOND_STATE_CHANGED` だけに依存すると Android 16 の retained bond path を見逃す可能性。
- OEM により broadcast 有無やタイミングが変わる可能性。

対応候補:
- `ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` を受けられる場合は取り込む。
- 受けられない場合の fallback として disconnect / auth failure / bond state を残す。
- `BLUETOOTH_CONNECT` permission と receiver registration を確認する。

## 対象アプリとの関係

関連するアプリ機能:
- Bluetooth reconnect state machine。
- ペアリング復旧 UI。
- BLE / GATT 暗号化状態に依存する制御チャネル。
- customer support / analytics。

アプリが該当する可能性:
- Conditional。Bluetooth bonded device を扱い、Android 16 の新 signal を取り込む場合に関係する。

## 適用条件分類

主分類:
- 既存調査では `OS_UPDATE_ALL_APPS`。API 採用面では compile / target SDK 36 が関係する。

OS update と targetSdkVersion:
- AOSP broadcast path に明確な targetSdkVersion 36 gate は見つかっていない。
- API 定数を通常参照するには Android 16 SDK / API 36 採用が現実的な前提。

信頼度:
- Medium。OEM implementation variation が公式に示されているため。

<a id="テスト観点"></a>

## 検証観点

- Android 16 / targetSdkVersion 35 / action string receiver。
- Android 16 / targetSdkVersion 36 / API 定数利用。
- remote bond loss。
- encryption disabled / enabled transition。
- OEM device 差。

## AOSP / 公式根拠

既存 Android16 調査で確認済み:
- `BluetoothDevice.ACTION_KEY_MISSING`
- `BluetoothDevice.ACTION_ENCRYPTION_CHANGE`
- `EXTRA_BOND_LOSS_REASON`
- encryption status / algorithm / key size extras
- `RemoteDevices.keyMissingCallback()`
- `RemoteDevices.encryptionChangeCallback()`
- Bluetooth ChangeIds に該当 compat gate は見つからない。

## 基本情報

Behavior Change 文書:
- URL: https://developer.android.com/about/versions/16/behavior-changes-16#new-intents-to-handle-bond-loss
- セクション: New intents to handle bond loss and encryption changes

既存調査:
- [android16/behavior-changes/target/connectivity/new-intents-to-handle-bond-loss-and-encryption-changes.md](../../../behavior-changes/target/connectivity/new-intents-to-handle-bond-loss-and-encryption-changes.md)
- [android16/summaries/target/connectivity/new-intents-to-handle-bond-loss-and-encryption-changes-summary.md](../../../summaries/target/connectivity/new-intents-to-handle-bond-loss-and-encryption-changes-summary.md)

<a id="human-decision"></a>

## 所有者の判断

- 最終優先度: TBD by human
- Release readiness impact: TBD by human
