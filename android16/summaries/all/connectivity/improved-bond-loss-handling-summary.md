<a id="improved-bond-loss-handling---1ページ要約one-page-summary"></a>

<a id="improved-bond-loss-handling---1ページ要約"></a>

# ボンド喪失時の処理改善 - 1ページ要約

## 結論

Android 16 では、以前ペアリング済みの Bluetooth device が再接続時に認証できない場合、Bluetooth stack は bond loss として link を切断し、local bond information を保持する。公式文書では、system dialog でユーザーに bond loss を知らせ、re-pair へ誘導すると説明されている。

AOSP では、Android 15 の BR/EDR incoming pairing path が bonded device に対して `bta_dm_process_remove_device()` を呼び、その後 pairing request 処理へ進むことを確認した。Android 16 では `btm_sec_report_bond_loss()`、`ACTION_KEY_MISSING`、`EXTRA_BOND_LOSS_REASON`、key missing count、ACL / GATT disconnect reason の auth failure 変換を確認した。Settings には `BluetoothKeyMissingReceiver` / `BluetoothKeyMissingDialog` があり、初回 key missing 時に dialog / notification から device settings へ誘導する。`BondLossTest` は remote が bond を削除した後も対象 device が bonded devices list に残ることを検証している。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: High

## 必要な対応

- 必須確認: Android 16 で remote device 側 bond を削除 / factory reset した状態から再接続し、bond state、disconnect callback、system dialog、app UI を確認する。
- 対応候補: `BOND_NONE` だけに依存せず、`ACTION_KEY_MISSING`、auth failure、profile / GATT disconnect、user-driven re-pairing を扱う。
- 注意: targetSdkVersion 36 移行時は別項目として `ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` の target-only behavior も確認する。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- OS アップデート / 全アプリ（OS update / all apps）: Yes / Conditional。Android 16 上で bonded Bluetooth device の remote bond loss / authentication failure が起きる app に影響し得る。
- targetSdkVersion 36 以上: No。targetSdkVersion 36 は必要条件ではない。
- その他の必須条件（Other required conditions）: previously bonded Bluetooth device が再接続時に remote bond loss / key missing / authentication failure になること。
- Compat Change ID: 見つからない。
- Compat既定状態: N/A
- 信頼度: High。Android 15 の BR/EDR incoming pairing path では automatic remove + pairing continuation を確認し、Android 16 では non-encrypted bonded path が bond loss report / disconnect に変わることを確認した。Settings 側の `ACTION_KEY_MISSING` dialog / notification path も確認済み。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 影響あり: bonded Bluetooth device を扱い、remote bond loss 後の `BOND_NONE`、automatic bond removal、automatic re-pairing を前提にしているアプリ。
- 影響あり: authentication failure / GATT disconnect / profile disconnect を独自 retry や re-pair UI に接続しているアプリ。
- 影響軽微: Bluetooth bonded device を扱わないアプリ、または system-managed re-pairing UI と auth failure を graceful に扱えるアプリ。

<a id="影響対象who-is-affected"></a>

### 影響対象

- Bluetooth Classic device と接続するアプリ。
- BLE / GATT device と接続するアプリ。
- CompanionDeviceManager と Bluetooth device を併用するアプリ。
- wearable / earbuds / health device / IoT / camera / tracker / automotive accessory を扱うアプリ。
- `ACTION_BOND_STATE_CHANGED` / `BOND_NONE` に依存するアプリ。
- connection failure analytics / customer support logs を持つアプリ。

## 検証と未確認

- 当初調査でAndroid 15のボンド自動削除とペアリング継続を確認したのはBR/EDRの着信ペアリング経路であり、LE/GATTへ同じ処理を一般化しない。OEMの通知・Settings画面はAOSPと異なる可能性がある。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/connectivity/improved-bond-loss-handling.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/connectivity/improved-bond-loss-handling.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/connectivity/improved-bond-loss-handling.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

顧客説明優先度:
- TBD by human

リリース判定（Release readiness decision）:
- TBD by human
