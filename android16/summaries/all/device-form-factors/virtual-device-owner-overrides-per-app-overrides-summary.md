# Per-app overrides 調査レポート：要約

## 結論

virtual device ownerは管理する一部仮想デバイスでアプリの向き、縦横比、リサイズ制約を上書きできる。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium-High

## 必要な対応

- companion app streaming / virtual device projection / external display use case の有無を棚卸しする。
- `screenOrientation`、`resizeableActivity=false`、minAspectRatio / maxAspectRatio、custom display metrics assumptions を棚卸しする。
- portrait-only / phone-only layout を large screen / landscape / desktop-class bounds で確認する。

## 対象条件

- Android16上、信頼されたownerが管理するselect virtual devices。 vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。

vdmForceAppUniversalResizableApi flag、owner指定、VIRTUAL_DISPLAY_FLAG_TRUSTED、Display.TYPE_VIRTUALとappのorientation property例外。確認経路にtarget36 gateなし。

## 検証と未確認

- Android 15にも関連APIとフラグが存在し、実際の有効化状態は製品ビルドや所有者実装に依存する。AOSPの一般実装だけで、PC・VR・車載・Chromebook等の個別挙動を保証しない。
- 製品flag/投影UI・Windows/VR/車載/Chromebookでの実表示は未観測。References節自体は追加runtime変更を意味しない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-per-app-overrides.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Per-app overrides](https://developer.android.com/about/versions/16/behavior-changes-all#per-app_overrides)
- 主レポート: [Per-app overrides 調査レポート](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-per-app-overrides.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
