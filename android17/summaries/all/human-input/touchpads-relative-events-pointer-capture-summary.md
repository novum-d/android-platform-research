<a id="pointer-capture-中の-touchpad-relative-event-既定化---1ページ要約"></a>

# ポインタキャプチャ中のタッチパッド相対イベントの既定化 - 1ページ要約

## 結論

Android 17 では、touchpad が pointer capture 中に default で relative motion event を deliver する。AOSP では `View.requestPointerCapture()` が `pointerCaptureModes()` と `relativeCaptureModeByDefault()` を確認し、条件を満たす場合に `POINTER_CAPTURE_MODE_RELATIVE` を request する。

absolute mode がタッチパッド上の指の位置を通知するのに対し、relative mode は前回からの移動量を通知する。指が端に到達した後に持ち上げて中央へ置き直しても、カーソルやカメラを飛ばさずに同じ方向へ操作を続けられる。そのため、リモートデスクトップ、ゲーム内カメラ、viewport navigation に適している。正確な指の位置や独自のジェスチャーが必要な機能では、absolute mode を明示する。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- 必須対応: pointer capture 利用箇所で touchpad event の座標解釈を確認する。
- 対応候補: relative motion event 前提に処理するか、absolute coordinate behavior が必要な場合は Android 17 以上で `requestPointerCapture(int)` と `View.POINTER_CAPTURE_MODE_ABSOLUTE` を使う。
- 不要: pointer capture を使わない app、touchpad input を扱わない app、relative delta 前提の実装では直接影響は限定的。

## 対象条件

### 適用条件

- 主分類: OS_UPDATE_ALL_APPS
- OS アップデート / 全アプリ（OS update / all apps）: Yes / Conditional。Android 17 の all apps ページに掲載され、AOSP の `View.requestPointerCapture()` に targetSdkVersion ゲートは見つからない。
- targetSdkVersion 37 以上: 不要。default mode は aconfig flag により分岐し、targetSdkVersion は参照されない。
- その他の必須条件（Other required conditions）: app が pointer capture を使い、input device が touchpad で、captured event の座標解釈に依存していること。
- Compat Change ID: 確認されず
- Compat既定状態: compat framework ではなく aconfig flags `pointer_capture_modes` / `relative_capture_mode_by_default` に依存

### 顧客影響

- pointer capture 中の touchpad event を absolute coordinate として扱うアプリでは、cursor movement、remote pointer mapping、drag / pan / selection の解釈が変わる可能性がある。

<a id="影響対象who-is-affected"></a>

### 影響対象

- 対象アプリ: pointer capture を使う game、remote desktop、streaming、emulator、virtualization、drawing、CAD、editor。
- 対象機能: camera control、remote cursor mapping、drag、pan、selection、viewport navigation。
- 対象条件: touchpad input を captured event として受け取り、absolute coordinate 前提で処理している場合。

## 検証と未確認

- `relative_capture_mode_by_default`の製品版の既定状態と、native inputflinger側のタッチパッドイベント変換は完全には確認できていない。
- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/human-input/touchpads-relative-events-pointer-capture.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/human-input/touchpads-relative-events-pointer-capture.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/human-input/touchpads-relative-events-pointer-capture.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 人間による判断が必要
