<a id="local-network-permission---developer-guidance-opt-in-summary"></a>

<a id="ローカルネットワーク権限---developer-guidance-opt-in-summary"></a>

# ローカルネットワーク権限 - 明示的有効化の開発者向け手順 - 1ページ要約

## 結論

Developer Guidance (Opt-in) は、Android 16 current stage で Local Network Permission の将来 enforcement に備えるための testing workflow である。Android 16 / targetSdkVersion 36 だけで local network restriction が default で有効になるわけではない。

Current testing impact は、25Q2 以降相当 build で app を install し、`adb shell am compat enable RESTRICT_LOCAL_NETWORK <package>` を実行し、reboot した後、`NEARBY_WIFI_DEVICES` が未許可の app が local network traffic を行う場合に発生し得る。Current restore access は `NEARBY_WIFI_DEVICES` grant で行われる。

- 主分類: `OPT_IN_ONLY`
- 信頼度: High

## 必要な対応

- 公式手順どおり、app install、compat flag enable、reboot の順で testing する。
- `NEARBY_WIFI_DEVICES` declared / granted / denied / revoked の差を確認する。
- Compat flag disable 後の挙動は reboot / app reinstall / permission change と組み合わせて確認する。
- LAN dependency を mDNS / SSDP / NSD / `.local` / LAN IP / UDP multicast / broadcast / TCP server / WebView LAN access で棚卸しする。
- Future `ACCESS_LOCAL_NETWORK` または new Nearby devices permission の denied / revoked UX に備える。

## 対象条件

<a id="applicability-classification"></a>

### 適用条件分類

- 主分類: `OPT_IN_ONLY`
- 信頼度: High

理由:

- 公式文書は current opt-in testing 手順を説明している。
- Android 16 r4 AOSP の `RESTRICT_LOCAL_NETWORK` は Change ID `365139289L`。
- `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` で、targetSdkVersion 36 では default-enabled ではない。
- Future enforcement の `ACCESS_LOCAL_NETWORK` infrastructure はあるが、final release / permission UX / target gate は未確定。

## 検証と未確認

- 当初調査では、互換性フラグを無効化した後の遮断マップ更新の即時性は実機確認事項としている。将来の権限・NsdManager・Output Switcherの経路は、当時の計画と未確認事項であり、後続版の結果と混ぜない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/privacy/local-network-permission-developer-guidance-opt-in.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/privacy/local-network-permission-developer-guidance-opt-in.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/privacy/local-network-permission-developer-guidance-opt-in.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 所有者の判断: 未判断
- 優先度: 未判断
- 深刻度: 未判断
- リリース可否: 未判断
- 顧客説明の優先度: 未判断
