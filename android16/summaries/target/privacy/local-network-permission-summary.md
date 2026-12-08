<a id="local-network-permission-summary"></a>

<a id="ローカルネットワーク権限-summary"></a>

# ローカルネットワーク権限 - 1ページ要約

## 結論

Android 16 の Local Network Permission は、現時点では default-on の targetSdkVersion 36 behavior change ではなく、`RESTRICT_LOCAL_NETWORK` compat flag による opt-in testing behavior として扱うのが妥当である。

Android 16 AOSP には `ACCESS_LOCAL_NETWORK` permission / AppOp / BPF maps / packet drop path が追加されており、将来の runtime permission enforcement の基盤は存在する。ただし Android 16 current opt-in guidance では、`NEARBY_WIFI_DEVICES` grant で local network access を restore する。

- 主分類: `OPT_IN_ONLY`
- 信頼度: High

## 必要な対応

- LAN access 箇所を棚卸しする。

- mDNS / SSDP / NSD / `.local` / LAN IP / UDP multicast / broadcast / TCP server / WebView LAN access を確認する。

- Android 16 25Q2 Beta 3 以降 build で `RESTRICT_LOCAL_NETWORK` を enable してテストする。

追加の対応は[主レポートの補足記録](../../../behavior-changes/target/privacy/local-network-permission.md#要約の補足記録)を参照する。

## 対象条件

<a id="applicability-classification"></a>

### 適用条件分類

- 主分類: `OPT_IN_ONLY`
- 信頼度: High

理由:

- `RESTRICT_LOCAL_NETWORK` は Android 16 tag で Change ID `365139289L` として存在し、`@EnabledAfter(targetSdkVersion = 36)` が付く。
- targetSdkVersion 36 は default-enable 条件ではない。
- current stage は opt-in feature で、future enforcement は別 release として公式文書に記載されている。
- `OPT_IN_ONLY` は current opt-in testing behavior を表す分類である。

## 検証と未確認

- 将来の対象SDK・権限と、NsdManager・WebViewへの適用方法は、原調査ではコメントや計画からの推論を含む。Android 16の検証条件を説明する記録として扱い、後続リリースの確定動作へ読み替えない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/privacy/local-network-permission.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/privacy/local-network-permission.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/privacy/local-network-permission.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 所有者の判断: 未判断
- 優先度: 未判断
- 深刻度: 未判断
- リリース可否: 未判断
- 顧客説明の優先度: 未判断
