# コンパニオンアプリへの探索タイムアウト通知の廃止 - 調査レポート：要約

## 結論

CDMの探索タイムアウトはアプリへ専用結果を直接返さず、ダイアログ終了後RESULT_USER_REJECTEDで通知する。 runtime処理変更。r36のFINISHED_TIMEOUT→cancel(RESULT_DISCOVERY_TIMEOUT)を削除し、r4はtimeoutメッセージと手動終了へ変更。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High

## 必要な対応

- `RESULT_DISCOVERY_TIMEOUT` だけに依存している timeout-specific retry / UI / analytics を棚卸しする。
- Android 16 では `RESULT_USER_REJECTED` が timeout dialog dismissal と user cancellation の両方を表し得る前提で、error message / retry CTA / support log を設計する。
- CDM flow の周辺に app 独自 timeout UI を出している場合、system timeout message と二重表示にならないか確認する。

## 対象条件

- Android16上でCDMの探索・associationフローを使用。target無関係。 CDM association discoveryのUI経路。確認した変更にtarget36 gateなし。

CDM association discoveryのUI経路。確認した変更にtarget36 gateなし。

## 検証と未確認

- 当初調査では、この挙動を直接確認するCTS・ユニットテストは検索範囲内で見つかっていない。システムUIの表示とアプリへの結果通知は、実機・エミュレーターで確認する候補として記録されている。
- 20秒/5分はAOSPソース値であり公式が延長上限を保証するものではない。OEM/製品UI実行は未確認。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/security/companion-apps-no-longer-notified-of-discovery-timeouts.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Companion apps no longer notified of discovery timeouts](https://developer.android.com/about/versions/16/behavior-changes-all#companion-device-timeout)
- 主レポート: [コンパニオンアプリへの探索タイムアウト通知の廃止 - 調査レポート](../../../behavior-changes/all/security/companion-apps-no-longer-notified-of-discovery-timeouts.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。runtime処理変更。r36のFINISHED_TIMEOUT→cancel(RESULT_DISCOVERY_TIMEOUT)を削除し、r4はtimeoutメッセージと手動終了へ変更。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
