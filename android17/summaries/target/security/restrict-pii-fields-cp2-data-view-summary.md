<a id="cp2-data-view-における-pii-fields-の制限---1ページ要約"></a>

# CP2データビューの個人識別情報（PII）フィールドの制限 - 1ページ要約

## 結論

Android 17 では、targetSdkVersion 37 以上のアプリに対し、CP2 の `ContactsContract.Data` data view から account PII columns が制限される、と公式文書は説明している。

ContactsProvider の projection map で、targetSdkVersion 37 以上の caller に対し `ACCOUNT_NAME` / `ACCOUNT_TYPE` / `ACCOUNT_TYPE_AND_DATA_SET` を除外する restricted projection が選択されることを確認した。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- `ContactsContract.Data` query projection を棚卸しする。
- account columns が必要な場合は `RAW_CONTACT_ID` で `RawContacts` から取得する。
- `getColumnIndex()` が `-1` になるケースを防ぐ。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ: 非該当。ContactsProvider gate は targetSdkVersion 37 以上で有効。
- targetSdkVersion 37 以上: 該当。Data view projection から account PII columns が制限される。
- その他の必須条件: `ContactsContract.Data` data view で `ACCOUNT_NAME` / `ACCOUNT_TYPE` / `ACCOUNT_TYPE_AND_DATA_SET` を読む。
- Compat Change ID: `437318646` (`RESTRICT_DATA_URI_COLUMNS`)
- Compat既定状態: `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`
- 信頼度: High

## 検証と未確認

- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/security/restrict-pii-fields-cp2-data-view.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/security/restrict-pii-fields-cp2-data-view.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/security/restrict-pii-fields-cp2-data-view.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
