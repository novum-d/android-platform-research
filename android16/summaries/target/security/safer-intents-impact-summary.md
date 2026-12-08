<a id="safer-intents-impact---one-page-summary"></a>

<a id="intentの安全性強化-impact---one-page-summary"></a>

# Intentの安全性強化 - 影響 - 1ページ要約

## 結論

Android 16 の Safer Intents は、初期時点では opt-in の security feature。`android:intentMatchingFlags="enforceIntentFilter"` を manifest に明示した app / component だけが、より厳格な incoming intent matching の対象になる。

Impact セクションの要点は、Android 16 では既存アプリ破壊リスクを抑えるため opt-in に限定しつつ、将来 release で strict intent resolution を default にする roadmap がある、という点。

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
- Practical runtime conditions:
  - Android 16 以上
  - `enable_intent_matching_flags` feature flag が有効
  - app / component が `android:intentMatchingFlags` で `enforceIntentFilter` に opt-in
  - cross-app intent resolution が発生
  - explicit intent が target component の intent filter に一致しない、または action が null
- Caveat:
  - AOSP の enforcement path では明示的な targetSdkVersion 36 gate は確認できなかった。
  - `targetSdkVersion 36 化だけ` ではなく `manifest opt-in` が実質的な impact 条件。

<a id="customer-impact"></a>

### 顧客への影響

Android 16 へ OS update しただけ、または targetSdkVersion 36 にしただけでは、通常この Impact は発生しない。影響が出るのは Safer Intents に opt-in したうえで、外部 app から filter に一致しない explicit intent や action なし intent を受けている場合。

特に注意するアプリ:

- exported activity / receiver / service を持つ
- partner app / SDK / launcher / shortcut / notification と連携する
- deep link / custom action / broadcast / cross-app IPC を使う
- action なし intent を受ける互換実装がある
- application-level enforcement と component-level override を混在させる

## 検証と未確認

- 対象SDK 35で明示的に有効化した場合の適用はAOSP実装からの推定を含み、実機・SDKツールによる追加確認候補である。将来の既定強制適用は当時の計画として扱う。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/security/safer-intents-impact.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/security/safer-intents-impact.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/security/safer-intents-impact.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 最終優先度: TBD by human
- Final severity: TBD by human
- Release readiness impact: TBD by human
- 顧客説明の優先度: TBD by human
- Owner decision / next action: TBD by human
