<a id="local-network-permission---release-plan-summary"></a>

<a id="ローカルネットワーク権限---release-plan-summary"></a>

# ローカルネットワーク権限 - リリース計画 - 1ページ要約

## 結論

Local Network Permission の Release plan は、Android 16 / targetSdkVersion 36 で即時 default enforcement される変更ではなく、25Q2 opt-in testing と later Android release enforcement への移行計画として扱う。

Android 16 r4 AOSP には `RESTRICT_LOCAL_NETWORK` compat change、25Q2 BPF enforcement infrastructure、future `ACCESS_LOCAL_NETWORK` permission / AppOp が存在する。ただし `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` であり、targetSdkVersion 36 では default-enabled ではない。current stage で影響するのは `RESTRICT_LOCAL_NETWORK` を明示的に enable した app である。

- 主分類: `OPT_IN_ONLY`
- 信頼度: High

## 必要な対応

- implicit LAN access を棚卸しする。

- mDNS / SSDP / NSD / `.local` / LAN IP / UDP multicast / broadcast / TCP server / WebView LAN access を確認する。

- Android 16 25Q2 Beta 3 以降相当 build で `RESTRICT_LOCAL_NETWORK` を enable してテストする。

追加の対応は[主レポートの補足記録](../../../behavior-changes/target/privacy/local-network-permission-release-plan.md#要約の補足記録)を参照する。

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
- `OPT_IN_ONLY`はcurrent opt-in testingとfuture enforcement planのうち、現時点で実際に影響を発生させるopt-in条件を表す分類である。

## 検証と未確認

- 将来の最終適用SDK、権限グループ・確認UI・取消し動作、NsdManager等の経路は原調査時点の未確定事項である。Android 16の明示的有効化による検証と、将来計画に関する推定を分ける。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/privacy/local-network-permission-release-plan.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/privacy/local-network-permission-release-plan.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/privacy/local-network-permission-release-plan.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 所有者の判断: 未判断
- 優先度: 未判断
- 深刻度: 未判断
- リリース可否: 未判断
- 顧客説明の優先度: 未判断
