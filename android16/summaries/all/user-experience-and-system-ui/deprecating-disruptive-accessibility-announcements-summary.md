<a id="deprecating-disruptive-accessibility-announcements---1ページ要約one-page-summary"></a>

# Deprecating disruptive accessibility announcements - 1ページ要約

## 結論

Android 16 は `announceForAccessibility()` と `TYPE_ANNOUNCEMENT` による disruptive accessibility announcements を deprecated pattern として明示する。AOSP 上は runtime blocking ではなく、API deprecation / documentation guidance が中心である。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

## 必要な対応

- `announceForAccessibility` / `TYPE_ANNOUNCEMENT` usage を棚卸しする。

- screen / window change は `Activity#setTitle` を使う。

- pane / dialog / bottom sheet / major section change は `View#setAccessibilityPaneTitle` または Compose `paneTitle` を使う。

追加の対応は[主レポートの補足記録](../../../behavior-changes/all/user-experience-and-system-ui/deprecating-disruptive-accessibility-announcements.md#要約の補足記録)を参照する。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- Android 16 OS update: all apps guidance として影響。ただし runtime block evidence はなし。
- targetSdkVersion 36 以上: No。targetSdkVersion gate は見つからない。
- compileSdk 36: deprecated API / constant warning が見える可能性あり。
- 実質条件: `View#announceForAccessibility()` または `AccessibilityEvent.TYPE_ANNOUNCEMENT` を使うこと。
- Compat Change ID: 確認できない。
- Runtime enforcement: Android 16 r4 AOSP では announcement event の抑制・変換は確認できない。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- OS アップデートだけで announcement が必ず無効化されるとは言えない。
- targetSdkVersion 36 化だけで runtime behavior が変わる evidence はない。
- compileSdk 36 では deprecated warning が出る可能性がある。
- TalkBack の読み上げ順序・割り込み・timing に依存する UX は移行リスクが高い。
- accessibility QA では announcement text ではなく UI semantics が正しいかを確認する必要がある。

<a id="影響対象who-is-affected"></a>

### 影響対象

- `View#announceForAccessibility` を使うアプリ。
- `AccessibilityEvent.TYPE_ANNOUNCEMENT` を直接 dispatch するアプリ。
- custom View / custom accessibility behavior を持つアプリ。
- Compose UI と manual announcement を併用しているアプリ。
- screen / pane / dialog / bottom sheet / navigation changes を announcement で通知しているアプリ。
- validation error / form error を announcement で通知しているアプリ。
- SDK / library / cross-platform framework が announcement を内部利用するアプリ。

## 検証と未確認

- 当初調査ではTalkBackや他の読み上げサービスの内部挙動までは確認していない。AOSPで実行時の一律遮断は確認できておらず、「Android 16で必ず読み上げられなくなる」とは説明しない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/user-experience-and-system-ui/deprecating-disruptive-accessibility-announcements.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/user-experience-and-system-ui/deprecating-disruptive-accessibility-announcements.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/user-experience-and-system-ui/deprecating-disruptive-accessibility-announcements.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。
