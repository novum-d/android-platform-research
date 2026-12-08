# Support for 3-button navigation 調査レポート：要約

## 結論

予測型戻るへ正しく移行したアプリでは、3ボタンの戻る長押しで予告アニメーションを使える。 3ボタン基礎入力経路はr36にもある。r4はShell側のcallback/WM transition処理を拡張し、manifest既定trueのrollout flagを除去。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium-High

## 必要な対応

- 3-button navigation mode を Android 16 QA matrix に追加する。
- Back button の short press と long press を別テストとして記録する。
- targetSdkVersion 36 化時に `android:enableOnBackInvokedCallback` の effective value を確認する。

## 対象条件

- Android16、3ボタンnavigation、アプリが予測型戻る対応済み。 3-button navigation+long press、アプリcallbackが有効、system animationの対象flow。target36はアプリ側既定値に関係するが、3ボタンsupport自体の必須条件ではない。

3-button navigation+long press、アプリcallbackが有効、system animationの対象flow。target36はアプリ側既定値に関係するが、3ボタンsupport自体の必須条件ではない。

## 検証と未確認

- 当初調査では実機UIの録画を実施していない。Pixel・OEMランチャーの表示やAndroidX・Navigation・Composeの具体挙動は、AOSPのSystemUI・Shellだけでは保証できない。
- 製品SystemUI/Launcher・AndroidX/Compose/Navigationの実動作と画面録画は未実施。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/user-experience-and-system-ui/support-for-3-button-navigation-predictive-back.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Support for 3-button navigation](https://developer.android.com/about/versions/16/behavior-changes-all#three-button-predictive-back)
- 主レポート: [Support for 3-button navigation 調査レポート](../../../behavior-changes/all/user-experience-and-system-ui/support-for-3-button-navigation-predictive-back.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。3ボタン基礎入力経路はr36にもある。r4はShell側のcallback/WM transition処理を拡張し、manifest既定trueのrollout flagを除去。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
