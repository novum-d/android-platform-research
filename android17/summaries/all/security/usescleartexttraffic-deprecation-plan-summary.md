# usesCleartextTrafficの非推奨化計画：要約

## 結論

usesCleartextTrafficは将来releaseの廃止計画であり、Android17/target37で無条件にHTTPを禁止する変更ではない。r2ではtarget38以降のCompat gateを確認し、必要な平文許可をNetwork Security Configurationへ移行する準備として扱う。

- 主分類: UNKNOWN_NEEDS_MORE_EVIDENCE
- 信頼度: Medium

## 必要な対応

- HTTP endpointとmanifest依存を棚卸しし、許可domainをNSCに限定して明示する。
- minSdk<24は旧OS用manifest属性とAPI24以降のNSCを両立する。

## 対象条件

- manifest属性だけに依存し、明示Network Security Configurationがない経路。
- DEPRECATE_USES_CLEARTEXT_TRAFFICの既定条件はtarget>37。
- 制限分岐はAndroid17 r2にも存在する。target38条件をOS18専用のgateと解釈しない。将来条件のため、target37分類体系では暫定UNKNOWNとする。

Conscrypt ManifestConfigSource.DEPRECATE_USES_CLEARTEXT_TRAFFIC=415007211、@EnabledAfter(CINNAMON_BUN)。異UIDを評価する場合はuid指定Compat、例外時target>37 fallback。

## 検証と未確認

- 将来release最終仕様と各network libraryのpolicy反映は別途確認。UNKNOWNはfuture条件の分類上の暫定値。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/security/usescleartexttraffic-deprecation-plan.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [usesClearTraffic deprecation plan](https://developer.android.com/about/versions/17/behavior-changes-all#uses-clear-traffic-deprecation)
- 主レポート: [usesCleartextTrafficの非推奨化計画](../../../behavior-changes/all/security/usescleartexttraffic-deprecation-plan.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。実装はframeworks/baseからexternal/conscrypt nsc/srcへ移管。deprecate_uses_cleartext_traffic2 flag撤去、@EnabledAfterはBAKLAVAからCINNAMON_BUNへ。NSC指定時はmanifest default sourceとは別。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
