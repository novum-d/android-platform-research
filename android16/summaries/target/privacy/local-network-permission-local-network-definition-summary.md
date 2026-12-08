<a id="local-network-permission---local-network-definition-summary"></a>

<a id="ローカルネットワーク権限---local-network-definition-summary"></a>

# ローカルネットワーク権限 - ローカルネットワークの定義 - 1ページ要約

## 結論

Local Network Definition は、Local Network Permission の対象になる address / interface の範囲を定義する項目である。Android 16 current stage では opt-in testing feature であり、Android 16 へ OS アップデートしただけ、または targetSdkVersion 36 にしただけで local network access が default 制限される evidence はない。

AOSP Android 16 r4 では、公式文書に列挙された IPv4 ranges、multicast、IPv4 broadcast が local network prefix として定義され、BPF `local_net_access_map` に interface index 付き longest-prefix rule として登録される。IPv6 は prefix length が 0 でない `LinkAddress` を local prefix として扱う。

- 主分類: `OPT_IN_ONLY`
- 信頼度: High

## 必要な対応

- LAN 宛先を prefix ごとに棚卸しする。
- RFC1918 だけでなく CGNAT、link-local、multicast、broadcast、IPv6 link-local / directly-connected、Thread / Matter 系を確認する。
- `RESTRICT_LOCAL_NETWORK` enabled / disabled と `NEARBY_WIFI_DEVICES` grant / deny / revoke を比較する。
- DNS port 53、Output Switcher、direct casting discovery を分けてテストする。
- Future local network runtime permission の deny / revoke に備えた UX と fallback を用意する。

## 対象条件

<a id="applicability-classification"></a>

### 適用条件分類

- 主分類: `OPT_IN_ONLY`
- 信頼度: High

理由:

- 公式文書は current stage を opt-in feature と明記している。
- Android 16 r4 AOSP の `RESTRICT_LOCAL_NETWORK` は Change ID `365139289L`。
- `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` で、targetSdkVersion 36 では default-enabled ではない。
- IPv4 / multicast / broadcast definition は強く確認できるが、WWAN / VPN exclusion、Thread 固有 path、multiple-subnets TBD、future permission enforcement は未確定要素が残る。

## 検証と未確認

- 当初調査では、携帯網・VPNの除外、broadcast対応interfaceの判定、Ethernet・Thread固有の経路は十分に確認できていない。IPv6の複数サブネットも当時の公式説明では未確定として記録されている。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/privacy/local-network-permission-local-network-definition.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/privacy/local-network-permission-local-network-definition.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/privacy/local-network-permission-local-network-definition.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 所有者の判断: 未判断
- 優先度: 未判断
- 深刻度: 未判断
- リリース可否: 未判断
- 顧客説明の優先度: 未判断
