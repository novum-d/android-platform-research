# For applications compiling against Android 15 (API level 35) or lower 調査レポート：要約

## 結論

API35以下でコンパイルしてもreflectionで除外APIへアクセスする案内があるが非推奨。 条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- まず nested Intent forwarding を棚卸しし、untrusted source 由来の Intent をそのまま launch しない。
- component / package / action / data / categories / flags / ClipData / URI grants を allowlist validation する。
- reflection fallback は first-party / allowlisted flow に限定し、広範な catch-all opt-out にしない。

## 対象条件

- Android16実行時、compile35以下で直接参照できない場合の明示除外。 確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。

確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。

## 検証と未確認

- 当初調査では、API 35 SDKの実物とAndroid 15端末でのreflection・直接呼出しの利用可否は別途確認としている。Activity以外の経路やビルド最適化を含め、回避策の成功を一律に保証しない。
- flagの製品既定値とService/Broadcastを含む全起動経路を確認したActivity経路だけでは保証できない。reflectionと外部SDK連携は未実行。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-targeting-before-16.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [For applications compiling against Android 15 (API level 35) or lower](https://developer.android.com/about/versions/16/behavior-changes-all#targeting-before-16)
- 主レポート: [For applications compiling against Android 15 (API level 35) or lower 調査レポート](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-targeting-before-16.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
