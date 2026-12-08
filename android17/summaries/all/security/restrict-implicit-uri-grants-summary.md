# 暗黙的なURIアクセス権付与の制限：要約

## 結論

Android 17の項目は、Android 18以降の暗黙URI grant廃止に向けた検出・移行準備である。r2ではtarget38以降を既定対象にするCompat gateを確認し、target37で即時に自動grantが停止するとは扱わない。

- 主分類: UNKNOWN_NEEDS_MORE_EVIDENCE
- 信頼度: Medium

## 必要な対応

- read/write grant flagを用途に合わせ明示する。
- Android17のStrictModeで暗黙grant依存を検出し、将来移行用のテストを用意する。

## 対象条件

- ACTION_SEND/ACTION_SEND_MULTIPLE/ACTION_IMAGE_CAPTURE等でURI grant flagが欠ける操作。
- r2の制限実行条件はfeature flag AND RESTRICT_IMPLICIT_URI_GRANTSで、既定gateはtarget>37。
- 制限分岐はAndroid17 r2にも存在する。target38条件をOS18専用のgateと解釈しない。将来条件のため、target37分類体系では暫定UNKNOWNとする。

Intent.RESTRICT_IMPLICIT_URI_GRANTS=295238578L、@EnabledAfter(CINNAMON_BUN)。StrictMode検出とgrant停止を分離。

## 検証と未確認

- 将来Android18の最終出荷挙動は未検証。UNKNOWNは分類体系にfuture38準備の値がないための暫定値で、future gate自体が不明という意味ではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/security/restrict-implicit-uri-grants.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Restrict implicit URI grants](https://developer.android.com/about/versions/17/behavior-changes-all#restrict-implicit-uri-grants)
- 主レポート: [暗黙的なURIアクセス権付与の制限](../../../behavior-changes/all/security/restrict-implicit-uri-grants.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。r1のflagのみの制限経路から、r2はisImplicitUriGrantRestrictedForSend()/SendMultipleOrImageCapture()内にCompat AND条件を追加。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
