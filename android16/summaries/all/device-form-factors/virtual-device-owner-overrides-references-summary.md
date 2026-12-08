# References 調査レポート：要約

## 結論

References節はCompanion app streamingの参照先を提示する。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- `References` section を独立した breaking change として扱わず、親項目の背景参照として扱う。
- Companion app streaming / virtual device owner projection の QA 対象アプリを棚卸しする。
- projection 対象になり得るアプリでは、orientation / aspect ratio / resizability restrictions を UI correctness の主要防御策として扱わない。

## 対象条件

- virtual device ownerによるアプリ投影についての補助参照。 vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。

vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。

## 検証と未確認

- この参照節自体は独立した実行時変更ではなく、実装根拠は親項目に属する。関連コードのAndroid 15への存在と、OEM・製品ごとの投影挙動を分けて扱う。
- 製品flag/投影UI・Windows/VR/車載/Chromebookでの実表示は未観測。References節自体は追加runtime変更を意味しない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-references.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [References](https://developer.android.com/about/versions/16/behavior-changes-all#references)
- 主レポート: [References 調査レポート](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-references.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
