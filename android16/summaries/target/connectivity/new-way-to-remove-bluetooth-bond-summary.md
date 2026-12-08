<a id="companiondevicemanager-による-bluetooth-bond-削除-api---1ページ要約"></a>

# CompanionDeviceManagerによるBluetoothボンド削除API - 1ページ要約

## 結論

Android 16 では、CDM association で管理している Bluetooth device に対して `CompanionDeviceManager.removeBond(associationId)` を呼び、bond 削除を要求できる。これは自動的な挙動変更ではなく、アプリが採用する新しい公開 API である。

API は非同期である。戻り値 `true` は削除完了ではなく開始要求を受け付けたことを示し、最終状態は `ACTION_BOND_STATE_CHANGED` で確認する。CDM association の削除と Bluetooth bond の削除は別操作として管理する。

- 主分類: `API_ADDITION_ONLY`
- 信頼度: Medium

## 必要な対応

- 既存 architecture の device repository / use case に API 呼び出しを組み込む。
- 戻り値の即時エラーと broadcast による完了結果を分ける。
- association 削除を同時に行うかは製品要件として別途判断する。
- Android 15 / 16 SDK artifact で API 公開差を確認し、minSdk / compileSdk の条件をコード側で表す。

## 対象条件

### 適用条件

- 主分類: `API_ADDITION_ONLY`
- OS update だけで既存アプリへ適用: No
- targetSdkVersion 36 の runtime gate: AOSP では確認できない
- 必須条件: CDM association、device MAC address、`BLUETOOTH_CONNECT`、明示的な API 呼び出し
- Compat Change ID: なし
- 信頼度: Medium

### 顧客影響

- CDM で Bluetooth 周辺機器を管理し、アプリ内に unpair 導線を持つ場合は採用候補。
- Bluetooth bond を扱わない、または system Settings に任せるアプリは対応不要。
- bond、connection、CDM association を一つの状態として扱う既存実装は状態遷移の整理が必要。

## 検証と未確認

- Android 15タグにflag付き定義があっても、一般向けSDKでの公開状態は確定しない。原調査ではSDKの実物による確認を追加事項としており、非同期処理の完了も戻り値だけでは判断しない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/connectivity/new-way-to-remove-bluetooth-bond.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/connectivity/new-way-to-remove-bluetooth-bond.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/connectivity/new-way-to-remove-bluetooth-bond.md#要約の補足記録)を参照する。

<a id="human-decision"></a>

### 所有者の判断

- 状態: Pending Human Decision
- 最終優先度と採用可否は repository owner が決定する。
