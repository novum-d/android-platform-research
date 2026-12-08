# 大画面で画面向き・リサイズ可否・アスペクト比制約を無視するプラットフォーム API の変更（sw >= 600dp）：要約

## 結論

Android17/target37以上では大画面のorientation・resizability・aspect ratio制約無視へのopt-outが利用できなくなる。Android16で導入されたtarget36制約無視と、17でのopt-out撤廃を分ける。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- 固定向きや固定比率に依存するUIをwindowサイズ変化へ対応させ、propertyだけの回避策を外す。

## 対象条件

- sw>=600dpの対象大画面、target37以上、game等の除外とOEM treatment。
- activity/app property、universal-resize gateを分離。

ActivityInfo.UNIVERSAL_RESIZABLE_BY_DEFAULT357141415/@EnabledAfter(VANILLA_ICE_CREAM)。AppCompatResizeOverrides.DISABLE_OPT_OUT...447301631/@EnabledAfter(BAKLAVA)。

## 検証と未確認

- OEM overrideと各端末window形態の実機表示は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/device-form-factors/large-screen-orientation-resizability-aspect-ratio.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Platform API changes to ignore orientation, resizability, and aspect ratio constraints on large screens (sw>=600dp)](https://developer.android.com/about/versions/17/behavior-changes-17#large-screen-ignore-constraints)
- 主レポート: [大画面で画面向き・リサイズ可否・アスペクト比制約を無視するプラットフォーム API の変更（sw >= 600dp）](../../../behavior-changes/target/device-form-factors/large-screen-orientation-resizability-aspect-ratio.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。gateとopt-out property無効化の主経路は維持。r2はvirtual-gamepad等の周辺overrideが追加されており、別条件を混同しない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
