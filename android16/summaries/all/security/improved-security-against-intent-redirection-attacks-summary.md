# Intentリダイレクト攻撃からの保護強化 調査レポート：要約

## 結論

Android16は外部由来のサブIntent転送攻撃への既定保護を提供する。 条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- 外部入力由来の `Intent` extras / ClipData から `Intent` を取り出して launch している箇所を棚卸しする。
- nested Intent を launch する前に component / package / action / data scheme / host / categories / flags / ClipData / URI grants を allowlist validation する。
- private / non-exported component を nested Intent 経由で起動する設計を見直す。

## 対象条件

- Android16のall-apps変更、外部から受け取るnested Intentを転送する経路。 確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。

確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。

## 検証と未確認

- 当初調査ではservice・bind・broadcast経路の制約をActivityStarterと同等には確認できていない。Android 15製品ビルドの既定フラグとAPI公開状態も、タグに準備コードがあるだけでは確定できない。
- flagの製品既定値とService/Broadcastを含む全起動経路を確認したActivity経路だけでは保証できない。reflectionと外部SDK連携は未実行。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Improved security against Intent redirection attacks](https://developer.android.com/about/versions/16/behavior-changes-all#intent-redirect-attacks)
- 主レポート: [Intentリダイレクト攻撃からの保護強化 調査レポート](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
