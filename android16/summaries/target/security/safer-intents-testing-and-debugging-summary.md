<a id="safer-intents-testing-and-debugging---one-page-summary"></a>

<a id="intentの安全性強化-testing-and-debugging---one-page-summary"></a>

# Intentの安全性強化 - テストとデバッグ - 1ページ要約

## 結論

Android 16 の Safer Intents を testing / debugging する際は、`PackageManager` tag の warning log を見る。公式文書が示す message は `"Intent does not match component's intent filter:"` と `"Access blocked:"`。

AOSP では、この warning は `blockIntent = true` の branch で出力され、その直後に該当 component が `resolveInfos.remove(i)` で resolution result から除外される。したがって warning log は actual block の強い signal。

- 信頼度: High

## 必要な対応

- logcat filter: `tag=:PackageManager & (message:"Intent does not match component's intent filter:" | message:"Access blocked:")`
- warning が出たら、送信側 intent の action / category / data / type と受信側 intent filter を照合する。
- 互換性が必要な component は `android:intentMatchingFlags="none"` で一時除外する。
- null action を許容する必要がある場合だけ `allowNullAction` を検討する。

## 対象条件

<a id="applicability"></a>

### 適用条件

- 適用分類: `OPT_IN_ONLY`
- Practical conditions:
  - Android 16 以上
  - `enable_intent_matching_flags` feature flag が有効
  - receiving app / component が `android:intentMatchingFlags="enforceIntentFilter"` に opt-in
  - cross-app intent resolution が発生
  - explicit intent が target component の filter と一致しない、または action が null
- Caveat:
  - AOSP の enforcement path では明示的な targetSdkVersion 36 gate は確認できなかった。
  - `targetSdkVersion 36 化だけ` ではなく `manifest opt-in` が実質的な条件。

<a id="customer-impact"></a>

### 顧客への影響

Android 16 へ OS update しただけ、または targetSdkVersion 36 にしただけでは、通常この warning / block は発生しない。影響が出るのは Safer Intents に opt-in し、外部 app から filter 不一致または action なし intent を受けた場合。

QA では partner app / SDK / launcher / shortcut / notification / broadcast sender から届く legacy explicit intent を重点的に確認する。

## 検証と未確認

- 対象SDK 35でも明示設定が保存されれば適用されるという解釈には、実機・SDKツールでの追加確認が残る。警告検出による事前発見も原調査の検証候補であり、個別アプリの合否結果ではない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/security/safer-intents-testing-and-debugging.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/security/safer-intents-testing-and-debugging.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/security/safer-intents-testing-and-debugging.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 最終優先度: TBD by human
- Final severity: TBD by human
- Release readiness impact: TBD by human
- 顧客説明の優先度: TBD by human
- Owner decision / next action: TBD by human
