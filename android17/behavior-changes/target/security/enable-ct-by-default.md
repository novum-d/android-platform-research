

# CT のデフォルト有効化

## 結論と対応

Android17/target37以上ではplatform TLSのCTが既定で有効になる。NSCでuser CAまたは@raw trust anchorを指定した構成は明示CT設定がなければ既定検証が無効になるため、private CA/PKIがCT非対応というだけで一律に接続失敗とは扱わない。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 公開CAのTLS chainとCT適合を確認する。
- NSCのsystem/user/@raw anchor、明示CT enabled/disabled、domain継承、debug-overridesを個別に確認する。

### 主な未確認・制約

- 実TLS handshake・CT log/DNS/時刻・独自network SDKの信頼managerは未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- platform trust manager/NSCを使うTLS、target37以上、明示certificateTransparency設定とanchor source。
- 同じbuilderでは明示CT設定→local user/@resource disableCT→parent→defaultの順。親や子domainの設定は継承規則に従う。

### OS更新・targetSdkVersion・Compat条件

Conscrypt NetworkSecurityConfig.DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY407952621/@EnabledAfter(BAKLAVA)。XmlConfigSource.parseCertificatesEntry、Builder.getCertificateTransparencyVerificationRequired。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 公開CAのTLS chainとCT適合を確認する。
- NSCのsystem/user/@raw anchor、明示CT enabled/disabled、domain継承、debug-overridesを個別に確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4/target36は407952621のdefault無効でCTは明示opt-inを基本とする。同タグにdefault gateとfeature flagは既にあり、CT機構自体が17初追加ではない。
- 比較先・旧target（36）の期待挙動: Android17/target36は407952621のdefault無効。明示certificateTransparency=trueやdomain継承で有効になる場合は別条件。
- 比較先・新target（37）の期待挙動: Android17/target37はCT default有効。ただしlocal明示設定、user/@resource anchorによるdisableCT、parent継承を順に評価するのでprivate CA一律失敗とはしない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 実TLS handshake・CT log/DNS/時刻・独自network SDKの信頼managerは未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Enable CT by default](https://developer.android.com/about/versions/17/behavior-changes-17#ct-default)
- 検証対象の説明: target37以上ではCTが既定有効。NSCでglobal/per-domain opt-outとcustom trust-anchorの評価例外がある。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/external/conscrypt` / `nsc/src/android/security/net/config/NetworkSecurityConfig.java` — `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY / Builder.getCertificateTransparencyVerificationRequired`。target37のCT既定値と、local明示設定→local disableCT anchor→parent→defaultという優先順を確認する本体。
- `platform/external/conscrypt` / `nsc/src/android/security/net/config/XmlConfigSource.java` — `parseCertificateTransparency / parseCertificatesEntry`。NSCの明示CT設定を読み込み、user/@resource anchorへdisableCT=true、systemへfalseを割り当てる入口。private CA一律失敗の一般化を否定する根拠。
- `platform/external/conscrypt` / `nsc/src/android/security/net/config/CertificatesEntryRef.java` — `disableCT`。信頼元ごとのCT無効化policyをBuilderへ渡す参照。証明書の種類とCT policyが別層であることを確認。
- `platform/external/conscrypt` / `nsc/src/android/security/net/config/TrustAnchor.java` — `certificate / overridesPins`。個別trust anchorは証明書とpin overrideを持ち、disableCTは持たない。CT例外をこのclassだけの属性と説明しないために除外確認。
- `platform/external/conscrypt` / `nsc/src/android/security/net/config/RootTrustManager.java` — `getNetworkSecurityPolicy`。host/domain設定を利用するroot trust managerからConscrypt向けpolicyを取り出す接続点。NSCの既定値をTLS検証へ結び付ける。
- `platform/external/conscrypt` / `nsc/src/android/security/net/config/NetworkSecurityTrustManager.java` — `setNetworkSecurityPolicy / checkServerTrusted`。Conscrypt delegateへpolicyを渡してserver chain検証を行う。実ネットワークでのCT log/時刻等の成功は未観測。

### 差分解釈

Android 16側の該当pathを明示diffし、Android 17で追加または更新された条件と比較した。

比較元で確認した挙動: Android16r4/target36は407952621のdefault無効でCTは明示opt-inを基本とする。同タグにdefault gateとfeature flagは既にあり、CT機構自体が17初追加ではない。

Android 17 r1 → r2で再確認した点: NSCがConscryptへ移管、certificateTransparencyDefaultEnabled flag撤去。user/@resource disableCT・明示設定優先はr2でも確認。TrustAnchor自体はdisableCTを持たず、CertificatesEntryRef/Builderでpolicyを決める。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「Conscrypt NetworkSecurityConfig.DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY407952621/@EnabledAfter(BAKLAVA)。XmlConfigSource.parseCertificatesEntry、Builder.getCertificateTransparencyVerificationRequired。」であり、分類 `TARGET_SDK_37_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

実TLS handshake・CT log/DNS/時刻・独自network SDKの信頼managerは未検証。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android17/target37以上ではplatform TLSのCTが既定で有効になる。NSCでuser CAまたは@raw trust anchorを指定した構成は明示CT設定がなければ既定検証が無効になるため、private CA/PKIがCT非対応というだけで一律に接続失敗とは扱わない。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [CT のデフォルト有効化の要約](../../../summaries/target/security/enable-ct-by-default-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/external/conscrypt`

- 公式リモートURL: https://android.googlesource.com/platform/external/conscrypt
- チェックアウト先: `tmp/aosp-checkouts/Conscrypt`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `771401e90ac8728487b599e5b87e0628ed528ea0`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `5cf7a620f867e90ff22a5f0c0ec93cccc655e30d`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/Conscrypt diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- nsc/src/android/security/net/config/NetworkSecurityConfig.java
diff -u /tmp/revalidation17logs/882901968ba3.android-16.0.0_r4.old /tmp/revalidation17logs/882901968ba3.r2
git -C frameworks-base show android-16.0.0_r4:packages/NetworkSecurityConfig/platform/src/android/security/net/config/NetworkSecurityConfig.java
diff -u /tmp/revalidation17logs/882901968ba3.android-17.0.0_r1.old /tmp/revalidation17logs/882901968ba3.r2
git -C frameworks-base show android-17.0.0_r1:packages/NetworkSecurityConfig/platform/src/android/security/net/config/NetworkSecurityConfig.java
git -C tmp/aosp-checkouts/Conscrypt diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- nsc/src/android/security/net/config/XmlConfigSource.java
diff -u /tmp/revalidation17logs/580038bb9b47.android-16.0.0_r4.old /tmp/revalidation17logs/580038bb9b47.r2
git -C frameworks-base show android-16.0.0_r4:packages/NetworkSecurityConfig/platform/src/android/security/net/config/XmlConfigSource.java
diff -u /tmp/revalidation17logs/580038bb9b47.android-17.0.0_r1.old /tmp/revalidation17logs/580038bb9b47.r2
git -C frameworks-base show android-17.0.0_r1:packages/NetworkSecurityConfig/platform/src/android/security/net/config/XmlConfigSource.java
git -C tmp/aosp-checkouts/Conscrypt diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- nsc/src/android/security/net/config/CertificatesEntryRef.java
diff -u /tmp/revalidation17logs/3d31fea62750.android-16.0.0_r4.old /tmp/revalidation17logs/3d31fea62750.r2
git -C frameworks-base show android-16.0.0_r4:packages/NetworkSecurityConfig/platform/src/android/security/net/config/CertificatesEntryRef.java
diff -u /tmp/revalidation17logs/3d31fea62750.android-17.0.0_r1.old /tmp/revalidation17logs/3d31fea62750.r2
git -C frameworks-base show android-17.0.0_r1:packages/NetworkSecurityConfig/platform/src/android/security/net/config/CertificatesEntryRef.java
git -C tmp/aosp-checkouts/Conscrypt diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- nsc/src/android/security/net/config/TrustAnchor.java
diff -u /tmp/revalidation17logs/e20de7bea0a1.android-16.0.0_r4.old /tmp/revalidation17logs/e20de7bea0a1.r2
git -C frameworks-base show android-16.0.0_r4:packages/NetworkSecurityConfig/platform/src/android/security/net/config/TrustAnchor.java
diff -u /tmp/revalidation17logs/e20de7bea0a1.android-17.0.0_r1.old /tmp/revalidation17logs/e20de7bea0a1.r2
git -C frameworks-base show android-17.0.0_r1:packages/NetworkSecurityConfig/platform/src/android/security/net/config/TrustAnchor.java
git -C tmp/aosp-checkouts/Conscrypt diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- nsc/src/android/security/net/config/NetworkSecurityTrustManager.java
diff -u /tmp/revalidation17logs/99431d46c4b7.android-16.0.0_r4.old /tmp/revalidation17logs/99431d46c4b7.r2
git -C frameworks-base show android-16.0.0_r4:packages/NetworkSecurityConfig/platform/src/android/security/net/config/NetworkSecurityTrustManager.java
diff -u /tmp/revalidation17logs/99431d46c4b7.android-17.0.0_r1.old /tmp/revalidation17logs/99431d46c4b7.r2
git -C frameworks-base show android-17.0.0_r1:packages/NetworkSecurityConfig/platform/src/android/security/net/config/NetworkSecurityTrustManager.java
git -C tmp/aosp-checkouts/Conscrypt diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- nsc/src/android/security/net/config/RootTrustManager.java
diff -u /tmp/revalidation17logs/f303652f1cf4.android-16.0.0_r4.old /tmp/revalidation17logs/f303652f1cf4.r2
git -C frameworks-base show android-16.0.0_r4:packages/NetworkSecurityConfig/platform/src/android/security/net/config/RootTrustManager.java
diff -u /tmp/revalidation17logs/f303652f1cf4.android-17.0.0_r1.old /tmp/revalidation17logs/f303652f1cf4.r2
git -C frameworks-base show android-17.0.0_r1:packages/NetworkSecurityConfig/platform/src/android/security/net/config/RootTrustManager.java
```

#### `platform/frameworks/base`

- 公式リモートURL: https://android.googlesource.com/platform/frameworks/base
- チェックアウト先: `frameworks-base`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `008444ab4b0b846a884dcbe6de97d8d5cd4e7451`
- 旧比較先タグ・解決済みコミット: `android-17.0.0_r1` → `94b4c163b7dfe5ce3607f7bb8456f9573f7de57d`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C frameworks-base show android-16.0.0_r4:packages/NetworkSecurityConfig/platform/src/android/security/net/config/NetworkSecurityConfig.java
git -C frameworks-base show android-17.0.0_r1:packages/NetworkSecurityConfig/platform/src/android/security/net/config/NetworkSecurityConfig.java
git -C frameworks-base show android-16.0.0_r4:packages/NetworkSecurityConfig/platform/src/android/security/net/config/XmlConfigSource.java
git -C frameworks-base show android-17.0.0_r1:packages/NetworkSecurityConfig/platform/src/android/security/net/config/XmlConfigSource.java
git -C frameworks-base show android-16.0.0_r4:packages/NetworkSecurityConfig/platform/src/android/security/net/config/CertificatesEntryRef.java
git -C frameworks-base show android-17.0.0_r1:packages/NetworkSecurityConfig/platform/src/android/security/net/config/CertificatesEntryRef.java
git -C frameworks-base show android-16.0.0_r4:packages/NetworkSecurityConfig/platform/src/android/security/net/config/TrustAnchor.java
git -C frameworks-base show android-17.0.0_r1:packages/NetworkSecurityConfig/platform/src/android/security/net/config/TrustAnchor.java
git -C frameworks-base show android-16.0.0_r4:packages/NetworkSecurityConfig/platform/src/android/security/net/config/NetworkSecurityTrustManager.java
git -C frameworks-base show android-17.0.0_r1:packages/NetworkSecurityConfig/platform/src/android/security/net/config/NetworkSecurityTrustManager.java
git -C frameworks-base show android-16.0.0_r4:packages/NetworkSecurityConfig/platform/src/android/security/net/config/RootTrustManager.java
git -C frameworks-base show android-17.0.0_r1:packages/NetworkSecurityConfig/platform/src/android/security/net/config/RootTrustManager.java
```

## 所有者の判断

最終優先度:
- 人間による判断が必要

最終影響度:
- 人間による判断が必要

リリース判断:
- 人間による判断が必要

顧客連絡の優先度:
- 人間による判断が必要

判断（Decision）:
- 人間による判断が必要

判断メモ:
- targetSdkVersion 37 対応時に、証明書 / CT 対応確認をどの優先度で顧客へ案内するかを判断する。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_37_CONDITIONAL` → `TARGET_SDK_37_CONDITIONAL`。信頼度: High → High。
- 今回の差分解釈: NSCがConscryptへ移管、certificateTransparencyDefaultEnabled flag撤去。user/@resource disableCT・明示設定優先はr2でも確認。TrustAnchor自体はdisableCTを持たず、CertificatesEntryRef/Builderでpolicyを決める。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、targetSdkVersion 37 以上のアプリで certificate transparency (CT) がデフォルトで有効になる、と公式文書は説明している。Android 16 では CT は利用可能だったが、Network Security Config などでアプリが opt-in する必要があった。

この変更により、公開 TLS 証明書を使う HTTPS 接続で CT 要件を満たさない証明書チェーンがある場合、targetSdkVersion 37 更新後に接続失敗などの互換性影響が発生する可能性がある。特に独自 CA、private PKI、検証環境、証明書発行運用が CT に対応していない場合は確認が必要である。

AOSP では `NetworkSecurityConfig.certificateTransparencyVerificationRequiredDefault()` が `certificateTransparencyDefaultEnabled()` と `CompatChanges.isChangeEnabled(DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY)` を確認して CT のデフォルト状態を決める。`RootTrustManager` / `NetworkSecurityTrustManager` は Conscrypt へ `ConscryptNetworkSecurityPolicy` を渡すコードパスを持つため、platform TLS 証明書検証に接続される。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

#### 最初に確認する対応候補

- アプリの HTTPS / TLS 接続先を棚卸しし、公開証明書チェーンが CT 要件を満たしているか確認する。

- Android 16 で CT に opt-in していないアプリは、Android 17 / targetSdkVersion 37 でデフォルト有効になった場合の接続テストを行う。

- Network Security Config の CT 関連設定、debug-overrides、domain-config、certificate pinning の組み合わせを確認する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- TARGET_SDK_37_CONDITIONAL

公式文書からの初期適用条件判断:
- 公式文書は、targetSdkVersion 37 以上のアプリでは certificate transparency (CT) がデフォルトで有効になると説明している。
- Android 16 では CT は利用可能だったが、アプリが opt-in する必要があったと説明している。
- 追加条件として、TLS / HTTPS 接続、証明書チェーン、CT log 証明、Network Security Config による opt-in / opt-out などが関係する可能性がある。
- AOSP では `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY = 407952621L` が `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` として定義され、targetSdkVersion 37 以上で CT のデフォルト有効化が適用される。

早見表（影響の早見）:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | いいえ | `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY` は `@EnabledAfter(BAKLAVA)` の compat change。 |
| targetSdkVersion 37 以上が必要か | はい | AOSP Change ID が targetSdkVersion 37 以上でデフォルト有効になる。 |
| 追加の実行時条件があるか | はい | platform TLS / HTTPS 証明書検証、CT policy、Network Security Config、証明書チェーンが関係する。 |
| Compat Change ID が関係するか | はい | `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY = 407952621L`。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [ ] targetSdkVersion に関係なく Android 17 の全アプリへ適用
- [ ] Android 17 以上かつ targetSdkVersion 37 以上で適用
- [x] targetSdkVersion 37 以上かつ追加の実行時条件を満たす場合に適用
- [ ] Mainline / Google Play system update に依存
- [ ] API 追加のみであり、挙動変更ではない
- [ ] 未確認 / 追加根拠が必要

必要な実行時条件:
- Android バージョン: Android 17 以上。
- targetSdkVersion: 37 以上。AOSP の `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` で確認。
- 端末 / フォーム ファクタ: 公式抜粋では条件なし。
- 権限 / API / コンポーネント条件: TLS / HTTPS 通信、platform trust manager / Network Security Config、certificate transparency policy。
- アプリ状態 / プロセス条件: アプリがサーバー証明書を検証するネットワーク接続を行う時点。

Compat framework:
- Change ID: `407952621`
- 変更名: `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY`
- 既定状態: targetSdkVersion 36 ではデフォルト無効、targetSdkVersion 37 以上でデフォルト有効。
- テスト時に切り替え可能か: compat change として切り替え可能。

分類信頼度:
- High

分類根拠:
- 公式ドキュメントページ: `behavior-changes-17`
- 検証対象の適用条件文: Android 17 / API level 37 以上を target にするアプリでは CT がデフォルト有効になり、Android 16 では opt-in が必要だった。
- AOSP targetSdk ゲート: `packages/NetworkSecurityConfig/platform/src/android/security/net/config/NetworkSecurityConfig.java` の `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY` が `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`。
- Compat frameworkの項目: `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY = 407952621L`。

<a id="変更内容what-changed"></a>

#### 変更内容

公式文書上の変更点:
- Android 17 / targetSdkVersion 37 以上のアプリでは certificate transparency (CT) がデフォルトで有効になる。
- Android 16 では CT は利用可能だったが、アプリが opt-in する必要があった。
- Network Security Config の CT 関連ドキュメントが参照されているため、アプリの network security policy と TLS 証明書検証に関係する変更と考えられる。

AOSP で確認した点:
- `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY = 407952621L` は `@ChangeId` かつ `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`。
- `certificateTransparencyVerificationRequiredDefault()` は `certificateTransparencyDefaultEnabled()` と `CompatChanges.isChangeEnabled(DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY)` が true の場合にデフォルト true を返す。
- `NetworkSecurityConfig.Builder` の `mCertificateTransparencyVerificationRequired` はデフォルト値として `certificateTransparencyVerificationRequiredDefault()` を使う。
- `RootTrustManager.getNetworkSecurityPolicy()` と `NetworkSecurityConfig.setNetworkSecurityPolicy()` は Conscrypt へ `ConscryptNetworkSecurityPolicy` を渡す。
- `XmlConfigSource` は `certificateTransparency` 要素により Network Security Config 側の明示設定を builder に反映する。

##### 適用条件

公式文書と AOSP 根拠から、Android 17 以上、targetSdkVersion 37 以上、platform の TLS / HTTPS 証明書検証を使う通信に適用される条件付き変更と分類する。

<a id="os-アップデート時の挙動os-update-behavior"></a>

###### OS アップデート時の挙動

- Android 17 にアップデートしただけで適用されるか: いいえ。targetSdkVersion 36 では compat change がデフォルト有効ではない。
- targetSdkVersion に依存しない根拠: なし。AOSP は `@EnabledAfter(BAKLAVA)` を使う。
- Android 16 以前での挙動: 公式文書上、CT は利用可能だがアプリ側の opt-in が必要。AOSP でも Android 17 タグでデフォルト有効化ゲートが追加されている。

<a id="targetsdkversion-37-以上での挙動targetsdkversion-37-behavior"></a>

###### targetSdkVersion 37 以上での挙動

- targetSdkVersion 37 以上で適用されるか: はい。`DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY` が `@EnabledAfter(BAKLAVA)` でデフォルト有効。
- Android 17 以外で targetSdkVersion 37 にした場合の挙動: Android 17 platform の `frameworks-base` 実装に依存する。Android 16 platform では公式文書上 opt-in。
- opt-out / 一時 override の有無: compat change としてテスト時に切り替え可能。Network Security Config の CT 設定により明示的な設定が可能。

<a id="その他の条件other-conditions"></a>

###### その他の条件

- 端末 / フォーム ファクタ: 公式抜粋では条件なし。
- 権限: 公式抜粋では条件なし。通常のネットワーク通信では `INTERNET` permission が関係するが、CT policy 自体のゲートかは未確認。
- API 利用: platform trust manager、Network Security Config、HTTPS / TLS、証明書チェーン検証。
- manifest 属性: `android:networkSecurityConfig` が関係する可能性がある。
- コンポーネント境界: アプリ プロセス、Network Security Config parser、TrustManager / Conscrypt、certificate transparency verification、server certificate chain にまたがる。

#### 影響分析

<a id="影響を受けるアプリaffected-apps"></a>

##### 影響を受けるアプリ

影響を受ける可能性があるアプリ:
- targetSdkVersion 37 へ更新し、platform TLS / HTTPS 通信を行うアプリ。
- CT に対応していない証明書チェーンを使う backend に接続するアプリ。
- 検証環境、社内環境、private PKI、独自 CA、証明書 pinning と CT policy の組み合わせを持つアプリ。
- Network Security Config で CT に明示 opt-in していなかったが、Android 17 でデフォルト有効化の対象になるアプリ。

<a id="影響を受けないアプリnon-affected-apps"></a>

##### 影響を受けないアプリ

影響が限定的または対象外と考えられるケース:
- ネットワーク通信を行わないアプリ。
- platform TLS / HTTPS 証明書検証を使わない通信だけを行うアプリ。ただし独自 TLS stack の扱いは別途確認が必要。
- すべての接続先証明書チェーンが CT 要件を満たしているアプリ。
- Android 16 ですでに CT に opt in しており、接続先が検証済みのアプリ。
- Network Security Config で対象外または opt-out として明示設定されているケース。

#### 顧客影響

##### 影響度

- 人間による判断が必要

※ 最終 severity / priority は人間が判断する。このレポートでは確定しない。

##### ビジネス影響

- ユーザー影響: CT 要件を満たさない証明書を使う endpoint への接続が失敗すると、ログイン、API 通信、決済、コンテンツ取得などが利用できなくなる可能性がある。
- 運用影響: backend 証明書の発行元、CT log inclusion、検証環境 / staging 環境の証明書運用を確認する必要がある可能性がある。
- 開発影響: Network Security Config、証明書 pinning、debug / staging 設定、targetSdkVersion 37 テストを見直す必要がある可能性がある。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-stripe--paypal--firebase-auth-と並行して使う自社-https-api"></a>

##### 例1: Stripe / PayPal / Firebase Auth と並行して使う自社 HTTPS API

- 具体サービス例: Stripe / PayPal 決済、Firebase Auth ログイン、Cloudflare / Fastly 配下の自社 API を同じアプリから呼び出す構成。
- 影響を受ける実装パターン: CT 要件を満たさない公開証明書チェーンを使う endpoint に platform TLS で接続する実装。
- 発生条件: Android 17 / targetSdkVersion 37 で CT がデフォルト有効になり、証明書チェーンが CT policy を満たさない場合。
- ユーザーに見える症状: API 通信失敗、ログイン不能、決済失敗、コンテンツ取得失敗の可能性。
- 技術的に起きていること: platform TLS の certificate transparency policy が default enabled になり、対象 host の公開証明書チェーンが CT 要件を満たさないと handshake が失敗する。
- 開発・運用への影響: 証明書発行、CT log inclusion、証明書更新手順の確認が必要になる可能性。
- 対応候補: 接続先証明書の CT 対応を棚卸しし、Android 16 opt-in または Android 17 環境で事前検証する。
- 根拠: 公式 statement とレポートの期待挙動。
- 信頼度: Medium
- 注意: Stripe / PayPal / Firebase Auth で発生確認した事実ではない。実際のリスクは、アプリが接続する各 host の証明書と Network Security Config に依存する。

<a id="例2example-2-okta--microsoft-entra-id-連携アプリの-staging--private-pki-環境"></a>

##### 例2: Okta / Microsoft Entra ID 連携アプリのステージング / 非公開PKI環境

- 具体サービス例: Okta / Microsoft Entra ID で認証し、その後に private CA の staging API や社内 API へ接続する業務アプリ。
- 影響を受ける実装パターン: public CT log に載らない証明書や private trust anchor を使う接続。
- 発生条件: Android 17 / targetSdkVersion 37 で CT デフォルト ポリシーが staging endpoint にも適用される場合。
- ユーザーに見える症状: 社内検証や beta build でだけ通信失敗する可能性。
- 技術的に起きていること: production IdP への接続は成功しても、アプリ固有の staging / private endpoint で CT policy または Network Security Config の扱いが異なり接続に失敗する。
- 開発・運用への影響: Network Security Config、debug overrides、private PKI 例外条件の確認が必要になる可能性。
- 対応候補: staging証明書運用を見直し、公式CT policyと必要に応じたConscrypt側evidenceから対象外条件を確認する。
- 根拠: 公式 statement、AOSP の CT デフォルト ゲート、Network Security Config の CT policy path。
- 信頼度: Medium
- 注意: Okta / Microsoft Entra ID で発生確認した事実ではない。private CA / user-added CA / debug override の扱いは Network Security Config と証明書設定ごとの確認が必要。

### 対応と検証

<a id="対応候補required-actions"></a>

#### 対応候補

<a id="必須対応must"></a>

##### 必須対応

- アプリの HTTPS / TLS 接続先を棚卸しし、公開証明書チェーンが CT 要件を満たしているか確認する。
- Android 16 で CT に opt-in していないアプリは、Android 17 / targetSdkVersion 37 でデフォルト有効になった場合の接続テストを行う。
- Network Security Config の CT 関連設定、debug-overrides、domain-config、certificate pinning の組み合わせを確認する。
- targetSdkVersion 37 更新前に、デフォルト CT policy と Network Security Config の明示設定を組み合わせて接続テストを行う。

<a id="推奨対応recommended"></a>

##### 対応候補

- staging / QA / internal API endpoint も含め、証明書発行と CT log inclusion の運用を backend / infra owner と確認する。
- CT 検証失敗時のエラーログ、メトリクス、ユーザー向け fallback を整備する。
- Android 16 の opt-in 設定で事前に CT を有効化し、接続先の互換性を早期検証する。

<a id="任意対応optional"></a>

##### 任意対応

- 証明書 pinning を利用している場合、pin 更新手順と CT policy の関係を security review で確認する。
- 独自 TrustManager / TLS stack を使う箇所があれば、platform CT policy の適用有無を別途整理する。

<a id="検証方法verification-method"></a>

#### 検証方法

<a id="検証マトリクスmatrix"></a>

##### 検証マトリクス

| 端末 OS | targetSdkVersion | Compat flag | 期待される挙動 |
| --- | --- | --- | --- |
| Android 16 | 36 | default | 公式文書上、CT は利用可能だがアプリの opt-in が必要。 |
| Android 17 | 36 | default | `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY` はデフォルト無効。CT は明示 opt-in が必要。 |
| Android 17 | 37 | default | 公式文書上、CT がデフォルト有効。CT 要件を満たさない証明書チェーンでは接続影響の可能性。 |
| Android 17 | 36 | force-enabled | `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY` を有効化すると CT デフォルト有効化コードパスを検証できる。 |
| Android 17 | 37 | force-disabled | `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY` を無効化すると CT デフォルト有効化コードパスとの切り分けができる。 |

<a id="手順steps"></a>

##### 手順

- targetSdk 変更: targetSdkVersion 36 と 37 の test build を用意する。
- compat framework command: `adb am compat enable|disable DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY <package>`、または Change ID `407952621` を使って切り替える。
- テスト方法: CT 対応証明書、CT 非対応証明書、staging / private PKI endpoint、Network Security Config の CT 設定あり / なしを分けて HTTPS 接続を確認する。
- 再現手順: Android 17 device / emulator で対象アプリを install し、targetSdkVersion 36 / 37 の両方で同一 endpoint へ接続する。必要に応じて Android 16 opt-in 設定でも比較する。
- 期待結果: targetSdkVersion 37 のアプリでは CT がデフォルト有効になり、CT policy を満たさない証明書チェーンで TLS validation failure が起きる可能性がある。targetSdkVersion 36 ではデフォルトで旧 opt-in path が維持される。

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

ページタイトル:
- Behavior changes: Apps targeting Android 17 or higher

ページ URL:
- https://developer.android.com/about/versions/17/behavior-changes-17

ページ種別:
- Android 17 をターゲットにするアプリ

セクションタイトル:
- Enable CT by default

検証対象の原文:

> If an app targets Android 17 (API level 37) or higher, certificate transparency (CT) is enabled by default. (On Android 16, CT is available but apps had to opt in.)

<a id="解釈interpretation"></a>

##### 解釈

この変更は、Network Security Config / platform TLS validation における certificate transparency のデフォルト ポリシーを、targetSdkVersion 37 以上のアプリで opt-in からデフォルト有効に変える security behavior change である。

アプリ開発者にとって重要なのは、targetSdkVersion 37 へ更新しただけで、従来 CT に opt-in していなかった TLS 接続にも CT 検証が適用される可能性がある点である。証明書やサーバー運用が CT 要件を満たしていない場合、通信失敗として現れる可能性がある。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

##### チェックアウト状態

根拠利用前に確認したコマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list 'android-17*'
```

結果:
- `frameworks-base` working tree: 調査時点で clean。
- 比較元タグ: `android-16.0.0_r4` が存在する。
- 比較先タグ: `android-17.0.0_r1` が存在する。

根拠上の制約（Evidence limitation）:
- ソース根拠は `android-16.0.0_r4` と `android-17.0.0_r1` の明示的なタグ比較、および `android-17.0.0_r1` 上のシンボル確認に限定した。
- `frameworks-base` working tree は clean のため、ローカル作業ツリーの変更を platform 根拠として誤採用するリスクは確認されていない。

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `packages/NetworkSecurityConfig/platform/src/android/security/net/config/NetworkSecurityConfig.java`
- `packages/NetworkSecurityConfig/platform/src/android/security/net/config/NetworkSecurityTrustManager.java`
- `packages/NetworkSecurityConfig/platform/src/android/security/net/config/RootTrustManager.java`
- `packages/NetworkSecurityConfig/platform/src/android/security/net/config/XmlConfigSource.java`
- `packages/NetworkSecurityConfig/platform/src/android/security/net/config/CertificatesEntryRef.java`
- `packages/NetworkSecurityConfig/platform/src/android/security/net/config/SystemCertificateSource.java`

注記:
- `android-17.0.0_r1`の`frameworks-base`ではNetwork Security Config、API surface、compat framework定義まで確認済みである。実際のCT verification implementationを担うConscryptなど別projectの内部は本調査の検索範囲外であり、追加evidence対象として残る。

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 16 の基準挙動 | Android 17 の挙動 | 関連性 |
| --- | --- | --- | --- |
| `NetworkSecurityConfig.DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY` | CT デフォルト有効化の targetSdkVersion 37 ゲートは存在しない。 | Change ID `407952621L` が追加され、`@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` で targetSdkVersion 37 以上はデフォルト有効。 | 公式文書の targetSdkVersion 37 条件を直接裏付けるゲート。 |
| `NetworkSecurityConfig.certificateTransparencyVerificationRequiredDefault()` | CT は明示設定に依存する。 | `certificateTransparencyDefaultEnabled()` と `CompatChanges.isChangeEnabled(DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY)` によりデフォルト状態を決める。 | Android 17 / targetSdkVersion 37 で opt-in からデフォルト有効へ変わる実装。 |
| `NetworkSecurityConfig.Builder.mCertificateTransparencyVerificationRequired` | デフォルトは CT opt-in ではない。 | builder のデフォルト値に `certificateTransparencyVerificationRequiredDefault()` を使う。 | Network Security Config のデフォルト ポリシーに CT ゲートが反映される箇所。 |
| `RootTrustManager.getNetworkSecurityPolicy()` / `NetworkSecurityTrustManager.setNetworkSecurityPolicy()` | Conscrypt へ CT policy を渡すデフォルト コードパスは限定的。 | `ConscryptNetworkSecurityPolicy` を TrustManager に渡すコードパスが追加される。 | platform TLS certificate validation へ Network Security Config policy が接続される根拠。 |
| `XmlConfigSource.parseCertificateTransparency()` | app opt-in の CT 設定を parse する。 | CT 要素の明示設定は引き続き builder に反映され、デフォルト有効化への opt-out / override path になる。 | デフォルト有効化だけでなく Network Security Config による明示制御が可能であることの根拠。 |

必要な context:
- 入口 / 呼出元: アプリの platform TLS / HTTPS 接続 -> `RootTrustManager` / `NetworkSecurityTrustManager` -> Conscrypt certificate validation。
- 関連 class / service の責務: `NetworkSecurityConfig` はアプリ / domain ごとの network security policy を保持し、`RootTrustManager` は hostname に応じた設定を選ぶ。
- app API / system event から変更箇所までの runtime path: アプリ TLS handshake -> hostname-aware trust manager -> `NetworkSecurityConfig` -> `ConscryptNetworkSecurityPolicy` -> CT verification policy。
- 関係しないコードパスを除外した理由: `ManifestConfigSource.DEPRECATE_USES_CLEARTEXT_TRAFFIC` は同じ Network Security Config 周辺の別 Change ID であり、CT デフォルト有効化とは別変更として除外した。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 観測した差分 | 解釈 | Behavior Change との関連 | 信頼度 |
| --- | --- | --- | --- |
| `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY = 407952621L` が `@EnabledAfter(BAKLAVA)` で定義される。 | 条件変更 / ゲート | targetSdkVersion 37 以上で CT がデフォルト有効になる直接根拠。 | High |
| `certificateTransparencyVerificationRequiredDefault()` が compat change を確認する。 | デフォルト変更 | Android 16 opt-in から Android 17 / targetSdkVersion 37 デフォルト有効へ変わる実装。 | High |
| `ConscryptNetworkSecurityPolicy` を TrustManager に渡すコードパスが追加される。 | 挙動追加 | CT policy が platform TLS certificate validation に接続される根拠。 | High |
| `XmlConfigSource` が CT 設定を builder に反映する。 | 明示 override 経路 | Network Security Config による明示設定がデフォルト ポリシーを調整できることを示す。 | Medium |

必要な解釈:
- Added behavior: CT デフォルト ポリシーを Conscrypt policy に接続するコードパス。
- Removed behavior: public API の削除は確認していない。
- Changed condition / gate: targetSdkVersion 37 以上で CT がデフォルト有効。
- Changed default: targetSdkVersion 37 以上では CT が opt-in ではなくデフォルト有効。
- No behavior change found: 該当しない。

<a id="事実evidence"></a>

##### 事実

事実:
- 公式 Behavior Change 文書は、targetSdkVersion 37 以上のアプリで certificate transparency (CT) が default で enabled になると述べている。
- 公式文書は、Android 16 では CT は利用可能だが、アプリが opt-in する必要があったと述べている。
- 公式文書は、Network Security Config の CT summary と CT 設定に関する documentation を参照している。
- local `frameworks-base` には `android-16.0.0_r4` タグがある。
- local `frameworks-base` には `android-17.0.0_r1` タグがある。
- 調査時点で `frameworks-base` working tree は clean。
- AOSP では `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY = 407952621L` が `@EnabledAfter(BAKLAVA)` として定義される。
- AOSP では CT のデフォルト有効化が compat change と Conscrypt flag の両方を満たす場合に有効になる。

観察:
- 公式ページ種別は targetSdkVersion 37 以上向けである。
- 原文は `If an app targets Android 17 (API level 37) or higher` と明示しており、targetSdkVersion 37 ゲートがある可能性が高い。
- この項目は targetSdkVersion 37 条件に加えて、TLS / HTTPS 証明書検証、CT 対応証明書、Network Security Config の設定という実行時 / 配備条件を含む。
- Android 16 で opt-in だったものが Android 17 / targetSdkVersion 37 でデフォルト有効になるため、source diff type は changed default と判断できる。
- AOSP ゲートは targetSdkVersion 37 以上でデフォルト有効であり、公式文書と一致する。
- `certificateTransparencyDefaultEnabled()` の platform flag が false の環境ではデフォルト有効化コードパスが抑止されるため、実端末では platform flag / module state も確認対象になる。

仮説:
- Android 17 / targetSdkVersion 37 以上では、Network Security Config で明示 opt-in していないアプリでも、platform TLS validation に CT policy が適用される可能性が高い。
- Android 17 / targetSdkVersion 36 のアプリでは compat change がデフォルト無効のため、Android 16 と同様に opt-in が必要。
- CT に対応していない公開証明書チェーン、検証環境、独自 CA / private PKI を使う通信では、接続失敗または証明書検証エラーが起きる可能性がある。

結論:
- 公式文書と AOSP 根拠が一致するため、primary classification は `TARGET_SDK_37_CONDITIONAL` とする。
- Android 17 / targetSdkVersion 37 以上で platform TLS / HTTPS 証明書検証を使う場合、CT がデフォルト有効になる。

<a id="適用ゲート根拠applicability-gate-evidence"></a>

##### 適用ゲート根拠

- targetSdkVersion ゲート: `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`。targetSdkVersion 37 以上でデフォルト有効。
- CompatChanges.isChangeEnabled / ChangeId: `CompatChanges.isChangeEnabled(DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY)`、Change ID `407952621L`。
- @EnabledAfter / @EnabledSince / デフォルト状態: `@EnabledAfter(BAKLAVA)`。targetSdkVersion 36 ではデフォルト無効、37 以上ではデフォルト有効。
- Build.VERSION / SDK_INT ゲート: Android 17 platform 実装として扱う。明示的な SDK_INT 実行時ゲートは主根拠ではない。
- DeviceConfig / resources config: `certificateTransparencyDefaultEnabled()` の platform flag が CT デフォルト有効化コードパスの追加条件。
- Permission/AppOps ゲート: なし。
- Manifest/property ゲート: Network Security Config の certificate transparency 設定により明示 opt-in / opt-out できる。
- No gate found: 該当しない。
- ゲート結論: Android 17 上で targetSdkVersion 37 以上、かつ platform TLS / HTTPS certificate validation を使う通信に CT デフォルト ポリシーが適用される。
- ソース文脈からの推論: TrustManager が hostname に応じた `NetworkSecurityConfig` を取得し、Conscrypt policy として CT 設定を渡す。

<a id="結論conclusion"></a>

#### 結論

AOSP では `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY = 407952621L` が `@EnabledAfter(BAKLAVA)` として定義され、`certificateTransparencyVerificationRequiredDefault()` がこの compat change を見て CT のデフォルト状態を決めることを確認した。HTTPS 接続先の証明書が CT 要件を満たしていない場合、targetSdkVersion 37 更新後に通信互換性リスクがある。

primary classification は `TARGET_SDK_37_CONDITIONAL`、confidence は High とする。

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
https://developer.android.com/about/versions/17/behavior-changes-17

関連文書:
- https://developer.android.com/privacy-and-security/security-config#CertificateTransparencySummary
- https://developer.android.com/privacy-and-security/security-config#certificateTransparency

セクション:
Enable CT by default

ページ種別:
- Android 17 以上をターゲットにするアプリ

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-18

<a id="信頼度confidence"></a>

##### 信頼度

- High

<a id="参照references"></a>

#### 参照

<a id="ドキュメントdocumentation"></a>

##### ドキュメント

- https://developer.android.com/about/versions/17/behavior-changes-17
- https://developer.android.com/privacy-and-security/security-config#CertificateTransparencySummary
- https://developer.android.com/privacy-and-security/security-config#certificateTransparency

##### AOSP

- 確認済みの比較元 tag: `android-16.0.0_r4`
- 確認済みの比較先 tag: `android-17.0.0_r1`

### 所有者の判断

<a id="人間の判断欄"></a>


最終優先度:
- 人間による判断が必要

最終影響度:
- 人間による判断が必要

リリース判断:
- 人間による判断が必要

顧客連絡の優先度:
- 人間による判断が必要

判断（Decision）:
- 人間による判断が必要

判断メモ:
- targetSdkVersion 37 対応時に、証明書 / CT 対応確認をどの優先度で顧客へ案内するかを判断する。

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

[関連要約](../../../summaries/target/security/enable-ct-by-default-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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
| Android 17 / targetSdkVersion 36 | デフォルトでは CT は明示 opt-in が必要。 |
| Android 17 / targetSdkVersion 37 | 公式文書上は CT がデフォルト有効。 |
| Android 17 / targetSdkVersion 37 + 必須条件 | CT 要件を満たさない証明書チェーンを使う HTTPS 接続で失敗する可能性。 |

<a id="テストマトリクス"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 16 | 36 | 公式文書上、CT は利用可能だがアプリの opt-in が必要。 |
| Android 17 | 36 | `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY` はデフォルト無効。CT は明示 opt-in が必要。 |
| Android 17 | 37 | CT がデフォルト有効。CT 要件を満たさない証明書チェーンでは接続影響の可能性。 |

#### 顧客向け説明

Android 17 では、targetSdkVersion 37 以上のアプリで certificate transparency が既定で有効になります。Android 16 ではアプリが明示的に opt-in した場合だけ CT が使われていましたが、Android 17 / targetSdkVersion 37 では opt-in していない接続にも CT policy が適用される可能性があります。

そのため、公開 HTTPS endpoint、staging endpoint、private PKI、証明書 pinning を利用する通信について、証明書チェーンが CT 要件を満たしているか確認してください。Android 17 AOSP タグ `android-17.0.0_r1` では、`DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY = 407952621L` が `@EnabledAfter(BAKLAVA)` として定義され、`NetworkSecurityConfig` のデフォルト ポリシーに反映されます。

<a id="根拠evidence"></a>

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-17
- 検証対象の原文: targetSdkVersion 37 以上のアプリでは certificate transparency がデフォルト有効。Android 16 では CT は利用可能だが opt-in が必要。
- AOSP ファイル: `packages/NetworkSecurityConfig/platform/src/android/security/net/config/NetworkSecurityConfig.java`, `NetworkSecurityTrustManager.java`, `RootTrustManager.java`, `XmlConfigSource.java`
- AOSP ソース文脈: Change ID、`@EnabledAfter(BAKLAVA)`、`certificateTransparencyVerificationRequiredDefault()`、Conscrypt policy path を確認。
- 差分解釈: changed condition / changed default / added behavior。targetSdkVersion 37 のデフォルト有効化ゲートと TrustManager policy path。
- ゲート結論: Android 17 上で targetSdkVersion 37 以上、かつ platform TLS / HTTPS certificate validation を使う通信に CT デフォルト ポリシーが適用される。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](enable-ct-by-default.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
