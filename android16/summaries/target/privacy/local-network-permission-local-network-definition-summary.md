# ローカルネットワーク権限 - ローカルネットワークの定義：要約

## 結論

Android 16のローカルネットワーク保護は明示的にcompatを有効化する検証段階であり、OS更新やtargetSdkVersion 36への変更だけでは適用されない。AOSP r4のRESTRICT_LOCAL_NETWORK=365139289は@Disabledで、既存の@EnabledAfter(targetSdkVersion = 36)という説明を訂正する。

- 主分類: OPT_IN_ONLY
- 信頼度: High

## 必要な対応

- LAN / local network 宛先を prefix ごとに棚卸しする。
- IPv4 private address だけでなく、CGNAT、link-local、multicast、broadcast、IPv6 link-local、directly-connected IPv6 prefix、Thread / Matter 系の stub network を確認する。
- `RESTRICT_LOCAL_NETWORK` を enable した Android 16 25Q2 以降相当 build で、`NEARBY_WIFI_DEVICES` granted / denied / revoked の差を確認する。

## 対象条件

- Android16 LNP opt-inで通信制限を有効にした場合の宛先分類。 365139289 RESTRICT_LOCAL_NETWORKは@Disabled。target35/36どちらもSDK更新だけでは有効化されない。25Q2+明示compat enable+reboot+NEARBY_WIFI_DEVICES未許可時にUID block mapへ追加。
- Android16のopt-in試験はアプリ自身の通信が対象。NsdManager等のアプリ外プロセス経由の操作は、このopt-in制限の影響を受けないという公式の範囲を維持する。

365139289 RESTRICT_LOCAL_NETWORKは@Disabled。target35/36どちらもSDK更新だけでは有効化されない。25Q2+明示compat enable+reboot+NEARBY_WIFI_DEVICES未許可時にUID block mapへ追加。

## 検証と未確認

- 当初調査では、携帯網・VPNの除外、broadcast対応interfaceの判定、Ethernet・Thread固有の経路は十分に確認できていない。IPv6の複数サブネットも当時の公式説明では未確定として記録されている。
- EPERM/ECONNABORTEDは公式例で、packet dropから個別API例外まで実測していない。IPv6 Thread/multiple subnet最終意味・製品flag/OEM状態とsystem picker連携は別確認。将来target37の実装はAndroid17の別調査で確認する。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/privacy/local-network-permission-local-network-definition.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Local Network Definition](https://developer.android.com/about/versions/16/behavior-changes-16#local-network-definition)
- 主レポート: [ローカルネットワーク権限 - ローカルネットワークの定義](../../../behavior-changes/target/privacy/local-network-permission-local-network-definition.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。機能追加だが既定状態の既存説明を訂正。r36には365139289定義がなくr4へ@Disabledとして追加される。@EnabledAfter(36)はNETWORK_BLOCKED_WITHOUT_INTERNET_PERMISSION=333340911のannotationを誤帰属していた。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
