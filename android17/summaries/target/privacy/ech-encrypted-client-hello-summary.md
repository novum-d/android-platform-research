# ECH (Encrypted Client Hello) の有効化：要約

## 結論

Android17/target37以上では、ECH対応network libraryがNSC方針を利用すると、サーバーが対応する場合にECHを交渉し、交渉できない場合はGREASEを用いる。library自体がECH非対応なら、NSCだけでECH/GREASEが追加されるとは扱わない。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- network library/server/DNS・enterprise inspectionを棚卸しする。
- 必要ならdomainEncryption modeを明示し、enabledとrequiredの失敗条件を分けて試験する。

## 対象条件

- platform NSC policyを参照するnetwork library、server/DNS対応、domainごとの設定。
- 419020719のtarget37 gate。NSC明示設定で変更可能。
- r2の既定modeはENABLED。requiredの明示指定はGREASE/通常fallbackと区別し、利用libraryとDNS/ECH対応を確認する。

Conscrypt NetworkSecurityConfig.ENABLE_DEFAULT_ENCRYPTED_CLIENT_HELLO419020719、@EnabledAfter(BAKLAVA)。defaultDomainEncryptionMode→ENABLED。

## 検証と未確認

- 外部network SDKへのpolicy適用と実際のECH negotiationは未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/privacy/ech-encrypted-client-hello.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [ECH (Encrypted Client Hello) enabled](https://developer.android.com/about/versions/17/behavior-changes-17#ech-by-default)
- 主レポート: [ECH (Encrypted Client Hello) の有効化](../../../behavior-changes/target/privacy/ech-encrypted-client-hello.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。NSCがConscryptへ移管。encryptedClientHelloConfiguration feature gate撤去、OPPORTUNISTICからENABLEDへ既定値変更。required modeとopportunistic deprecated互換が追加。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
