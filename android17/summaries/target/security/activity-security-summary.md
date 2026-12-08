# Activity 起動のセキュリティ強化：要約

## 結論

Android17/target37以上のActivity security制限に備え、PendingIntent/IntentSenderのBAL権限付与を明示的に見直す。通常はALLOW_IF_VISIBLEを検討し、ALLOW_ALWAYSは必要なケースに限定する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- MODE_BACKGROUND_ACTIVITY_START_ALLOWED依存と画面起動経路を棚卸しする。
- visible/background、creator/sender、intent trampolineを分けて試験する。

## 対象条件

- target37以上、BAL/ASM条件、caller visibility、PendingIntent/IntentSender、task状態。
- BALの他の既存target14/15/16条件とASM37条件を混同しない。

BackgroundActivityStartController.ASM_RESTRICTIONS230590090/@EnabledAfter(BAKLAVA)。

## 検証と未確認

- 実機画面起動とOEM差は未検証。将来companion target38制限は現行17の要件にしない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/security/activity-security.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Activity Security](https://developer.android.com/about/versions/17/behavior-changes-17#activity-security)
- 主レポート: [Activity 起動のセキュリティ強化](../../../behavior-changes/target/security/activity-security.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。asmRestrictionsV2 feature flag条件を撤去しCompat IDだけでASM有効を判定。RESTRICT_COMPANION_BAL525133623/@EnabledAfter(CINNAMON_BUN)はfuture target38条件として別扱い。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
