# CT のデフォルト有効化：要約

## 結論

Android17/target37以上ではplatform TLSのCTが既定で有効になる。NSCでuser CAまたは@raw trust anchorを指定した構成は明示CT設定がなければ既定検証が無効になるため、private CA/PKIがCT非対応というだけで一律に接続失敗とは扱わない。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- 公開CAのTLS chainとCT適合を確認する。
- NSCのsystem/user/@raw anchor、明示CT enabled/disabled、domain継承、debug-overridesを個別に確認する。

## 対象条件

- platform trust manager/NSCを使うTLS、target37以上、明示certificateTransparency設定とanchor source。
- 同じbuilderでは明示CT設定→local user/@resource disableCT→parent→defaultの順。親や子domainの設定は継承規則に従う。

Conscrypt NetworkSecurityConfig.DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY407952621/@EnabledAfter(BAKLAVA)。XmlConfigSource.parseCertificatesEntry、Builder.getCertificateTransparencyVerificationRequired。

## 検証と未確認

- 実TLS handshake・CT log/DNS/時刻・独自network SDKの信頼managerは未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/security/enable-ct-by-default.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Enable CT by default](https://developer.android.com/about/versions/17/behavior-changes-17#ct-default)
- 主レポート: [CT のデフォルト有効化](../../../behavior-changes/target/security/enable-ct-by-default.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。NSCがConscryptへ移管、certificateTransparencyDefaultEnabled flag撤去。user/@resource disableCT・明示設定優先はr2でも確認。TrustAnchor自体はdisableCTを持たず、CertificatesEntryRef/Builderでpolicyを決める。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
