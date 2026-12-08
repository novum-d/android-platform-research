# Deprecating disruptive accessibility announcements 調査レポート：要約

## 結論

announceForAccessibility/TYPE_ANNOUNCEMENTを非推奨とし、pane title、live region、error表現への移行を案内する。 API非推奨化・推奨利用法の変更。主要View/AccessibilityEventの該当部分はr36にも同じで、r4で一律に送出禁止/例外化されたdiffはない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- `announceForAccessibility` / `TYPE_ANNOUNCEMENT` usage を棚卸しする。
- screen / window change は `Activity#setTitle` を使う。
- pane / dialog / bottom sheet / major section change は `View#setAccessibilityPaneTitle` または Compose `paneTitle` を使う。

## 対象条件

- Android16のアクセシビリティAPI非推奨。target36への変更だけが条件ではない。 announceForAccessibility/TYPE_ANNOUNCEMENT利用条件。target36固有のgateは確認できない。

announceForAccessibility/TYPE_ANNOUNCEMENT利用条件。target36固有のgateは確認できない。

## 検証と未確認

- 当初調査ではTalkBackや他の読み上げサービスの内部挙動までは確認していない。AOSPで実行時の一律遮断は確認できておらず、「Android 16で必ず読み上げられなくなる」とは説明しない。
- TalkBack/OEM serviceの読み上げ・Compose代替APIの実表示は未実行。deprecatedを無条件no-opへ読み替えない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/user-experience-and-system-ui/deprecating-disruptive-accessibility-announcements.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Deprecating disruptive accessibility announcements](https://developer.android.com/about/versions/16/behavior-changes-all#disruptive-a11y)
- 主レポート: [Deprecating disruptive accessibility announcements 調査レポート](../../../behavior-changes/all/user-experience-and-system-ui/deprecating-disruptive-accessibility-announcements.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。API非推奨化・推奨利用法の変更。主要View/AccessibilityEventの該当部分はr36にも同じで、r4で一律に送出禁止/例外化されたdiffはない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
