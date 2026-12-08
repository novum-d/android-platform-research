# 複雑な IME 物理キーボード入力のアクセシビリティ対応：要約

## 結論

Android17はCJKV IMEの変換候補選択・確定状態をaccessibility eventへ伝えるAPIを追加する。公式は標準TextViewでtarget37以上に既定有効と説明する一方、r2の確認経路はa11yTextChangeTypesApi flagのみでtarget37 gateを特定できなかった。

- 主分類: UNKNOWN_NEEDS_MORE_EVIDENCE
- 信頼度: Medium

## 必要な対応

- IMEは候補選択状態、custom InputConnectionはイベントtype設定、serviceはgetTextChangeTypesの利用を検討する。

## 対象条件

- CJKV IME、標準TextViewまたはcustom InputConnection、TYPE_VIEW_TEXT_CHANGEDを扱うaccessibility service。
- API採用機会と既定挙動変更を分ける。

EditableInputConnection.setComposingText/commitText→TextView.setTextChangeTypes→AccessibilityEvent。a11yTextChangeTypesApi flag。

## 検証と未確認

- 公式target37条件に対応するsource gateは未特定。分類UNKNOWNとMediumを維持し、全target適用へ読み替えない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/accessibility/accessibility-ime-physical-keyboard.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Accessibility support of complex IME physical keyboard typing](https://developer.android.com/about/versions/17/behavior-changes-17#a11y-ime-pk)
- 主レポート: [複雑な IME 物理キーボード入力のアクセシビリティ対応](../../../behavior-changes/target/accessibility/accessibility-ime-physical-keyboard.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。TextAttribute.isTextSuggestionSelected等のAPIとframework event連携はr2でも維持。確認したpathにtarget37ゲートの追加はない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
