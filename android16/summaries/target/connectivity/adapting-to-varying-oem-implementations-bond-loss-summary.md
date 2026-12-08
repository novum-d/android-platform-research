<a id="adapting-to-varying-oem-implementations---1ページ要約"></a>

# ボンド喪失処理におけるOEM実装差への対応 - 1ページ要約

## 結論

この項目は、新 intent の追加そのものではなく、`ACTION_KEY_MISSING` が届く端末と届かない端末の両方に対応する必要がある点を扱う。AOSP path では `ACTION_KEY_MISSING` 後に ACL link が切断され bond information は保持されるが、OEM により broadcast されない場合は Android 15 と同様の fallback が必要。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

## 必要な対応

- 必須対応候補: bonded Bluetooth device を扱う場合、`ACTION_KEY_MISSING` あり / なしの両方を state machine に入れる。
- 対応候補: `ACTION_ENCRYPTION_CHANGE` の successful encryption を bond restored signal として扱う。
- 不要: Bluetooth bonding / reconnect flow を持たないアプリ。

## 対象条件

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- OS アップデート / 全アプリ: Conditional。Android 16 Bluetooth stack 側に `ACTION_KEY_MISSING` path があるが、Bluetooth bonded device と該当 event handling があるアプリに限られる。
- targetSdkVersion 36 以上: runtime gate としては未確認。API 36 public constants を正式利用するための開発条件。
- その他の必須条件: bonded Bluetooth device、remote bond loss、receiver / permission、OEM が `ACTION_KEY_MISSING` を broadcast するかどうか。
- Compat Change ID: 該当なし
- Compat既定状態: 該当なし

### 顧客影響

- 影響あり: bonded Bluetooth device の reconnect / re-pairing / forget flow を持つアプリ。
- 要確認: `ACTION_BOND_STATE_CHANGED`、ACL disconnect、connection failure のみに依存しているアプリ。
- 影響なし: Bluetooth bonding を扱わないアプリ。

### 影響対象

- bonded Bluetooth device を扱うアプリ
- BLE / Classic Bluetooth peripheral と reconnect するアプリ
- `ACTION_BOND_STATE_CHANGED` のみに依存するアプリ
- `ACTION_ACL_CONNECTED` / `ACTION_ACL_DISCONNECTED` に依存するアプリ
- `ACTION_KEY_MISSING` / `ACTION_ENCRYPTION_CHANGE` を使うアプリ
- remote bond loss を user guidance / re-pairing flow に反映するアプリ
- OEM device 差を吸収する必要がある Bluetooth アプリ

## 検証と未確認

- 公式文書の対象SDKに関する表現と、確認したAOSP経路に対象SDKゲートがないことの関係には解釈を含む。通知・切断・ボンド保持の順序はOEMやBluetooth実装に依存し、AOSPと同一とは限らない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/connectivity/adapting-to-varying-oem-implementations-bond-loss.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/connectivity/adapting-to-varying-oem-implementations-bond-loss.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/connectivity/adapting-to-varying-oem-implementations-bond-loss.md#要約の補足記録)を参照する。

<a id="人間の判断欄"></a>

### 所有者の判断

最終優先度:
- 未判断

判断:
- Human decision required

補足:
- 複数 OEM / chipset の検証要否と顧客説明の優先度は人間が判断する。
