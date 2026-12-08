# 複雑な IME 物理キーボード入力のアクセシビリティ対応 - 1ページ要約

## 結論

Android 17 では、CJKV IME の物理キーボード入力中に、候補選択や composition / commit の違いを AccessibilityService へ伝える API と `TextView` 処理が追加される。AOSP 根拠 は確認できたが、targetSdkVersion 37 gate は未検出のため分類は保留する。

- 主分類: UNKNOWN_NEEDS_MORE_EVIDENCE
- 信頼度: Medium

## 必要な対応

- 必須対応: custom `InputConnection` と独自 `TYPE_VIEW_TEXT_CHANGED` dispatch の有無を棚卸しする。
- 対応候補: IME、custom edit field、AccessibilityService は新 API の採用と Android 17 読み上げテストを検討する。
- 保留事項: frameworks-base 内の該当 Java path では targetSdkVersion 37 gate が確認できない。残件は未取得 checkout ではなく、公式 target 37 記述と AOSP feature flag gate の対応確認。

## 対象条件

### 適用条件

- 主分類: UNKNOWN_NEEDS_MORE_EVIDENCE
- OS アップデート / 全アプリ: 未確定。AOSP の該当 `TextView` path は feature flag 条件で、targetSdk gate は未検出。
- targetSdkVersion 37 以上: 公式文書上は対象。ただし AOSP gate は未確認。
- その他の必須条件: CJKV IME composition、candidate selection、commit、標準 `TextView` / custom `InputConnection`、`TYPE_VIEW_TEXT_CHANGED`、AccessibilityService。
- Compat Change ID: 確認できず
- Compat既定状態: `android.view.accessibility.a11y_text_change_types_api` flag に依存
- 信頼度: Medium

### 顧客影響

- CJKV 入力中のスクリーンリーダー読み上げがより正確になる可能性がある。
- 独自 `InputConnection` や独自 `TYPE_VIEW_TEXT_CHANGED` dispatch を持つアプリは、新 API と整合しない可能性がある。
- AccessibilityService は `AccessibilityEvent.getTextChangeTypes()` を読むことで入力状態に応じたフィードバックを実装できる。

### 影響対象

- 対象アプリ: IME アプリ、custom edit field を持つアプリ、AccessibilityService、標準 `TextView` を使うアプリ。
- 対象機能: CJKV 入力、text composition、conversion candidate selection、commit、`TYPE_VIEW_TEXT_CHANGED`。
- 対象条件: `a11y_text_change_types_api` flag enabled、または新 API を明示的に送受信する場合。

## 検証と未確認

- `a11y_text_change_types_api` flagは確認済みだが、targetSdkVersion 37の直接ゲートは未確認。公式文書の対象条件と実装の対応が未解決のため、分類は`UNKNOWN_NEEDS_MORE_EVIDENCE`。
- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/accessibility/accessibility-ime-physical-keyboard.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/accessibility/accessibility-ime-physical-keyboard.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/accessibility/accessibility-ime-physical-keyboard.md#要約の補足記録)を参照する。

<a id="人間の判断欄"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
