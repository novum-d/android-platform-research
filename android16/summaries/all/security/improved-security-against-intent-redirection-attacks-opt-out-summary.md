# Intentリダイレクト保護の適用除外 調査レポート：要約

## 結論

Intentの起動保護から除外するremoveLaunchSecurityProtection()があり、使用は必要最小限に限る。 条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- nested Intent を launch する前に、component / package / action / data / categories / flags / extras / ClipData / URI grants を allowlist validation する。
- `IntentSanitizer` または同等の sanitizer を導入し、外部入力由来の Intent をそのまま launch しない。
- URI grant flags と ClipData URI は、必要な allowlisted flow 以外では strip する。

## 対象条件

- Android16上で対象Intentへ明示呼出し。compile36以上で直接API参照。 確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。

確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。

## 検証と未確認

- Activity起動と同じ強制適用がservice・bind・broadcast経路にもあるとは確認できていない。Android 15製品上のAPI利用可否と、Intentの複製・転送を経た適用除外の挙動には追加確認が残る。
- flagの製品既定値とService/Broadcastを含む全起動経路を確認したActivity経路だけでは保証できない。reflectionと外部SDK連携は未実行。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-opt-out.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Opt out of Intent redirection handling](https://developer.android.com/about/versions/16/behavior-changes-all#opt-out)
- 主レポート: [Intentリダイレクト保護の適用除外 調査レポート](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-opt-out.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
