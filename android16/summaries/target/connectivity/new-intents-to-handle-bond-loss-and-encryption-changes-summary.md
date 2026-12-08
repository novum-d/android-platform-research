<a id="new-intents-to-handle-bond-loss-and-encryption-changes---1ページ要約"></a>

# ボンド喪失・暗号化変更に対応する新しいIntent - 1ページ要約

## 結論

Android 16 では Bluetooth remote bond loss と link encryption change を通知する `ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` が public API として利用可能になる。AOSP では targetSdkVersion 36 gate は見つからず、Android 16 の Bluetooth stack / event / receiver 条件に依存する。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

## 必要な対応

- 必須対応候補: bonded Bluetooth device を扱う場合、`ACTION_KEY_MISSING` と `ACTION_ENCRYPTION_CHANGE` を評価する。
- 対応候補: new intent を primary signal として追加しつつ、受信できない OEM/device 向けに legacy fallback を残す。
- 不要: Bluetooth bonding / reconnect flow を持たないアプリ。

## 対象条件

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- OS アップデート / 全アプリ: Conditional。Android 16 Bluetooth stack 側に broadcast 実装があり、targetSdk gate は見つからない。ただし Bluetooth bonded device と該当 event handling があるアプリに限られる。
- targetSdkVersion 36 以上: 実行時 gate としては未確認。API 36 public constants を正式に使うための開発条件。
- その他の必須条件: bonded Bluetooth device、remote bond loss または encryption change、`BLUETOOTH_CONNECT`、receiver 登録、OEM 実装差。
- Compat Change ID: 該当なし
- Compat既定状態: 該当なし

### 顧客影響

- 影響あり: bonded Bluetooth device の reconnect、forget、re-pairing、encryption state handling を持つアプリ。
- 影響軽微またはなし: Bluetooth bonding を扱わないアプリ。
- 要確認: `ACTION_BOND_STATE_CHANGED` や disconnect event のみに依存して bond loss を推定しているアプリ。

### 影響対象

- Bluetooth bonded device を管理するアプリ
- paired peripheral と reconnect するアプリ
- `ACTION_BOND_STATE_CHANGED` のみに依存しているアプリ
- disconnect event で bond loss を推定しているアプリ
- device forgetting / re-pairing flow を持つアプリ
- encryption status / algorithm / key size を確認する必要があるアプリ
- OEM ごとの Bluetooth behavior 差に影響を受けるアプリ
- Companion Device Manager と組み合わせるアプリ

## 検証と未確認

- 公式の「Android 16対象アプリ」とする説明を実行時ゲートと同一視しない。対象SDK 35の受信可否やOEMごとの通知差は、原調査のAOSP解釈だけで実機確認済みとはしない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/connectivity/new-intents-to-handle-bond-loss-and-encryption-changes.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/connectivity/new-intents-to-handle-bond-loss-and-encryption-changes.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/connectivity/new-intents-to-handle-bond-loss-and-encryption-changes.md#要約の補足記録)を参照する。

<a id="人間の判断欄"></a>

### 所有者の判断

最終優先度:
- 未判断

判断:
- Human decision required

補足:
- Bluetooth bonded device を扱う顧客アプリで優先度を人間が判断する。
