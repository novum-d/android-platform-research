# CP2での厳格なSQL検証の強制：要約

## 結論

Android17/target37以上ではREAD_CONTACTS相当の権限がない呼出元の対象Data URI queryにstrict columns/grammar検証が適用される。Contact Picker Sessionから転送されるqueryは別のstrict適用経路を持つ。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- 権限なしのqueryのprojection/selection/sort orderを正規column/grammarへ限定する。

## 対象条件

- 対象Data/ProfileData URIとlookup経路、呼出元権限、Compat。
- ManageContactsPermissionHelperによるMANAGE_CONTACTS等のfallbackを含めて権限判定する。

ENFORCE_STRICT_SQL_CHECKS484953293/@EnabledAfter(BAKLAVA)。canEnforceStrictSqlChecksForQueries→setStrictColumns/Grammar。

## 検証と未確認

- 実機provider query/exceptionは未実施。全URIをstrict適用と一般化しない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/security/enforce-strict-sql-checks-cp2.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Enforce strict SQL checks in CP2](https://developer.android.com/about/versions/17/behavior-changes-17#enforce-strict-sql-checks)
- 主レポート: [CP2での厳格なSQL検証の強制](../../../behavior-changes/target/security/enforce-strict-sql-checks-cp2.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。ChangeIds定義は維持。r2の権限確認はManageContactsPermissionHelper fallbackを使う。Session転送はOR条件なのでREAD_CONTACTS/target37だけで全strict経路を説明しない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
