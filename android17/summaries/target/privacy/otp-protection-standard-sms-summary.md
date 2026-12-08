# 標準 SMS メッセージに対する OTP 保護 - 1ページ要約

## 結論

Android 17 では、targetSdkVersion 37 以上の多くのアプリで、WebOTP / SMS Retriever format ではない generic OTP SMS が受信後 3 時間まで broadcast / provider query から利用できなくなる。

AOSP では `SmsManager.FILTER_GENERIC_OTP = 437043173L` が `@EnabledSince(CINNAMON_BUN)` として定義され、targetSdkVersion 37 以上で generic OTP protection が strict enforce されることを直接示している。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- 必須対応候補: OTP SMS 文面と読み取り経路を棚卸しする。
- 対応候補: SMS Retriever API / SMS User Consent API への移行、または trusted role / exemption に依存しない認証 UX を設計する。
- テスト: targetSdkVersion 36 / 37、generic OTP / SMS Retriever / WebOTP、trusted / untrusted app を分けて検証する。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ（OS update / all apps）: standard SMS OTP については主条件ではない。WebOTP / SMS Retriever OTP の all-apps protection は別項目。
- targetSdkVersion 37 以上: 該当。`SmsManager.FILTER_GENERIC_OTP` は `@EnabledSince(CINNAMON_BUN)`。
- その他の必須条件（Other required conditions）: generic OTP SMS、WebOTP / SMS Retriever subtype ではないこと、受信後 3 時間以内、trusted / exempted app ではないこと。
- Compat Change ID: `437043173L`
- Compat既定状態: `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.CINNAMON_BUN)`

### 顧客影響

- SMS inbox、SMS provider、`SMS_RECEIVED_ACTION` broadcast から OTP を直接抽出するログイン / サインアップ / 本人確認フローに影響する。
- 3 時間後に読めても OTP は通常期限切れのため、認証用途では実質利用できない可能性が高い。
- SMS Retriever API または SMS User Consent API への移行が推奨される。

## 検証と未確認

- 適用ゲート等は確認済みだが、3時間の遅延・provider filtering・broadcast withholdingの実装本体はframeworks-baseの確認範囲に含まれていない。
- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/privacy/otp-protection-standard-sms.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/privacy/otp-protection-standard-sms.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/privacy/otp-protection-standard-sms.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
