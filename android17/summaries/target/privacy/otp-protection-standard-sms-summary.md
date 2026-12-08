# 標準 SMS メッセージに対する OTP 保護：要約

## 結論

generic OTPはsubtype NONE+CONTAINS_OTPで識別され、FILTER_GENERIC_OTPが無効の旧targetへSQL許可例外を加える。target37以上ではこの例外がなく、untrusted callerの新着generic OTPを3h queryから隠す。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: Medium

## 必要な対応

- 直接SMS読み取りを棚卸しし、Retriever/UserConsentへの移行と手動入力fallbackを整える。

## 対象条件

- target37以上、generic OTP、受信後3時間、trusted条件。
- SMS permissionのみをexemptionとしない。
- redactOtpSms/redactOtpAppCompatApiのflagとnon-managed device条件。
- target37以上: FILTER_GENERIC_OTP=437043173 @EnabledSince(CINNAMON_BUN)が既定有効。
- 対象messageがgeneric OTPとして分類され、受信後3h cutoff内、query callerがtrusted等の除外対象でない。
- target36以下でCompat無効ならgeneric subtypeをSQLで許可。
- SMS Retriever/WebOTPの特殊subtypeはこのgeneric旧target例外に含めず、それぞれhash/domain ownerやtrustedを確認。
- managed-device/redaction off/trusted/package hash/古いmessage等は別途除外。

SmsManager.FILTER_GENERIC_OTP437043173/@EnabledSince(CINNAMON_BUN)。provider/broadcast本体は追加module。

## 検証と未確認

- SMS_RECEIVED_ACTIONのbroadcast withholding/3時間後再配信を実行するframeworks/opt/telephonyのproducerは今回未確認。query filteringと分離して残す。
- TextClassifierの実モデルのOTP検出精度、製品でのflag既定値、実機での3h経過・権限/roleの挙動は未実施。
- managed-device除外は16にもあり、新しい17専用の例外追加とは主張しない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/privacy/otp-protection-standard-sms.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [OTP protection for standard SMS messages](https://developer.android.com/about/versions/17/behavior-changes-17#sms-otp-protection)
- 主レポート: [標準 SMS メッセージに対する OTP 保護](../../../behavior-changes/target/privacy/otp-protection-standard-sms.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。framework定義・default target gate・trusted APIはr1→r2で本質維持。providerの3時間filterはTelephonyProviderで確認した。broadcast生成側の全経路は未確認。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
