<a id="usescleartexttraffic-の-deprecation-plan---1ページ要約"></a>

# usesCleartextTrafficの非推奨化計画 - 1ページ要約

## 結論

Android 17 の文書は、将来 release で `usesCleartextTraffic` element を deprecate する計画を示している。Android 17 AOSP では `usesCleartextTraffic` attribute が `@Deprecated` / flagged API になり、Network Security Config 側に compat ChangeId `415007211` が追加された。

実装上は `deprecate_uses_cleartext_traffic2` feature flag と compat change が両方有効な場合、Network Security Config 未指定アプリの manifest `usesCleartextTraffic` は false に上書きされる。`usesCleartextTraffic` だけに依存せず、Network Security Configuration へ移行する必要がある。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: Medium

## 必要な対応

- 必須対応: `usesCleartextTraffic` と HTTP endpoint を棚卸しし、`minSdkVersion` を確認する。
- 対応候補: Network Security Configuration を導入し、必要 domain のみ `cleartextTrafficPermitted="true"` にする。
- 不要: HTTP cleartext connection を使わないアプリ、HTTPS 化済みのアプリでは直接影響は限定的。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ（OS update / all apps）: 無条件の即時 runtime change ではない。公式文書は future release の deprecation plan と説明。
- targetSdkVersion 37 以上: 意図としては該当候補。AOSP の feature flag description は targetSdk C+ で `usesCleartextTraffic` を無視すると説明する。
- その他の必須条件（Other required conditions）: feature flag と compat change が有効、Network Security Config 未指定、`usesCleartextTraffic` に依存、cleartext HTTP が必要。
- Compat Change ID: `415007211` (`DEPRECATE_USES_CLEARTEXT_TRAFFIC`)
- Compat既定状態: source annotation は `@Disabled`。targetSdk 37 default-enabled evidence は追加確認が必要。
- 信頼度: Medium

### 顧客影響

- legacy HTTP endpoint への接続が、targetSdkVersion 37 以上で失敗する可能性がある。
- 閉域網、IoT、gateway、partner integration など HTTPS 化が完了していない通信で影響が出る可能性がある。
- Network Security Configuration に必要 domain を明示していれば影響を避けられる想定。

<a id="影響対象who-is-affected"></a>

### 影響対象

- 対象アプリ: HTTP cleartext connection が必要なアプリ、`usesCleartextTraffic` に依存しているアプリ。
- 対象機能: legacy HTTP API、閉域網 endpoint、IoT / gateway / partner integration。
- 対象条件: Network Security Configuration 未導入、または domain-scoped cleartext policy が未整理。

## 検証と未確認

- ChangeIdは`@Disabled`で、targetSdkVersion 37以上での既定有効化はannotationだけでは確認できない。Android 17での即時制限ではなく、将来の非推奨化計画として扱う。
- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/security/usescleartexttraffic-deprecation-plan.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/security/usescleartexttraffic-deprecation-plan.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/security/usescleartexttraffic-deprecation-plan.md#要約の補足記録)を参照する。

<a id="人間の判断欄"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
