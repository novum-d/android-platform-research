<a id="sms-otp-protection---1ページ要約"></a>

# SMSのワンタイムパスワード保護 - 1ページ要約

## 結論

Android 17 では、SMS OTP protection が WebOTP format messages にも拡張される。SMS を読む permission があるアプリでも、domain verification 上の intended recipient ではない場合、受信後 3 時間は broadcast / provider query から message を利用できない。

AOSP では `TextClassifier.TYPE_SMS_WEB_OTP`、`Telephony.Sms.OTP_SUBTYPE_WEB_OTP`、`DomainVerificationManager.getVerifiedOwnersForDomain()`、`SmsManager.getSmsOtpTrustedPackages()` / `isAppTrustedForSmsOtp()` など、WebOTP の識別、domain verification、trusted package 判定に必要な framework API surface が追加されている。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- 必須対応: SMS を直接読んで OTP を抽出している箇所、`SMS_RECEIVED_ACTION` receiver、`Telephony.Sms` provider query の利用を棚卸しする。
- 対応候補: SMS Retriever API または SMS User Consent API へ移行し、WebOTP / SMS Retriever / standard SMS format を分けて Android 17 で検証する。
- 不要: SMS を直接読まないアプリ、または公式 API に移行済みの OTP flow では直接影響は限定的。ただし認証基盤の SMS format は確認する。

## 対象条件

### 適用条件

- 主分類: OS_UPDATE_ALL_APPS
- OS アップデート / 全アプリ（OS update / all apps）: 該当。`behavior-changes-all` ページに掲載され、WebOTP format messages への追加保護は target API level に関係なく適用されると説明されている。
- targetSdkVersion 37 以上: WebOTP protection では不要。standard SMS protection は targetSdkVersion 37+ の別項目。
- その他の必須条件（Other required conditions）: SMS read permission、WebOTP format message、intended recipient ではないこと、domain verification、受信後 3 時間以内、exempted app ではないこと。
- Compat Change ID: WebOTP all-apps 側では確認できず
- Compat既定状態: compat framework では確認できず
- 信頼度: Medium

### 顧客影響

- SMS 本文や provider query から OTP を直接抽出しているログイン / 本人確認 flow が失敗する可能性がある。
- 3 時間以内に OTP 自動入力できず、ユーザーが手入力を求められる可能性がある。
- Android 17 / targetSdkVersion 37 では standard SMS protection も別途確認が必要。

<a id="影響対象who-is-affected"></a>

### 影響対象

- 対象アプリ: SMS inbox、SMS provider、`SMS_RECEIVED_ACTION` broadcast から OTP を直接抽出しているアプリ。
- 対象機能: ログイン、サインアップ、本人確認、決済、アカウント復旧などの OTP 自動入力。
- 対象条件: Android 17、WebOTP format message、SMS read permission、intended recipient ではないこと、exempted app ではないこと、受信後 3 時間以内。

## 検証と未確認

- `SMS_RECEIVED_ACTION`の配信保留、SMS provider queryのフィルタリング、3時間の遅延の実装本体はTelephony provider / module側にまたがり、実行時の制限全体は未確認。
- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/privacy/sms-otp-protection.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/privacy/sms-otp-protection.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/privacy/sms-otp-protection.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
