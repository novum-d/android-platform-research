# SMSのワンタイムパスワード保護：要約

## 結論

Android17 r2のWebOTP拡張について、TelephonyProviderの分類と3h query filtering、verified-domain/package-hash owner/trusted例外まで裏付けた。broadcast withholdingは別producer未確認のまま。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- SMS直接読取を棚卸しし、SMS Retriever/User Consent等へ移行する。
- WebOTP/generic、trusted/untrusted、時間境界を分けて検証する。

## 対象条件

- WebOTPとして識別されたSMS、受信後3時間以内、domain verification/trusted app条件。
- READ_SMS/RECEIVE_SMS権限を持つことだけでは保護の例外にならない。
- Android17、SMS OTP redaction flagsが有効、device-managedでない。
- INBOX SMSが新着でTextClassifierによってWebOTP等へ分類され、通常SMS読取権限を持つがtrustedでもintended recipientでもないquery caller。
- WebOTP拡張自体にtarget37 gateはない。generic subtypeだけはFILTER_GENERIC_OTPの別条件。
- 非OTP、3h cutoffより古いmessage、分類pendingが5秒cutoffより古いmessage、当該packageのRetriever hashを本文に含むmessageはSQL上許可。
- WebOTP verified-domain ownerはSTATE_MODIFIABLE_VERIFIED/STATE_SUCCESSと本文domainパターンの一致で許可。
- SmsManagerのsystem/role/permission/carrier/companion/appop等trusted、managed device/redaction flag offはOTP query filterを回避。ただしREAD_SMS等の通常権限は別途必要。

Telephony OTP_SUBTYPE_WEB_OTP、SmsManager trusted package/role/carrier/companion判定、DomainVerificationManager。

## 検証と未確認

- SMS_RECEIVED_ACTIONのbroadcast withholding/3時間後再配信を実行するframeworks/opt/telephonyのproducerは今回未確認。query filteringと分離して残す。
- TextClassifierの実モデルのOTP検出精度、製品でのflag既定値、実機での3h経過・権限/roleの挙動は未実施。
- managed-device除外は16にもあり、新しい17専用の例外追加とは主張しない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/privacy/sms-otp-protection.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [SMS OTP protection](https://developer.android.com/about/versions/17/behavior-changes-all#sms-otp-all-apps)
- 主レポート: [SMSのワンタイムパスワード保護](../../../behavior-changes/all/privacy/sms-otp-protection.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。確認したframeworkのWebOTP型・trusted API・domain検証の要点は維持。r2のprovider/broadcast完全経路はTelephonyProviderのquery filteringを確認した。broadcast生成側の完全経路は未確認。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
