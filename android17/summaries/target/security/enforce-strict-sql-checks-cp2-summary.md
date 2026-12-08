<a id="cp2-での-strict-sql-checks-の強制---1ページ要約"></a>

# CP2での厳格なSQL検証の強制 - 1ページ要約

## 結論

Android 17 では、targetSdkVersion 37 以上のアプリが `READ_CONTACTS` permission なしで CP2 `ContactsContract.Data` table を query する場合、strict SQL validation が強制される、と公式文書は説明している。

ContactsProvider の Data query path で、`READ_CONTACTS` なし、flag enabled、ChangeId enabled の caller に対し `SQLiteQueryBuilder#setStrictColumns(true)` と `setStrictGrammar(true)` が設定されることを確認した。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- `READ_CONTACTS` なしの `ContactsContract.Data` query を棚卸しする。
- projection / selection / sort order を provider が許容する column と grammar に絞る。
- Contact Picker Session URI では custom `selection` / `selectionArgs` を使わない。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ: 非該当。ContactsProvider gate は targetSdkVersion 37 以上で有効。
- targetSdkVersion 37 以上: 該当。`READ_CONTACTS` なしの Data query に strict columns / strict grammar が適用される。
- その他の必須条件: `READ_CONTACTS` なしで `ContactsContract.Data` table を query し、strict columns / strict grammar と互換性のない query を使う。
- Compat Change ID: `484953293` (`ENFORCE_STRICT_SQL_CHECKS`)
- Compat既定状態: `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`
- 信頼度: High

## 検証と未確認

- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/security/enforce-strict-sql-checks-cp2.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/security/enforce-strict-sql-checks-cp2.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/security/enforce-strict-sql-checks-cp2.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
