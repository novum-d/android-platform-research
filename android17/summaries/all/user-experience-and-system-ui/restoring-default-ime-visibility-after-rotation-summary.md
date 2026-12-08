# 回転後の既定IME表示状態の復元：要約

## 結論

Android17ではActivity再生成時、以前表示されていたことだけを理由にIMEが自動復元されないと公式文書が説明する。r2のWMSはflag有効時にwindowの明示表示要求を参照するが、TaskSnapshotのIME surfaceによる別の復元経路も残る。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- 回転後のIME表示が必要な画面で明示要求・windowSoftInputMode・focus設計を確認する。

## 対象条件

- Activityがconfiguration changeを処理せず再生成される場合。
- 確認経路にはtarget37 gateなし。snapshot fallbackとは分ける。

WindowManagerService.shouldRestoreImeVisibility(): disableImeRestoreOnActivityCreate → isRequestedVisible(ime); else mLastImeShown; 最後にsnapshot.hasImeSurface()。

## 検証と未確認

- flagの出荷既定値とsnapshot/lifecycle別の実機復元は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/user-experience-and-system-ui/restoring-default-ime-visibility-after-rotation.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Restoring default IME visibility after rotation](https://developer.android.com/about/versions/17/behavior-changes-all#ime-rotate)
- 主レポート: [回転後の既定IME表示状態の復元](../../../behavior-changes/all/user-experience-and-system-ui/restoring-default-ime-visibility-after-rotation.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。r1→r2で当該分岐の実質変更なし。16r4にもflag分岐があり、sourceだけで17での出荷default切替までは証明できない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
