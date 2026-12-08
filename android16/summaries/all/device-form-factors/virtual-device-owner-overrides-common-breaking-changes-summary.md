# Common breaking changes 調査レポート：要約

## 結論

縦長小画面を前提にしたレイアウトは車載・Chromebook等への投影で崩れる可能性がある。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium-High

## 必要な対応

- `screenOrientation`、`resizeableActivity=false`、min/max aspect ratio を UI correctness の主な防御策として扱わない。
- Window size class、`WindowMetrics`、resource qualifiers、responsive/adaptive layout で large screen / external display に対応する。
- camera preview / media / map / game canvas は aspect ratio と letterbox / crop / fit strategy を明示的に設計する。

## 対象条件

- Android16のvirtual-device owner overrideによる表示変更。 vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。

vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。

## 検証と未確認

- 関連APIとフラグはAndroid 15タグにも存在するため、タグ差分だけで完全な新規導入と断定しない。投影先ごとの有効化状態と画面・入力の挙動は、OEMや製品実装を分けて確認する必要がある。
- 製品flag/投影UI・Windows/VR/車載/Chromebookでの実表示は未観測。References節自体は追加runtime変更を意味しない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-common-breaking-changes.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Common breaking changes](https://developer.android.com/about/versions/16/behavior-changes-all#common-breaking)
- 主レポート: [Common breaking changes 調査レポート](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-common-breaking-changes.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
