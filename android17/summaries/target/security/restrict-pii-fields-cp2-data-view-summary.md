# CP2データビューの個人識別情報（PII）フィールドの制限：要約

## 結論

Android17/target37以上のCP2 Data viewではraw-contactのPII関連column参照が制限される。全連絡先PIIが消える変更とせず、許可projectionとRawContacts URI等の正式経路を分ける。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- Data queryのprojectionを棚卸しし、不要PII columnを削除する。
- 必要なraw-contact情報は正式URIと必要権限を使う。

## 対象条件

- restrictPiiDataUriColumns flag、calling UIDのtarget37 Compat、Data projection。
- READ_CONTACTSの有無とは別のPII projection gate。

RESTRICT_DATA_URI_COLUMNS437318646/@EnabledAfter(BAKLAVA)。isDataProjectionRestricted→sDataProjectionMapRestricted。

## 検証と未確認

- OEM/provider flag配布状態と実queryの観測は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/security/restrict-pii-fields-cp2-data-view.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Restrict PII fields in CP2 data view](https://developer.android.com/about/versions/17/behavior-changes-17#restrict-pii-fields-cp2-data-view)
- 主レポート: [CP2データビューの個人識別情報（PII）フィールドの制限](../../../behavior-changes/target/security/restrict-pii-fields-cp2-data-view.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。Compat定義とrestricted projection切替は維持。r2はProjectionMap builderに再構成されるがsRawContactColumnsRestrictedの許可columnとsDataProjectionMapRestrictedの役割は同じ。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
