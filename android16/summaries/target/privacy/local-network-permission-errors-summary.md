<a id="local-network-permission---errors-summary"></a>

<a id="ローカルネットワーク権限---errors-summary"></a>

# ローカルネットワーク権限 - エラー - 1ページ要約

## 結論

Android 16 の Local Network Permission / Errors は、Local Network Protection によって LAN 宛て socket operation が失敗した場合の error surface を扱う。公式文書は、restriction による error が local network address への `send` / send variant を呼んだ calling socket に返り、例として `sendto failed: EPERM (Operation not permitted)` と `sendto failed: ECONNABORTED (Operation not permitted)` を示している。

- 主分類: `OPT_IN_ONLY`
- 信頼度: High

## 必要な対応

- ローカルネットワーク通信の失敗を処理する箇所を棚卸しし、権限拒否・取消し時のエラー表示と再試行・代替処理を確認する。

個別の対応候補は[主レポート](../../../behavior-changes/target/privacy/local-network-permission-errors.md#対応と検証)を参照する。

## 対象条件

<a id="classification"></a>

### 適用分類

主分類: `OPT_IN_ONLY`

理由: r4 AOSP では `RESTRICT_LOCAL_NETWORK = 365139289` が `@EnabledAfter(targetSdkVersion = 36)` で定義されており、targetSdkVersion 36 では default enabled ではない。current stage は 25Q2+ build で AppCompat flag を明示 enable する opt-in testing behavior として扱うのが妥当である。BPF drop path は確認できたが、`EPERM` / `ECONNABORTED` の完全な syscall-to-Java exception mapping は未確認。

信頼度: High

## 検証と未確認

- 当初調査では、パケット破棄からerrnoに至る全経路と、Java・OkHttp・Cronet・WebViewで表面化する正確な例外・メッセージは未確認としている。BPFの遮断根拠だけで、アプリに必ず同じエラーが返るとは断定しない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/privacy/local-network-permission-errors.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/privacy/local-network-permission-errors.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/privacy/local-network-permission-errors.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 最終優先度: TBD by human
- Final severity: TBD by human
- Release readiness decision: TBD by human
- 顧客説明の優先度: TBD by human
