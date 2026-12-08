<a id="sms-otp-protection"></a>

# SMSのワンタイムパスワード保護

## 結論と対応

Android17 r2のWebOTP拡張について、TelephonyProviderの分類と3h query filtering、verified-domain/package-hash owner/trusted例外まで裏付けた。broadcast withholdingは別producer未確認のまま。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- SMS直接読取を棚卸しし、SMS Retriever/User Consent等へ移行する。
- WebOTP/generic、trusted/untrusted、時間境界を分けて検証する。

### 主な未確認・制約

- SMS_RECEIVED_ACTIONのbroadcast withholding/3時間後再配信を実行するframeworks/opt/telephonyのproducerは今回未確認。query filteringと分離して残す。
- TextClassifierの実モデルのOTP検出精度、製品でのflag既定値、実機での3h経過・権限/roleの挙動は未実施。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- WebOTPとして識別されたSMS、受信後3時間以内、domain verification/trusted app条件。
- READ_SMS/RECEIVE_SMS権限を持つことだけでは保護の例外にならない。
- Android17、SMS OTP redaction flagsが有効、device-managedでない。
- INBOX SMSが新着でTextClassifierによってWebOTP等へ分類され、通常SMS読取権限を持つがtrustedでもintended recipientでもないquery caller。
- WebOTP拡張自体にtarget37 gateはない。generic subtypeだけはFILTER_GENERIC_OTPの別条件。
- 非OTP、3h cutoffより古いmessage、分類pendingが5秒cutoffより古いmessage、当該packageのRetriever hashを本文に含むmessageはSQL上許可。
- WebOTP verified-domain ownerはSTATE_MODIFIABLE_VERIFIED/STATE_SUCCESSと本文domainパターンの一致で許可。
- SmsManagerのsystem/role/permission/carrier/companion/appop等trusted、managed device/redaction flag offはOTP query filterを回避。ただしREAD_SMS等の通常権限は別途必要。

### OS更新・targetSdkVersion・Compat条件

Telephony OTP_SUBTYPE_WEB_OTP、SmsManager trusted package/role/carrier/companion判定、DomainVerificationManager。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- SMS直接読取を棚卸しし、SMS Retriever/User Consent等へ移行する。
- WebOTP/generic、trusted/untrusted、時間境界を分けて検証する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4のproviderにはSMS Retriever向け3h filterが既にある。17のWebOTP verified-domainによる新しい共通ProviderUtil filterは未導入で、OTP保護自体が16で皆無ではない。
- 比較先・旧target（36）の期待挙動: Android17/target36もWebOTP subtypeの新着SMSはquery制限対象。verified domain owner/trusted等の例外と3h経過を評価する。broadcast保持producerは未確認。
- 比較先・新target（37）の期待挙動: Android17/target37もWebOTP query制限は同条件。target37で追加されるgeneric subtype保護とは分ける。broadcast保持producerは未確認。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- SMS_RECEIVED_ACTIONのbroadcast withholding/3時間後再配信を実行するframeworks/opt/telephonyのproducerは今回未確認。query filteringと分離して残す。
- TextClassifierの実モデルのOTP検出精度、製品でのflag既定値、実機での3h経過・権限/roleの挙動は未実施。
- managed-device除外は16にもあり、新しい17専用の例外追加とは主張しない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [SMS OTP protection](https://developer.android.com/about/versions/17/behavior-changes-all#sms-otp-all-apps)
- 検証対象の説明: WebOTPメッセージはdomain検証した受取アプリ等を除き、受信後3時間broadcast/database読出しを遅延する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `telephony/java/android/telephony/SmsManager.java` — `FILTER_GENERIC_OTP / getSmsOtpTrustedPackages / isAppTrustedForSmsOtp`。generic OTPのtarget37 Compatと、system/role/carrier/companion等のtrusted例外を確認する。WebOTP all-apps分類をgeneric gateへ混同しない。
- `platform/frameworks/base` / `core/java/android/provider/Telephony.java` — `OTP_SUBTYPE_WEB_OTP / ReadRestriction`。providerが保存・判定するOTP subtypeと読取制限の契約。3時間query filter自体はTelephonyProvider側の実装で確認。
- `platform/frameworks/base` / `core/java/android/view/textclassifier/TextClassifier.java` — `TYPE_SMS_WEB_OTP`。WebOTP分類typeの定義。型の存在だけでbroadcast保持・query filter実施と判定しない。
- `platform/frameworks/base` / `core/java/android/content/pm/verify/domain/DomainVerificationManager.java` — `getVerifiedOwnersForDomain`。WebOTP内のdomainに対応するverified owner取得API。recipient判定の補助で、OTP制限の主enforcementではない。
- `platform/packages/providers/TelephonyProvider` / `src/com/android/providers/telephony/ProviderUtil.java` — `getOtpWhereFilter/getVerifiedDomainSql/canReadOtpSms`。SMS provider queryの読取制限そのものを生成する。
- `platform/packages/providers/TelephonyProvider` / `src/com/android/providers/telephony/SmsProvider.java` — `queryInternal/getIncludedTextClassifierTypes/insertInner/scheduleOtpCheck`。公式のWebOTP/generic OTP拡張とprovider read filterを具体的に確認。
- `platform/packages/providers/TelephonyProvider` / `src/com/android/providers/telephony/MmsSmsProvider.java` — `getOtpFilter/queryInternal/getConversations/getTextSearchQuery`。単にcontent://sms以外のSMS合成queryで未filterになるとの不足を削減。MMS本文へ同一OTP filterを適用した証拠ではない。

### 差分解釈

Android 16側の該当pathを明示diffし、Android 17で追加または更新された条件と比較した。

比較元で確認した挙動: Android16r4のproviderにはSMS Retriever向け3h filterが既にある。17のWebOTP verified-domainによる新しい共通ProviderUtil filterは未導入で、OTP保護自体が16で皆無ではない。

Android 17 r1 → r2で再確認した点: 確認したframeworkのWebOTP型・trusted API・domain検証の要点は維持。r2のprovider/broadcast完全経路はTelephonyProviderのquery filteringを確認した。broadcast生成側の完全経路は未確認。

- Android17 r2のWebOTP拡張について、TelephonyProviderの分類と3h query filtering、verified-domain/package-hash owner/trusted例外まで裏付けた。broadcast withholdingは別producer未確認のまま。
- `getOtpWhereFilter/getVerifiedDomainSql/canReadOtpSms`: 比較元は16r4ではOTP SQLはSmsProvider内、SMS Retriever中心。ProviderUtilにOTP filter生成なし。 比較先は共通OTP filterをProviderUtilへ移し、WebOTP verified-domainとgenericのCompat例外を追加。3h hiding/5s pending cutoff、package hash ownerの例外。 差分種別: changed condition / added subtype exception / moved implementation。SMS provider queryの読取制限そのものを生成する。
- `queryInternal/getIncludedTextClassifierTypes/insertInner/scheduleOtpCheck`: 比較元は既存のSMS Retriever向け3h filterと分類処理あり。 比較先は分類にWebOTP/OTP型を追加し、INBOXをPENDING→classifier subtypeへ更新、queryにProviderUtil filterを適用。3h後のunredact handlerもある。 差分種別: expanded behavior / changed condition。公式のWebOTP/generic OTP拡張とprovider read filterを具体的に確認。
- `getOtpFilter/queryInternal/getConversations/getTextSearchQuery`: 比較元は共通OTP filterをSMS側conversation/searchへ適用する新経路なし。 比較先はquery入口でOTP filterを生成し、合成providerのSMS選択/search/conversationへ適用。trustedまたはredaction offなら空filter。 差分種別: added filtering path。単にcontent://sms以外のSMS合成queryで未filterになるとの不足を削減。MMS本文へ同一OTP filterを適用した証拠ではない。
- `FILTER_GENERIC_OTP/isAppTrustedForSmsOtp/getSmsOtpTrustedPackages`: 比較元はSMS Retriever向けtrusted helper存在。generic target37 gateなし。 比較先はFILTER_GENERIC_OTP=437043173/@EnabledSince(CINNAMON_BUN)。通常READ_SMS/RECEIVE_SMS前提でtrusted判定、system/role/sensitive-notification/carrier/companion/appop等の例外。 差分種別: added compat gate / expanded trust API。providerのCompat判定とtrusted例外の定義本体。
- `Sms.OTP_TYPE_MASK/OTP_SUBTYPE_MASK/shouldCheckForOtp/isOtpRedactionEnabled`: 比較元はredactOtpSms flagとmanaged-device除外は既存。 比較先はOTP type/subtype bitmask、数字を含む候補分類、redactOtpSms flagがfalseまたはdevice-managedならredaction無効。 差分種別: added subtype metadata / existing exemption preserved。公式OTP種別と、ランタイム適用例外を対応付ける。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「Telephony OTP_SUBTYPE_WEB_OTP、SmsManager trusted package/role/carrier/companion判定、DomainVerificationManager。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

SMS_RECEIVED_ACTIONのbroadcast withholding/3時間後再配信を実行するframeworks/opt/telephonyのproducerは今回未確認。query filteringと分離して残す。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android17 r2のWebOTP拡張について、TelephonyProviderの分類と3h query filtering、verified-domain/package-hash owner/trusted例外まで裏付けた。broadcast withholdingは別producer未確認のまま。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [SMSのワンタイムパスワード保護の要約](../../../summaries/all/privacy/sms-otp-protection-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/frameworks/base`

- 公式リモートURL: https://android.googlesource.com/platform/frameworks/base
- チェックアウト先: `frameworks-base`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `008444ab4b0b846a884dcbe6de97d8d5cd4e7451`
- 旧比較先タグ・解決済みコミット: `android-17.0.0_r1` → `94b4c163b7dfe5ce3607f7bb8456f9573f7de57d`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/app/AppOpsManager.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/app/AppOpsManager.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/res/AndroidManifest.xml
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/res/AndroidManifest.xml
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/view/textclassifier/TextClassifier.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/view/textclassifier/TextClassifier.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- telephony/java/android/telephony/SmsManager.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- telephony/java/android/telephony/SmsManager.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/provider/Telephony.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/provider/Telephony.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/content/pm/verify/domain/DomainVerificationManager.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/content/pm/verify/domain/DomainVerificationManager.java
git -C frameworks-base diff android-16.0.0_r4 android-17.0.0_r2 -- telephony/java/android/telephony/SmsManager.java
git -C frameworks-base diff android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/provider/Telephony.java
```

#### `platform/packages/providers/TelephonyProvider`

- 公式リモートURL: https://android.googlesource.com/platform/packages/providers/TelephonyProvider
- チェックアウト先: `tmp/aosp-checkouts/TelephonyProvider`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `6b585cd335401601ce730104242159b18c9c6ae9`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `4fc2038d0f5ef1267c38d9e8348c56eca59bb33a`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/TelephonyProvider diff android-16.0.0_r4 android-17.0.0_r2 -- src/com/android/providers/telephony/ProviderUtil.java
git -C tmp/aosp-checkouts/TelephonyProvider diff android-16.0.0_r4 android-17.0.0_r2 -- src/com/android/providers/telephony/SmsProvider.java
git -C tmp/aosp-checkouts/TelephonyProvider diff android-16.0.0_r4 android-17.0.0_r2 -- src/com/android/providers/telephony/MmsSmsProvider.java
```

## 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: Medium → Medium。
- 今回の差分解釈: 確認したframeworkのWebOTP型・trusted API・domain検証の要点は維持。r2のprovider/broadcast完全経路はTelephonyProviderのquery filteringを確認した。broadcast生成側の完全経路は未確認。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、SMS OTP protection が WebOTP format messages にも拡張される。SMS を読む permission を持つアプリであっても、domain verification で WebOTP message の intended recipient と判定されない場合、受信後 3 時間はその message にアクセスできない、と公式文書は説明している。

Android 17 AOSP では、`TextClassifier.TYPE_SMS_WEB_OTP`、`Telephony.Sms.OTP_SUBTYPE_WEB_OTP`、`DomainVerificationManager.getVerifiedOwnersForDomain()`、`SmsManager.getSmsOtpTrustedPackages()` / `isAppTrustedForSmsOtp()` など、WebOTP の識別、domain verification、trusted package 判定に必要な framework API surface が追加されている。

ただし、broadcast withholding、SMS provider database query filtering、3 時間 delay の enforcement 本体は Telephony provider / module 側にまたがる。今回の `frameworks-base` 調査では API と判定補助 path までは確認できたが、runtime enforcement 全体は未完了のため confidence は Medium とする。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

#### 最初に確認する対応候補

- SMS を直接読んで OTP を抽出している箇所、`SMS_RECEIVED_ACTION` receiver、`Telephony.Sms` provider query の利用を棚卸しする。

- SMS Retriever API または SMS User Consent API へ移行する。

- WebOTP / SMS Retriever / standard SMS format を分けて Android 17 で検証する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- `SMS_RECEIVED_ACTION`の配信保留、SMS provider queryのフィルタリング、3時間の遅延の実装本体はTelephony provider / module側にまたがり、実行時の制限全体は未確認。
- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- OS_UPDATE_ALL_APPS

公式文書からの初期適用条件判断:
- 公式文書は Android 17 の `Behavior changes: all apps` ページにこの項目を掲載している。
- 本項目では、Android 17 から WebOTP format messages にも SMS OTP protection が適用される、と説明している。
- WebOTP 側の保護は、公式文書上 targetSdkVersion 条件を持たない。
- Android 17 AOSP 根拠 では WebOTP OTP subtype、TextClassifier entity、domain verification query API、OTP trusted package 判定 API が追加されている。
- targetSdkVersion 37 以上で standard SMS messages にも保護が拡張される点は、`behavior-changes-17` 側の別項目として分離する。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | Yes / 条件付き | `behavior-changes-all` 掲載項目。AOSP に WebOTP subtype / trusted package / domain verification API が追加されている。 |
| targetSdkVersion 37 以上が必要か | WebOTP protection では No | all apps 文書に targetSdkVersion 条件はない。standard SMS 拡張は別項目。 |
| 追加の実行時条件があるか | ある | SMS read permission、WebOTP format message、intended recipient ではないこと、domain verification、3 時間以内、exempted app ではないこと。 |
| Compat Change ID が関係するか | WebOTP 側では確認できず | standard/generic SMS 側には `SmsManager.FILTER_GENERIC_OTP = 437043173L` があるが、これは targetSdkVersion 37 側の別項目。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [x] OS update / all apps on Android 17 regardless of targetSdkVersion
- [ ] targetSdkVersion >= 37 on Android 17+
- [ ] targetSdkVersion >= 37, with additional runtime conditions
- [ ] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] Unknown / 追加根拠が必要

必要な実行時条件:
- Androidバージョン: Android 17 以上。
- targetSdkVersion: WebOTP format messages への追加保護では条件なし。
- 端末・形態: 公式文書からは device / form factor 条件は確認できない。
- 権限・API・コンポーネント条件: app が SMS messages を読む permission を持つこと、WebOTP format message、intended recipient ではないこと、domain verification により recipient が判定されること、`SMS_RECEIVED_ACTION` broadcast または SMS provider query 経路を使うこと。
- アプリ・プロセス状態の条件: SMS 受信後 3 時間以内に、対象 app が WebOTP message を programmatically read しようとする場合。

Compat framework:
- Change ID: WebOTP all-apps 側では確認できず
- 変更名: なし
- 既定状態: compat framework では確認できず
- 補足: `SmsManager.FILTER_GENERIC_OTP = 437043173L` は `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.CINNAMON_BUN)` で、standard/generic SMS protection の targetSdkVersion 37 側に関係する evidence として扱う。

分類信頼度:
- Medium

<a id="適用条件applicability"></a>

#### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

##### OS アップデート時の挙動

- Android 17 に OS アップデートしただけで適用されるか: Yes / Conditional。
- targetSdkVersion に依存しない根拠: 公式文書は all apps ページに掲載し、WebOTP protection は target API level に関係なく適用されると説明している。確認済み WebOTP API surface に targetSdkVersion ゲートは見つからない。
- Android 16 以前での挙動: 公式文書は、以前は主に SMS Retriever format messages が保護対象だったと説明している。Android 17 diff では WebOTP subtype / domain verification query / trusted package extra が追加されている。

<a id="targetsdkversion-37-以上での挙動targetsdkversion-37-behavior"></a>

##### targetSdkVersion 37 以上での挙動

- targetSdkVersion 37 以上で適用されるか: WebOTP protection では targetSdkVersion 37 は必要条件ではない。
- Android 17 / targetSdkVersion 36: WebOTP format message について、intended recipient / trusted app でなければ 3 時間 access できない想定。
- Android 17 / targetSdkVersion 37: WebOTP protection に加えて、standard/generic SMS protection の別 Behavior Change も確認が必要。
- opt-out / temporary override の有無: 一般 app 向け opt-out は確認できない。exempted app categories と trusted package 判定がある。

<a id="その他の条件other-conditions"></a>

##### その他の条件

- 端末・形態: 公式文書からは条件なし。
- permission: app が SMS messages を読む permission を持つ場合に関係する。SMS permission がなければ従来通り SMS は読めない。
- API usage: `SMS_RECEIVED_ACTION` broadcast、`Telephony.Sms` provider query、WebOTP format message、SMS Retriever API、SMS User Consent API。
- exemption: system apps、role holders、`RECEIVE_SENSITIVE_NOTIFICATIONS` holders、carrier privileged apps、companion device associated apps、`OP_READ_OTP_SMS` allowed packages などが trusted 判定に含まれる。

#### 開発者影響

影響を受ける可能性がある app:
- SMS inbox、SMS provider、`SMS_RECEIVED_ACTION` broadcast から OTP を直接抽出しているアプリ。
- ログイン、サインアップ、本人確認、決済、アカウント復旧などで OTP 自動入力を行うアプリ。
- WebOTP format message を受信するが、その domain の intended recipient ではないアプリ。

影響が限定的な app:
- SMS を直接読まないアプリ。
- SMS Retriever API または SMS User Consent API に移行済みのアプリ。
- WebOTP message の intended recipient として domain verification で判定されるアプリ。
- trusted / exempted category に該当するシステム、role、companion、carrier privileged などのアプリ。

ユーザー影響:
- OTP 自動入力が 3 時間以内に動作せず、手入力が必要になる可能性がある。
- SMS inbox から直接 OTP を読んでいた補助アプリや認証連携が失敗する可能性がある。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-paypay--line--メルカリのような-sms-認証ログイン"></a>

##### 例1: PayPay / LINE / メルカリのような SMS 認証ログイン

- 具体サービス例: PayPay、LINE、メルカリ、Yahoo! JAPAN ID など、SMS OTP をログイン・本人確認に使うサービス。
- 影響を受ける実装パターン: WebOTP format message を SMS inbox / `SMS_RECEIVED_ACTION` / SMS provider から直接読み、intended recipient 判定に頼らず OTP を抽出する実装。
- 発生条件: Android 17 で WebOTP message の intended recipient ではないアプリが、受信後 3 時間以内に SMS を programmatically read しようとする場合。
- ユーザーに見える症状: OTP 自動入力が出ない、ログイン時に SMS を手入力する必要がある、認証 timeout が増える可能性。
- 技術的に起きていること: WebOTP subtype / domain verification / trusted package 判定により、対象外アプリへの broadcast と provider query が一時的に制限される。
- 推奨対応シーン: SMS 本文を直接読む OTP helper、認証 SDK、旧式の auto-fill fallback を持つログイン画面。
- 検証観点: WebOTP format、domain verification、intended recipient、3 時間以内 / 以後、SMS Retriever / User Consent API への移行状態。
- 根拠: 公式文書の WebOTP protection、`TextClassifier.TYPE_SMS_WEB_OTP`、`Telephony.Sms.OTP_SUBTYPE_WEB_OTP`、`DomainVerificationManager`、`SmsManager.isAppTrustedForSmsOtp()`。
- Confidence（信頼度）: Medium。runtime enforcement 本体は Telephony provider / module 側の追加確認が必要。
- 注意: 上記サービスで発生確認した事実ではない。実際の影響は SMS 文面形式、domain verification、OTP 取得 API に依存する。

<a id="例2example-2-銀行--証券--クレジットカードアプリの本人確認-sms"></a>

##### 例2: 銀行 / 証券 / クレジットカードアプリの本人確認 SMS

- 具体サービス例: 三井住友銀行、楽天銀行、SBI証券、楽天カードなどの SMS 本人確認フロー。
- 影響を受ける実装パターン: 自社アプリ以外の補助アプリや連携 SDK が SMS read permission を使って OTP を抽出する実装。
- 発生条件: Android 17 で WebOTP message の intended recipient ではない caller が、受信直後に SMS provider query または broadcast から OTP を取得しようとする場合。
- ユーザーに見える症状: SMS が届いているのに自動入力されない、認証補助アプリだけが OTP を読めない可能性。
- 技術的に起きていること: trusted / exempted category ではないアプリに対し、OTP SMS の programmatic access が 3 時間遅延される。
- 推奨対応シーン: 金融・決済系の SMS OTP 自動入力、端末移行時認証、アカウント復旧。
- 検証観点: default SMS app / companion app / role holder 例外、SMS Retriever API、SMS User Consent API、手入力 fallback。
- 根拠: 公式文書の exempted app 説明と `SmsManager.getSmsOtpTrustedPackages()` / `OP_READ_OTP_SMS` evidence。
- Confidence（信頼度）: Medium。
- 注意: 上記サービスで発生確認した事実ではない。金融サービスの実装は公開情報だけでは判断できないため、実アプリ検証が必要。

<a id="顧客向け説明customer-facing-explanation"></a>

#### 顧客向け説明

Android 17 では、OTP を含む SMS の保護が WebOTP format messages にも拡張されます。SMS を読む permission があるアプリでも、domain verification でその WebOTP message の intended recipient ではないと判断される場合、受信後 3 時間は `SMS_RECEIVED_ACTION` broadcast が配信されず、SMS provider query でも対象 message が filtered されます。

OTP を SMS 本文から直接抽出している実装は、ログインや本人確認の自動入力に影響する可能性があります。継続して OTP 取得を行う場合は、SMS Retriever API または SMS User Consent API への移行を検討してください。targetSdkVersion 37 以上では standard SMS messages にも別の保護が適用されるため、WebOTP と standard SMS を分けて検証する必要があります。

### 対応と検証

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

開発者向け対応候補:
- SMS を直接読んで OTP を抽出している箇所、`SMS_RECEIVED_ACTION` receiver、`Telephony.Sms` provider query の利用を棚卸しする。
- SMS Retriever API または SMS User Consent API へ移行する。
- WebOTP / SMS Retriever / standard SMS format を分けて Android 17 で検証する。
- WebOTP を使う場合、domain verification と intended recipient の状態を確認する。
- targetSdkVersion 37 以上では standard SMS protection の別項目も合わせて検証する。

<a id="テスト観点test-matrix"></a>

#### 検証観点

| 端末 OS | targetSdkVersion | 条件 | 期待挙動 |
| --- | --- | --- | --- |
| Android 16 | 36 | WebOTP format message / SMS read app | baseline。公式文書上、主保護対象は SMS Retriever format messages。 |
| Android 17 | 36 | WebOTP format message / intended recipient ではない / 受信後 3 時間以内 | `SMS_RECEIVED_ACTION` broadcast withheld、SMS provider query filtered の想定。 |
| Android 17 | 37 | WebOTP format message / intended recipient ではない / 受信後 3 時間以内 | targetSdkVersion 36 と同じ WebOTP protection に加え、standard SMS protection も別途確認する。 |
| Android 17 | 37 | SMS Retriever API または SMS User Consent API 使用 | 直接 SMS read に依存しない flow として検証する。 |

<a id="未解決事項open-questions"></a>

#### 未解決事項

- `SMS_RECEIVED_ACTION` broadcast withholding の正確な実装箇所。
- SMS provider query filtering と 3 時間 delay の exact implementation。
- WebOTP domain parser / TextClassifier model 側の exact behavior。
- Telephony provider / module 側の release flag default。

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

ページタイトル:
- Behavior changes: all apps

ページ URL:
- https://developer.android.com/about/versions/17/behavior-changes-all

ページ種別:
- all apps

セクションタイトル:
- SMS OTP protection

検証対象の原文:
- Beginning with Android 17, Android is expanding its protection for SMS messages containing one-time passwords.
- In previous versions, protection was primarily focused on SMS Retriever format messages.
- Beginning with Android 17, protection is also applied to WebOTP format messages.
- If an app can read SMS messages but is not the intended recipient of a WebOTP message, as determined by domain verification, the message is not accessible to the app until three hours after receipt.
- During the delay, `SMS_RECEIVED_ACTION` broadcast is withheld and SMS provider database queries are filtered.
- This change applies to all apps, regardless of target API level.
- Certain apps, such as the default SMS assistant app and connected device companion apps, are exempted.
- Apps that rely on reading SMS messages for OTP extraction should transition to SMS Retriever or SMS User Consent APIs.
- If an app targets Android 17 / API level 37 or higher, the protection is also extended to standard SMS messages; that targetSdkVersion 37 behavior is documented separately.

<a id="解釈interpretation"></a>

##### 解釈

この変更は、OTP を含む SMS をアプリが直接読む経路を制限する privacy / security behavior change である。Android 17 では、従来の SMS Retriever format message に加えて WebOTP format message も、intended recipient ではないアプリから 3 時間隠される。

All apps ページ上の変更として WebOTP format messages への保護が targetSdkVersion に依存しない点が重要である。Android 17 / targetSdkVersion 36 のままでも、SMS read permission を持ち、WebOTP message の intended recipient ではないアプリは、3 時間以内に broadcast / provider query から message を読めない可能性がある。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

##### チェックアウト状態

確認コマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list android-17.0.0_r1
```

結果:
- `frameworks-base` の `status --short` は空で、未コミット変更 は確認されなかった。
- `android-16.0.0_r4` tag は存在する。
- `android-17.0.0_r1` tag は存在する。

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

確認した主なファイル:
- `core/java/android/view/textclassifier/TextClassifier.java`
- `core/java/android/provider/Telephony.java`
- `core/java/android/content/pm/verify/domain/DomainVerificationManager.java`
- `core/res/AndroidManifest.xml`
- `core/java/android/view/flags/view_flags.aconfig`
- `telephony/java/android/telephony/SmsManager.java`
- `core/java/android/app/AppOpsManager.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 16 の基準挙動（baseline） | Android 17 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `TextClassifier.TYPE_SMS_WEB_OTP` | なし | `@FlaggedApi(android.view.flags.Flags.FLAG_REDACT_WEB_OTP_SMS_API)` 付きで `sms_web_otp` entity type が追加 | WebOTP SMS を OTP subtype として分類する framework API surface |
| `TextClassifier.EXTRA_OTP_TRUSTED_PACKAGES` | なし | OTP を受信 / view できる trusted packages の extra が追加 | classifier が intended / trusted recipient 情報を返すための surface |
| `Telephony.Sms.OTP_SUBTYPE_WEB_OTP` | なし | `OTP_SUBTYPE_WEB_OTP = 2 << OTP_SUBTYPE_SHIFT` が追加 | SMS provider の OTP metadata に WebOTP subtype を表現できる |
| `Telephony.ReadRestriction.appendReadRestrictionToQuery()` | なし | caller が restricted messages を読めない場合、`read_restriction` bit を使って query に filter を追加できる helper が追加 | 公式文書の provider query filtering と対応する framework helper。ただし OTP 専用 enforcement 本体は provider 側確認が必要 |
| `DomainVerificationManager.getVerifiedOwnersForDomain()` | なし | `QUERY_DOMAIN_VERIFICATION` permission 下で verified owners を返す SystemApi が追加 | 公式文書の「domain verification により intended recipient を判定」に対応する API |
| `AndroidManifest.xml` / `QUERY_DOMAIN_VERIFICATION` | なし | `signature|module` permission として追加され、ExtService / internal packages 用と説明される | domain verification query を内部 / module component に限定する gate |
| `SmsManager.getSmsOtpTrustedPackages()` | 既存の OTP trusted package 判定がある | system apps、role holders、`RECEIVE_SENSITIVE_NOTIFICATIONS` holders、carrier privileged apps、companion device associations、`OP_READ_OTP_SMS` allowed packages を trusted として集約 | 公式文書の exempted apps / connected device companion apps と対応する判定 surface |
| `SmsManager.isAppTrustedForSmsOtp()` | 既存の per-app trusted 判定がある | package 単位で OTP SMS を読める trusted app かを判定 | broadcast / provider 側 enforcement が呼び出す候補になる trusted-app helper |
| `AppOpsManager.OP_READ_OTP_SMS` | あり | OTP SMS を読むための app op として利用される | trusted package 判定で app op exemption を表現する |

<a id="実装-pathruntime-path"></a>

<a id="実装-path"></a>

##### 実装経路

公式文書と AOSP 根拠 から推定できる path:
1. SMS が受信され、TextClassifier / Telephony 側で OTP かつ WebOTP subtype と判定される。
2. WebOTP message の domain に対して `DomainVerificationManager.getVerifiedOwnersForDomain()` などで verified owner / intended recipient が判定される。
3. `SmsManager.getSmsOtpTrustedPackages()` / `isAppTrustedForSmsOtp()` により、default SMS / assistant / companion device / carrier privileged / app op allowed などの trusted packages が判定される。
4. intended recipient または trusted package ではない app について、受信後 3 時間は `SMS_RECEIVED_ACTION` broadcast が withheld され、SMS provider query が filtered される。
5. 3 時間後、対象 message が利用可能になる。

上記のうち 1-3 の framework API surface は確認済み。4-5 の exact enforcement は Telephony provider / module 側の追加調査が必要。

<a id="差分確認diff-review"></a>

##### 差分確認

確認コマンド:

```bash
git -C frameworks-base diff android-16.0.0_r4 android-17.0.0_r1 -- \
  core/java/android/view/textclassifier/TextClassifier.java \
  core/java/android/provider/Telephony.java \
  core/java/android/content/pm/verify/domain/DomainVerificationManager.java \
  core/res/AndroidManifest.xml \
  telephony/java/android/telephony/SmsManager.java
```

確認結果:
- `TextClassifier.TYPE_SMS_WEB_OTP` と `EXTRA_OTP_TRUSTED_PACKAGES` が追加された。
- `Telephony.Sms.OTP_SUBTYPE_WEB_OTP` が追加された。
- `Telephony.ReadRestriction` helper が追加され、restricted message を読めない caller の query に filter を追加できるようになった。
- `DomainVerificationManager.getVerifiedOwnersForDomain()` と `QUERY_DOMAIN_VERIFICATION` permission が追加された。
- `SmsManager` には trusted OTP SMS package 判定があり、system apps、role holders、`RECEIVE_SENSITIVE_NOTIFICATIONS` holders、carrier privileged apps、companion device associations、`OP_READ_OTP_SMS` allowed packages を扱う。

差分解釈:
- Source diff type: added behavior / added API surface / changed condition の evidence。
- Behavior Change を支える evidence: WebOTP subtype、domain verification、trusted package 判定、provider query filtering helper が Android 17 tag に存在する。
- 分類を支える evidence: WebOTP all-apps path に targetSdkVersion ゲートは確認できず、公式文書も all apps / regardless of target API level と説明している。

<a id="関連しない--除外した-path"></a>

##### 関連しない / 除外した経路

- `SmsManager.FILTER_GENERIC_OTP = 437043173L` は `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.CINNAMON_BUN)` の compat ChangeId であり、standard/generic SMS protection の targetSdkVersion 37 側に関係する。本 all-apps WebOTP 項目とは分離する。
- `Telephony.ReadRestriction` は RCS restricted message 用の API も含むため、すべてを WebOTP evidence として扱わない。本項目では provider query filtering の helper として関係する範囲だけを参照する。

### 調査情報と参照

<a id="基本情報metadata"></a>

#### 基本情報

<a id="調査対象-android-バージョンandroid-versions"></a>

##### 調査対象 Android バージョン

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

以前の targetSdkVersion:
- 36

対象 targetSdkVersion:
- 37

<a id="behavior-change-文書behavior-change-source"></a>

<a id="behavior-change-文書"></a>

##### 挙動変更の公式文書

文書:
- https://developer.android.com/about/versions/17/behavior-changes-all

関連文書:
- https://developer.android.com/reference/android/provider/Telephony.Sms.Intents#SMS_RECEIVED_ACTION
- https://developer.android.com/reference/android/provider/Telephony.Sms
- https://developer.android.com/identity/sms-retriever
- https://developers.google.com/identity/sms-retriever/user-consent/overview
- https://developer.android.com/about/versions/17/behavior-changes-17#sms-otp-protection

セクション:
- SMS OTP protection

ページ種別:
- Behavior changes: all apps

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-18

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

理由:
- 公式文書と一致する WebOTP / domain verification / trusted packages の AOSP API surface は確認できた。
- `frameworks-base` 上で targetSdkVersion ゲートは WebOTP all-apps path には見つからない。
- ただし `SMS_RECEIVED_ACTION` broadcast withholding、SMS provider query filtering、3 時間 delay の実装本体は Telephony provider / module 側にまたがるため、この checkout だけでは完全な runtime enforcement を確認できない。

### 所有者の判断

<a id="人間の判断欄human-decision"></a>


最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date-1"></a>

##### 調査日

- 2026-08-22

<a id="公式ドキュメント再確認original-documentation-recheck"></a>

##### 公式ドキュメント再確認

- Android 17 の all-apps / target Behavior Change ページを再取得し、このレポートが参照する公式 section の掲載と適用範囲を再確認した。
- 公式ページの最終更新表示: all-apps / target: 2026-08-14 UTC。
- Android 17 compat framework 一覧は 2026-08-22 時点でも HTTP 404 のため、公式 Behavior Change 文書と AOSP annotation / gate を正とした。
- 既存の引用は短い要約として扱い、適用条件は公式ページ種別と AOSP gate の両方で再評価した。

<a id="aosp-証拠ワークスペースaosp-evidence-workspaces"></a>

##### AOSP 証拠ワークスペース


###### `platform/frameworks/base`

- AOSPプロジェクト: `platform/frameworks/base`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/base`
- チェックアウト先: `frameworks-base/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-16.0.0_r4` / `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較先タグ / 解決済みコミット: `android-17.0.0_r1` / `94b4c163b7dfe5ce3607f7bb8456f9573f7de57d`
- 比較コマンド: `git -C frameworks-base diff --no-renames --name-only android-16.0.0_r4 android-17.0.0_r1`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


<a id="ソース文脈差分解釈の再確認source-context-reviewed--diff-interpretation"></a>

##### ソース文脈・差分解釈の再確認

- 各 official remote で Android 16 / 17 の最新通常リリースタグが `android-16.0.0_r4` / `android-17.0.0_r1` のままであることを確認した。
- 上表の project-level `--name-only` 比較を再実行し、既存本文の path / symbol 別 source context、gate、追加・削除・条件変更・既定値変更・差分なしの解釈を再確認した。
- タグと解決済み commit が既存調査の比較対象から変わっていないため、本文の evidence record を別タグへ機械的に置換していない。
- 実機 Observed は新規実施していない。既存の「未実施」「未確認」および不足根拠はそのまま維持した。

<a id="事実facts"></a>

##### 事実

- `android-16.0.0_r4` と `android-17.0.0_r1` は 2026-08-22 時点の最新通常リリースタグである。
- 上表に再検証時の working tree 状態を記録し、official remote、両タグ、解決済み commit を確認した。展開中または dirty の working tree は根拠に使用していない。
- 公式 section と AOSP evidence の比較 pair は一致している。

<a id="観察observations"></a>

##### 観察

- 最新タグが変わっていないため、今回の再検証で既存の source diff 解釈を変更する新しい AOSP tag evidence は生じなかった。
- report 内に残る Medium / Low confidence、OEM / Mainline / QPR 条件、未確認の module enforcement は解消したものとして扱わない。

<a id="仮説hypotheses"></a>

##### 仮説

- 新しい仮説は追加しない。既存本文で仮説または可能性として記載した事項は、実機・製品 build・未確認 module の evidence が得られるまで事実へ昇格しない。

<a id="結論conclusions"></a>

##### 調査上の結論

- 既存本文の主分類、confidence、対応候補を維持する。既存の不足根拠がある場合はその制約も維持する。
- 全件再検証の横断記録は [`android17/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 17 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/all/privacy/sms-otp-protection-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

#### 対象

Android 17 Behavior Change

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

以前の targetSdkVersion:
- 36

対象 targetSdkVersion:
- 37

<a id="早見マトリクス"></a>

#### 早見表

| シナリオ | 影響 |
| --- | --- |
| Android 17 / targetSdkVersion 36 | WebOTP format message は intended recipient ではない app から 3 時間 access できない想定。 |
| Android 17 / targetSdkVersion 37 | WebOTP protection に加え、standard SMS protection の別条件も発生する可能性がある。 |
| Android 17 / targetSdkVersion 37 + 必須条件 | `SMS_RECEIVED_ACTION` broadcast withheld、SMS provider query filtered、3 時間後に利用可能と公式文書は説明。 |

<a id="テストマトリクス"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 16 | 36 | Android 16 baseline。公式文書上、主保護対象は SMS Retriever format messages。 |
| Android 17 | 36 | WebOTP format message は intended recipient ではない app から 3 時間 access できない想定。 |
| Android 17 | 37 | WebOTP protection と standard SMS protection の両方を分けて確認する。 |

#### 顧客向け説明

Android 17 では、OTP を含む SMS の保護が WebOTP format messages にも拡張されます。SMS を読む permission があるアプリでも、domain verification でその WebOTP message の intended recipient ではないと判断される場合、受信後 3 時間は `SMS_RECEIVED_ACTION` broadcast が配信されず、SMS provider query でも対象 message が filtered されます。

OTP を SMS 本文から直接抽出している実装は、SMS Retriever API または SMS User Consent API への移行を検討してください。

<a id="根拠evidence"></a>

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-all
- 検証対象の原文: Android 17 から WebOTP format messages にも SMS OTP protection が適用され、intended recipient ではない app では受信後 3 時間まで access できない。
- AOSP ファイル: `core/java/android/view/textclassifier/TextClassifier.java`, `core/java/android/provider/Telephony.java`, `core/java/android/content/pm/verify/domain/DomainVerificationManager.java`, `telephony/java/android/telephony/SmsManager.java`, `core/res/AndroidManifest.xml`
- AOSP ソース文脈: WebOTP subtype、trusted package extra、domain verification query、OTP trusted package 判定、provider query filtering helper を確認。
- 差分解釈: added behavior / added API surface / changed condition の evidence。
- ゲート結論: WebOTP all-apps path に targetSdkVersion ゲートは確認できない。broadcast withholding / 3 時間 delay の exact enforcement は Telephony provider / module 側の追加確認が必要。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](sms-otp-protection.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
