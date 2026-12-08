# 物理デバイス入力時のパスワード非表示：要約

## 結論

Android17/target37以上の標準password fieldでは物理入力とtouch入力の表示設定が分離され、物理入力は既定で非表示になる。利用者が設定を変えた場合や独自password UIは別条件として確認する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- 物理keyboard/touch両方で標準・独自password fieldを確認する。

## 対象条件

- 標準PasswordTransformationMethod、PhysicalInputSpanが付く物理入力、target37以上。
- touch SHOW、physical HIDEが未設定時の既定値。

SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL417951523、@EnabledSince(CINNAMON_BUN)。ShowSecretsSetting Secure.TEXT_SHOW_PASSWORD_TOUCH/PHYSICAL。

## 検証と未確認

- 実機入力・利用者設定切替・独自Compose/SDK fieldの挙動は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/privacy/hiding-passwords-physical-devices.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Hiding passwords from physical devices](https://developer.android.com/about/versions/17/behavior-changes-17#hide-pwd-kbd)
- 主レポート: [物理デバイス入力時のパスワード非表示](../../../behavior-changes/target/privacy/hiding-passwords-physical-devices.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。splitShowPasswordsToTouchAndPhysical feature flag条件を撤去しCompatのみへ。ShowSecretsSettingのFlaggedApi注釈撤去。入力起源判定と既定値は維持。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
