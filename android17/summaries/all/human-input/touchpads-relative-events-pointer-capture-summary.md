# ポインタキャプチャ中のタッチパッド相対イベントの既定化：要約

## 結論

native inputflingerでRELATIVE時のgesture解釈・delta/wheel/button生成と、ABSOLUTE時のraw座標converterを確認。16r4のRELATIVE骨格/TODOから17r2でrange/scaling/scroll/button/resetが整備され、Javaの既定mode選択が実際のtouchpad入力形式へ接続する。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- 絶対座標と相対deltaの扱いを確認し、必要なmodeを明示する。
- input device変更通知後にsource/motion rangeを再取得する。

## 対象条件

- pointer capture利用中のtouchpad。mouse/touchscreenの扱いとは区別する。
- targetSdkVersion 37のgateは確認したframework経路にない。
- Android17、アプリがpointer captureを要求しwindow focusとeligible display条件を満たす。
- RELATIVE modeへ設定され、touchpad gestureがMOVE/SCROLL/button等に変換される。
- default modeのJava flags条件をframeworks-baseのflag条件と併せて確認した。native確認経路にtargetSdk条件なし。
- 明示ABSOLUTE要求はAbsoluteTouchpadEventConverterの経路。
- pointer capture外は通常のuncaptured converterを使う。
- focusなし/非対象displayではcapture requestを拒否。mouse/stylus等の全入力へ結果を一般化しない。

View.requestPointerCapture() → ViewRootImpl → InputManagerService。relativeCaptureModeByDefault feature flag。

## 検証と未確認

- relative_capture_mode_by_default等の製品版default state/OEM設定は未確認。
- 実際のMotionEvent記録、gesture/source別動作、単位スケールの体感・デバイス差は実機未実施。
- RelativeModeGestureConverter.hのSOURCE定数は追加blob取得待ち。軸値とevent actionはcppで確認済み。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/human-input/touchpads-relative-events-pointer-capture.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Touchpads deliver relative events by default during pointer capture](https://developer.android.com/about/versions/17/behavior-changes-all#touchpad-pointer-capture)
- 主レポート: [ポインタキャプチャ中のタッチパッド相対イベントの既定化](../../../behavior-changes/all/human-input/touchpads-relative-events-pointer-capture.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。r2でもViewのrelative/absolute選択と明示mode APIが存在。API注釈・入力周辺変更はあるが、確認したJava経路でtarget37 gate追加は見つからない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
