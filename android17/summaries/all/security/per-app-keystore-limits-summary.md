<a id="per-app-keystore-limits---1ページ要約"></a>

# アプリごとのKeystore利用上限 - 1ページ要約

## 結論

Android 17 では、Android Keystore が shared resource であることを踏まえ、app が所有できる key 数に per-app limit が導入される。non-system app targeting Android 17+ は 50,000 keys、all other apps は 200,000 keys、system apps は target API level に関係なく 200,000 keys と説明されている。

AOSP framework では `KeyStoreException.ERROR_TOO_MANY_KEYS` と response code mapping が追加されている。ただし keystore2 service 側の 50,000 / 200,000 enforcement 本体はこの checkout では未確認。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- 必須対応: Keystore key creation 箇所と app-owned key count を棚卸しし、limit 超過時の `KeyStoreException` handling を確認する。
- 対応候補: targetSdkVersion 37 以上では `ERROR_TOO_MANY_KEYS` を handling し、key lifecycle / cleanup / reuse を見直す。
- 不要: Android Keystore を使わない、または key count が十分少ないアプリでは直接影響は限定的。

## 対象条件

### 適用条件

- 主分類: OS_UPDATE_ALL_APPS
- OS アップデート / 全アプリ（OS update / all apps）: 該当。Android 17 で per-app key ownership limit が導入され、all other apps は 200,000 key limit と説明されている。
- targetSdkVersion 37 以上: non-system app では stricter 50,000 key limit と `ERROR_TOO_MANY_KEYS` numeric error code が関係する。
- その他の必須条件（Other required conditions）: Android Keystore keys を作成し、app-owned key count が limit に達する / 超えること。system / non-system app 判定も関係する。
- Compat Change ID: framework API 側では確認できず
- Compat既定状態: 未確認
- 信頼度: Medium

### 顧客影響

- 大量の Keystore key を作成するアプリで、新規 key creation が失敗する可能性がある。
- secure storage、wallet、credential、encrypted document、enterprise security、per-record encryption などで影響が出る可能性がある。

<a id="影響対象who-is-affected"></a>

### 影響対象

- 対象アプリ: Android Keystore keys を大量に作成するアプリ。
- 対象機能: secure storage、wallet、credential、encrypted document、enterprise security、per-record encryption。
- 対象条件: app-owned key count が 50,000 または 200,000 の limit に近い / 超える場合。

## 検証と未確認

- keystore2 service側の50,000 / 200,000鍵の個数制限、system app判定、targetSdkVersionゲートの実装本体は未確認。
- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/security/per-app-keystore-limits.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/security/per-app-keystore-limits.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/security/per-app-keystore-limits.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
