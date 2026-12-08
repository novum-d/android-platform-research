<a id="local-network-permission---impact-summary"></a>

<a id="ローカルネットワーク権限---impact-summary"></a>

# ローカルネットワーク権限 - 影響 - 1ページ要約

## 結論

Local Network Permission の Impact は、Android 16 current stage では opt-in testing impact として扱う。Android 16 / targetSdkVersion 36 だけで local network access が default で制限される evidence はない。

影響が出る current 条件は、25Q2 以降相当 build で `RESTRICT_LOCAL_NETWORK` を app に enable し、`NEARBY_WIFI_DEVICES` が grant されておらず、その app UID が local network traffic を行う場合である。AOSP では BPF packet path が UID / local address / protocol / port を見て drop するため、native / managed sockets、OkHttp、Cronet、WebView など API layer を横断して影響し得る。

- 主分類: `OPT_IN_ONLY`
- 信頼度: High

## 必要な対応

- LAN access 箇所を棚卸しする。

- mDNS / SSDP / NSD / `.local` / LAN IP / UDP multicast / broadcast / TCP server / WebView LAN access を確認する。

- Android 16 25Q2 Beta 3 以降相当 build で `RESTRICT_LOCAL_NETWORK` を enable してテストする。

追加の対応は[主レポートの補足記録](../../../behavior-changes/target/privacy/local-network-permission-impact.md#要約の補足記録)を参照する。

## 対象条件

<a id="applicability-classification"></a>

### 適用条件分類

- 主分類: `OPT_IN_ONLY`
- 信頼度: High

理由:

- 公式文書は current stage を opt-in feature と明記している。
- Android 16 r4 AOSP の `RESTRICT_LOCAL_NETWORK` は Change ID `365139289L`。
- `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` で、targetSdkVersion 36 では default-enabled ではない。
- Future enforcement の infrastructure は確認できるが、final release / permission UX / target gate は未確定。

## 検証と未確認

- 当初調査で将来の適用SDK・権限UI・NsdManagerの経路は未確定、WebViewの継承経路とOutput Switcher全体も追加確認としている。これらは調査時点の計画・推定であり、Android 16の確認済み動作と分ける。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/privacy/local-network-permission-impact.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/privacy/local-network-permission-impact.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/privacy/local-network-permission-impact.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 所有者の判断: 未判断
- 優先度: 未判断
- 深刻度: 未判断
- リリース可否: 未判断
- 顧客説明の優先度: 未判断
