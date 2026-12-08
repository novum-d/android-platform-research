<a id="safer-intents---one-page-summary"></a>

<a id="intentの安全性強化---one-page-summary"></a>

# Intentの安全性強化 - 1ページ要約

## 結論

Android 16 の Safer Intents は、receiving app が manifest で opt-in することで、cross-app incoming intents をより厳格に検証する security feature。`android:intentMatchingFlags="enforceIntentFilter"` を指定した component では、explicit intent が target component の intent filter と一致する必要があり、action が null の intent は原則 match しない。

Android 16 初期時点では opt-in 方式のため、既存アプリ破壊リスクは限定される。ただし公式文書は、将来 release で strict intent resolution を default にする roadmap を示している。

- 信頼度: High

## 必要な対応

- exported components と外部 app から届く intents を棚卸しする。
- opt-in 前に partner integration と blocked intent log を検証する。
- 互換性が必要な component は `android:intentMatchingFlags="none"` で除外する。
- null action を許容する必要がある場合だけ `allowNullAction` を使う。
- 将来 default enforcement に備え、送信側 intent が受信側 filter と一致するよう修正する。

## 対象条件

<a id="applicability"></a>

### 適用条件

- 適用分類: `OPT_IN_ONLY`
- Practical conditions:
  - Android 16 以上
  - `enable_intent_matching_flags` feature flag が有効
  - receiving app / component が `android:intentMatchingFlags` で `enforceIntentFilter` に opt-in
  - cross-app intent resolution が発生
  - explicit intent が target component の filter と一致しない、または action が null
- Caveat:
  - AOSP の enforcement path では明示的な targetSdkVersion 36 gate は確認できなかった。
  - `targetSdkVersion 36 化だけ` ではなく `manifest opt-in` が実質的な impact 条件。

<a id="customer-impact"></a>

### 顧客への影響

Android 16 へ OS update しただけ、または targetSdkVersion 36 にしただけでは、通常 Safer Intents の runtime impact は発生しない。影響が出るのは、receiving app が Safer Intents に opt-in し、外部 app から filter に一致しない explicit intent や action なし intent を受ける場合。

注意対象:

- exported activity / receiver / service を持つ
- partner app / SDK / launcher / shortcut / notification / broadcast sender と連携する
- deep link / app link / custom action / cross-app IPC を使う
- action なし intent を受ける互換実装がある
- application-level enforcement と component-level override を混在させる

## 検証と未確認

- 対象SDK 35での明示的有効化と将来の既定強制適用については、原調査の実装解釈・計画に関する推論を含む。実機・CTS・SDKツールで確認済みの結果とは区別する。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/security/safer-intents.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/security/safer-intents.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/security/safer-intents.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 最終優先度: TBD by human
- Final severity: TBD by human
- Release readiness impact: TBD by human
- 顧客説明の優先度: TBD by human
- Owner decision / next action: TBD by human
