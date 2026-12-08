<a id="per-app-keystore-limits"></a>

# アプリごとのKeystore利用上限

## 結論と対応

Android 17のKeystore鍵数上限を、keystore2の作成・import経路まで確認した。非systemでtargetSdkVersion 37以上はUID当たり50,000鍵、その他とsystem appは200,000鍵で新規作成が拒否される。返却される公開エラーはtarget37以上でERROR_TOO_MANY_KEYS、旧targetではERROR_INCORRECT_USAGEとなる。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 無制限の鍵生成を避け、再利用・rotation・削除と例外処理を確認する。

### 主な未確認・制約

- 50,000/200,000鍵の実作成、例外・ストレージ・競合時の実機検証は未実施。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android17のKeystore Domain::APPで鍵を作成・importする。
- 50,000鍵は非systemかつtargetSdkVersion>=37。system appはtargetに関係なく200,000鍵。
- shared UIDはUID内の最低targetとsystem appの有無を使う。鍵数の読取り失敗はfail-open、PackageManager情報取得失敗はdefault側へ進む。

### OS更新・targetSdkVersion・Compat条件

KeystoreSecurityLevel.check_key_countsのAPP domain・UID単位。非systemかつtarget>=37は50,000、他は200,000。shared UIDは最低targetとany-systemを評価。取得失敗時の例外経路は条件を参照する。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 無制限の鍵生成を避け、再利用・rotation・削除と例外処理を確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4のsecurity_level.rsに同じcheck_key_counts上限経路はない。ハードウェアや既存Keystore容量等の別制限はあり得る。
- 比較先・旧target（36）の期待挙動: Android17/target36では原則200,000鍵、上限超過でservice応答29→ERROR_INCORRECT_USAGE。system appとshared UIDの判定はservice条件を確認する。
- 比較先・新target（37）の期待挙動: Android17/target37の非system appは原則50,000鍵、応答30→ERROR_TOO_MANY_KEYS。system appは200,000、shared UIDは最低target等のservice条件を適用する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 50,000/200,000鍵の実作成、例外・ストレージ・競合時の実機検証は未実施。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Per-app keystore limits](https://developer.android.com/about/versions/17/behavior-changes-all#per-app-keystore-limits)
- 検証対象の説明: Keystoreの鍵数をtarget37以上の非systemアプリは5万、それ以外とsystemアプリは20万に制限する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `keystore/java/android/security/KeyStoreException.java` — `ERROR_TOO_MANY_KEYS / sErrorCodeToFailureInfo`。service応答29をERROR_INCORRECT_USAGE、30をERROR_TOO_MANY_KEYS=18へ変換するアプリ可視契約。50k/200kの鍵count enforcementはkeystore2側。
- `platform/frameworks/base` / `keystore/java/android/security/KeyStoreSecurityLevel.java` — `generateKey / importKey`。鍵生成・import要求をserviceへ渡すクライアント入口。service失敗をKeyStoreExceptionへ接続し、アプリ例外処理の対象を示す。
- `platform/system/security` / `keystore2/src/security_level.rs` — `check_key_counts / generate_key / import_key / import_wrapped_key`。APP domainのUID別count。非system target>=37は50,000、他200,000、count>=limitで29/30応答。count読取失敗時はfail-open。
- `platform/system/security` / `keystore2/src/utils.rs` — `app_info_for_uid`。shared UIDは最低targetSdkとany system appを採用。PackageManager情報取得失敗はdefault値へ。

### 差分解釈

16r4のsecurity_level.rsに同じcheck_key_counts経路はなく、16→17r2 diffで上限チェックの追加を確認した。

比較元で確認した挙動: Android16r4のsecurity_level.rsに同じcheck_key_counts上限経路はない。ハードウェアや既存Keystore容量等の別制限はあり得る。

Android 17 r1 → r2で再確認した点: 以前未確認だったkeystore2本体を追加し、数値上限・system判定・target条件・response codeから公開エラーへの対応を確認した。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「KeystoreSecurityLevel.check_key_countsのAPP domain・UID単位。非systemかつtarget>=37は50,000、他は200,000。shared UIDは最低targetとany-systemを評価。取得失敗時の例外経路は条件を参照する。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

50,000/200,000鍵の実作成、例外・ストレージ・競合時の実機検証は未実施。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android 17のKeystore鍵数上限を、keystore2の作成・import経路まで確認した。非systemでtargetSdkVersion 37以上はUID当たり50,000鍵、その他とsystem appは200,000鍵で新規作成が拒否される。返却される公開エラーはtarget37以上でERROR_TOO_MANY_KEYS、旧targetではERROR_INCORRECT_USAGEとなる。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [アプリごとのKeystore利用上限の要約](../../../summaries/all/security/per-app-keystore-limits-summary.md)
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
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- keystore/java/android/security/KeyStoreSecurityLevel.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- keystore/java/android/security/KeyStoreSecurityLevel.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- keystore/java/android/security/KeyStoreException.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- keystore/java/android/security/KeyStoreException.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- keystore/java/android/security/KeyStore2.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- keystore/java/android/security/KeyStore2.java
git -C frameworks-base diff --no-ext-diff --no-renames android-16.0.0_r4 android-17.0.0_r2 -- keystore/java/android/security/KeyStoreException.java
```

#### `platform/system/security`

- 公式リモートURL: https://android.googlesource.com/platform/system/security
- チェックアウト先: `tmp/aosp-checkouts/security`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `882e4a2102348cf7c320737d4e21b39c25d3a422`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `6823d078a9fcd51c373209b48dd45247451a5172`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/security diff --no-ext-diff --no-renames android-16.0.0_r4 android-17.0.0_r2 -- keystore2/src/security_level.rs
git -C tmp/aosp-checkouts/security diff --no-ext-diff --no-renames android-16.0.0_r4 android-17.0.0_r2 -- keystore2/src/utils.rs
```

## 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: Medium → High。
- 今回の差分解釈: 以前未確認だったkeystore2本体を追加し、数値上限・system判定・target条件・response codeから公開エラーへの対応を確認した。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、Android Keystore が device-wide shared resource であることを踏まえ、app が所有できる key 数に per-app limit が導入される、と公式文書は説明している。limit を超えて key を作成しようとすると `KeyStoreException` で失敗する。

影響条件は targetSdkVersion と app type で分かれる。non-system app が targetSdkVersion 37 以上の場合は 50,000 keys、all other apps は 200,000 keys、system apps は target API level に関係なく 200,000 keys が limit と説明されている。さらに `getNumericErrorCode()` は targetSdkVersion 37 以上で `ERROR_TOO_MANY_KEYS`、それ以外で `ERROR_INCORRECT_USAGE` を返す。

Android 17 AOSP tag では、`KeyStoreException.ERROR_TOO_MANY_KEYS` と keystore service response code `TOO_MANY_APP_KEYS` / `TOO_MANY_APP_KEYS_SDK37` 相当の mapping が追加されている。ただし、この checkout では keystore2 service の enforcement 本体は確認できないため、confidence は Medium とする。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

#### 最初に確認する対応候補

- Keystore key creation 箇所と app-owned key count を棚卸しする。

- per-record / per-session など unbounded な key creation を避け、key reuse / rotation / cleanup を設計する。

- targetSdkVersion 37 以上では `KeyStoreException.ERROR_TOO_MANY_KEYS` を handling する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- keystore2 service側の50,000 / 200,000鍵の個数制限、system app判定、targetSdkVersionゲートの実装本体は未確認。
- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- OS_UPDATE_ALL_APPS

公式文書からの初期適用条件判断:
- 公式文書は Android 17 の `Behavior changes: all apps` ページにこの項目を掲載しており、Android 17 から app が所有できる Android Keystore key 数に limit を enforce すると説明している。
- Android 17 / targetSdkVersion 36 など "all other apps" にも 200,000 key limit があるため、OS update 影響を持つ。
- non-system app が targetSdkVersion 37 以上の場合は、より厳しい 50,000 key limit と `ERROR_TOO_MANY_KEYS` numeric error code が関係する。
- Android 17 `frameworks-base` では `KeyStoreException.ERROR_TOO_MANY_KEYS` と keystore service response code 29 / 30 から public error code への mapping が追加されている。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | Yes / 条件付き | 公式文書は all other apps に 200,000 key limit があると説明。 |
| targetSdkVersion 37 以上が必要か | stricter limit と新 error code では Yes | non-system target 37+ は 50,000 keys。`ERROR_TOO_MANY_KEYS` は target SDK >= 37 向けと AOSP comment にある。 |
| 追加の実行時条件があるか | ある | Android Keystore key を作成し、app-owned key count が limit を超える場合。 |
| Compat Change ID が関係するか | framework 側では未確認 | public error mapping は確認済み。limit enforcement 本体は keystore2 service 側の追加 evidence が必要。 |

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
- targetSdkVersion: targetSdkVersion に関係なく 200,000 key limit の対象になり得る。non-system targetSdkVersion 37 以上では 50,000 key limit と `ERROR_TOO_MANY_KEYS` が関係する。
- 端末・形態: 公式文書からは条件なし。
- 権限・API・コンポーネント条件: Android Keystore key creation、`KeyStoreException`、`getNumericErrorCode()`。
- アプリ・プロセス状態の条件: app-owned key count が limit に達した状態で新規 key を作成しようとする場合。

Compat framework:
- Change ID: framework API 側では確認できず
- 変更名: なし
- 既定状態: 未確認
- テスト時の切り替え可否: 未確認

分類信頼度:
- Medium

<a id="適用条件applicability"></a>

#### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

##### OS アップデート時の挙動

- Android 17 に OS アップデートしただけで適用されるか: Yes / Conditional。公式文書上、all other apps には 200,000 key limit がある。
- targetSdkVersion に依存しない根拠: All apps page に掲載され、targetSdkVersion 37 未満も "all other apps" として limit 対象になる。
- Android 16 以前での挙動: 公式文書は Android 17 から limit enforcement と説明している。AOSP framework API には Android 17 で new error mapping が追加された。

<a id="targetsdkversion-37-以上での挙動targetsdkversion-37-behavior"></a>

##### targetSdkVersion 37 以上での挙動

- targetSdkVersion 37 以上で適用されるか: non-system app では stricter 50,000 key limit と `ERROR_TOO_MANY_KEYS` が関係する。
- Android 17 / targetSdkVersion 36: 200,000 key limit、limit 超過時は `ERROR_INCORRECT_USAGE` と公式文書は説明。
- Android 17 / targetSdkVersion 37: non-system app は 50,000 key limit、limit 超過時は `ERROR_TOO_MANY_KEYS`。
- opt-out / temporary override の有無: 公式文書に app developer 向け opt-out は記載されていない。

<a id="その他の条件other-conditions"></a>

##### その他の条件

- 端末・形態: 公式文書からは条件なし。
- app type: system apps は target API level に関係なく 200,000 key limit。
- API usage: Android Keystore、key generation / import、`KeyStoreException`、`getNumericErrorCode()`。
- app state: app-owned key count が 50,000 または 200,000 の limit に近い / 超える場合。

#### 開発者影響

影響を受ける可能性がある app:
- Android Keystore keys を大量に作成するアプリ。
- secure storage、wallet、credential、encrypted document、enterprise security、per-record encryption などで key 数が増え続ける設計のアプリ。

影響が限定的な app:
- Android Keystore を使わないアプリ。
- Keystore key count が十分少ないアプリ。
- key lifecycle / cleanup / reuse を適切に実装しているアプリ。

ユーザー影響:
- limit 超過時、新規 key creation が失敗し、認証、暗号化保存、証明書発行、credential 登録などが失敗する可能性がある。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-1password--bitwarden--enterprise-password-vault-の-credential-保存"></a>

##### 例1: 1Password / Bitwarden / 企業向けパスワード保管庫の認証情報保存

- 具体サービス例: 1Password、Bitwarden、Keeper、企業向け password vault / credential manager。
- 影響を受ける実装パターン: account、vault item、device enrollment、credential record ごとに Android Keystore key を無制限に作成し、削除・再利用しない設計。
- 発生条件: Android 17 上で app-owned key count が targetSdkVersion / app type ごとの limit に到達する場合。
- ユーザーに見える症状: 新しい credential 登録、vault item 保存、device key 発行が失敗する可能性。
- 技術的に起きていること: Keystore key creation が limit 超過で `KeyStoreException` になり、targetSdkVersion 37 以上の non-system app では `ERROR_TOO_MANY_KEYS` が返る。
- 推奨対応シーン: secure storage、credential sync、device enrollment、per-record encryption の key lifecycle review。
- 検証観点: app-owned key count、key deletion / rotation / reuse、targetSdkVersion 36 / 37、numeric error code handling。
- 根拠: 公式文書の 50,000 / 200,000 key limit、`KeyStoreException.ERROR_TOO_MANY_KEYS` API surface。
- Confidence（信頼度）: Medium。keystore2 service 側 enforcement 実装は追加確認が必要。
- 注意: 上記サービスで発生確認した事実ではない。通常の key reuse 設計では影響しにくい。

<a id="例2example-2-e2ee-メッセージ--ノート--文書アプリの-per-record-encryption"></a>

##### 例2: E2EE メッセージ / ノート / 文書アプリの レコードごとの暗号化

- 具体サービス例: Signal、WhatsApp、Standard Notes、Proton Drive のような暗号化データを扱うアプリ。
- 影響を受ける実装パターン: conversation、file、note、attachment、session ごとに Android Keystore key を作り続ける独自暗号化設計。
- 発生条件: 長期間利用、複数アカウント、同期・再登録の繰り返しで key count が増え、limit を超える場合。
- ユーザーに見える症状: 新規チャット / ファイル / ノートの暗号化保存が失敗する、再登録や復元が進まない可能性。
- 技術的に起きていること: app-owned key count limit により key generation / import が拒否される。
- 推奨対応シーン: per-item key strategy、cleanup job、logout / account deletion / migration 時の key deletion。
- 検証観点: synthetic large-account test、key alias naming、orphan key cleanup、error fallback。
- 根拠: 公式文書の per-app key ownership limit と report の API usage / app state condition。
- Confidence（信頼度）: Medium。
- 注意: 上記サービスで発生確認した事実ではない。暗号化設計はサービスごとに異なるため個別確認が必要。

<a id="顧客向け説明customer-facing-explanation"></a>

#### 顧客向け説明

Android 17 では、Android Keystore に app ごとの key ownership limit が導入されます。limit を超えて key を作成しようとすると `KeyStoreException` で失敗します。通常の少数 key 利用では影響しにくい一方、record / account / session ごとに Keystore key を増やし続ける設計では、key creation failure が発生する可能性があります。

targetSdkVersion 37 以上の non-system app は 50,000 key limit と説明されており、limit 超過時の `getNumericErrorCode()` は `ERROR_TOO_MANY_KEYS` になります。targetSdkVersion 36 など all other apps では 200,000 key limit と `ERROR_INCORRECT_USAGE` が説明されているため、OS update 影響と targetSdkVersion 37 影響を分けて検証してください。

### 対応と検証

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

開発者向け対応候補:
- Keystore key creation 箇所と app-owned key count を棚卸しする。
- per-record / per-session など unbounded な key creation を避け、key reuse / rotation / cleanup を設計する。
- targetSdkVersion 37 以上では `KeyStoreException.ERROR_TOO_MANY_KEYS` を handling する。
- targetSdkVersion 36 以前も `ERROR_INCORRECT_USAGE` と message を確認し、limit 超過を識別できるようにする。
- key deletion / migration / cleanup の運用を用意する。

<a id="テスト観点test-matrix"></a>

#### 検証観点

| 端末 OS | targetSdkVersion | 条件 | 期待挙動 |
| --- | --- | --- | --- |
| Android 16 | 36 | 大量 key creation | baseline。limit enforcement の有無を確認する。 |
| Android 17 | 36 | app-owned key count が 200,000 超 | key creation が `KeyStoreException` で失敗し、numeric error は `ERROR_INCORRECT_USAGE` の想定。 |
| Android 17 | 37 | non-system app / key count が 50,000 超 | key creation が `KeyStoreException` で失敗し、numeric error は `ERROR_TOO_MANY_KEYS` の想定。 |
| Android 17 | 37 | system app / key count が 200,000 超 | system app limit は 200,000 と公式文書は説明。 |

<a id="未解決事項open-questions"></a>

#### 未解決事項

- keystore2 service 側の 50,000 / 200,000 key count enforcement 実装。
- app-owned key count の集計単位。
- system app 判定の exact condition。
- `limit_keys_per_uid` feature flag の release default。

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
- Per-app keystore limits

検証対象の原文:
- Beginning with Android 17, the system enforces a limit on the number of keys an app can own.
- The limit is 50,000 keys for non-system apps targeting Android 17 / API level 37 or higher.
- The limit is 200,000 keys for all other apps.
- System apps have a 200,000 key limit regardless of target API level.
- If an app attempts to create keys beyond the limit, key creation fails with `KeyStoreException`.
- `getNumericErrorCode()` returns `ERROR_TOO_MANY_KEYS` for apps targeting Android 17 / API level 37 or higher.
- `getNumericErrorCode()` returns `ERROR_INCORRECT_USAGE` for all other apps.

<a id="解釈interpretation"></a>

##### 解釈

この変更は、Android Keystore に大量の keys を作成するアプリに対する resource limit である。通常の少数 key 利用では影響しにくいが、record / account / session ごとに unbounded に key を作成する設計では、Android 17 以降で key creation failure が顕在化する可能性がある。

分類上は、OS update で 200,000 key limit が導入される all-apps 影響と、targetSdkVersion 37 以上の non-system app に対する 50,000 key limit / `ERROR_TOO_MANY_KEYS` を分けて説明する必要がある。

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
- `keystore/java/android/security/KeyStoreException.java`
- `keystore/java/android/security/KeyStore2.java`
- `keystore/java/android/security/KeyStoreSecurityLevel.java`
- `core/api/current.txt`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 16 の基準挙動（baseline） | Android 17 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `KeyStoreException.ERROR_TOO_MANY_KEYS` | なし | `@FlaggedApi(android.security.keystore2.Flags.FLAG_LIMIT_KEYS_PER_UID)` 付きで追加。comment は target SDK >= 37 の apps にのみ emitted と説明 | 公式文書の new numeric error code と一致 |
| `KeyStoreException.getNumericErrorCode()` | service error を public error code に変換 | `ResponseCode.TOO_MANY_APP_KEYS` 相当の 29 を `ERROR_INCORRECT_USAGE`、`TOO_MANY_APP_KEYS_SDK37` 相当の 30 を `ERROR_TOO_MANY_KEYS` に mapping | targetSdkVersion による numeric error code 差分を支える |
| `KeyStore2.getKeyStoreException()` | keystore service positive error code を `KeyStoreException` に変換 | unknown positive response code は `KeyStoreException(errorCode, String.valueOf(errorCode), serviceErrorMessage)` として返す | keystore2 service から返る limit error が framework exception へ伝播する入口 |
| `KeyStoreSecurityLevel` | key generation / import の remote request を keystore service に送る | service error は `KeyStore2.getKeyStoreException()` で framework exception に変換される | key creation failure が `KeyStoreException` になる path |

<a id="実装-pathruntime-path"></a>

<a id="実装-path"></a>

##### 実装経路

1. app が Android Keystore 経由で key generation / import を行う。
2. keystore2 service 側で app-owned key count が limit を超えると、positive response code を返すと推定される。
3. framework keystore layer は `KeyStore2.getKeyStoreException()` を通じて `KeyStoreException` を作る。
4. `KeyStoreException.getNumericErrorCode()` は response code 29 を `ERROR_INCORRECT_USAGE`、response code 30 を `ERROR_TOO_MANY_KEYS` として公開する。
5. targetSdkVersion 37 以上の app では `ERROR_TOO_MANY_KEYS` を処理対象にする必要がある。

<a id="差分確認diff-review"></a>

##### 差分確認

確認コマンド:

```bash
git -C frameworks-base diff android-16.0.0_r4 android-17.0.0_r1 -- \
  keystore/java/android/security/KeyStoreException.java \
  keystore/java/android/security/KeyStore2.java \
  keystore/java/android/security/KeyStoreSecurityLevel.java \
  core/api/current.txt
```

確認結果:
- `KeyStoreException.ERROR_TOO_MANY_KEYS = 18` が追加された。
- `core/api/current.txt` に `@FlaggedApi("android.security.keystore2.limit_keys_per_uid") public static final int ERROR_TOO_MANY_KEYS` が追加された。
- `KeyStoreException` の error mapping に response code 29 -> `ERROR_INCORRECT_USAGE`、response code 30 -> `ERROR_TOO_MANY_KEYS` が追加された。
- comment には response code 名がまだ利用可能でないため numeric literal を使う TODO がある。

差分解釈:
- Source diff type: added API surface / changed error-code mapping。
- Behavior Change を支える evidence: limit 超過時の public error code 差分が framework API に追加されている。
- 分類を支える evidence: Android 17 all-apps 文書は targetSdkVersion に関係なく key limit が導入されると説明し、AOSP は targetSdkVersion 37 以上向けの `ERROR_TOO_MANY_KEYS` mapping を追加している。

<a id="関連しない--除外した-path"></a>

##### 関連しない / 除外した経路

- `KeymasterDefs.KM_ERROR_KEY_MAX_OPS_EXCEEDED` は key operation count に関する既存 error であり、per-app key ownership limit とは別。
- `FEATURE_KEYSTORE_LIMITED_USE_KEY` / `setMaxUsageCount()` は key 使用回数制限であり、app-owned key 数 limit とは別。
- `keystore2` service 本体はこの checkout に含まれないため、50,000 / 200,000 の enforcement 実装 evidence としては扱わない。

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
- https://developer.android.com/reference/android/security/KeyStoreException
- https://developer.android.com/reference/android/security/KeyStoreException#getNumericErrorCode()
- https://developer.android.com/reference/android/security/KeyStoreException#ERROR_TOO_MANY_KEYS
- https://developer.android.com/privacy-and-security/keystore

セクション:
- Per-app keystore limits

ページ種別:
- Behavior changes: all apps

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-18

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

理由:
- 公式文書と一致する `ERROR_TOO_MANY_KEYS` API surface と response code mapping は Android 17 tag で確認できた。
- `frameworks-base` checkout には keystore2 service 本体がなく、50,000 / 200,000 の key count enforcement、system app 判定、targetSdkVersion ゲートの実装本体は確認できない。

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

[関連要約](../../../summaries/all/security/per-app-keystore-limits-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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
| Android 17 / targetSdkVersion 36 | all other apps として 200,000 key limit の対象。limit 超過時は `ERROR_INCORRECT_USAGE` と説明されている。 |
| Android 17 / targetSdkVersion 37 | non-system app では 50,000 key limit、limit 超過時は `ERROR_TOO_MANY_KEYS`。 |
| Android 17 / targetSdkVersion 37 + 必須条件 | key count が limit を超えると key creation が `KeyStoreException` で失敗する。 |

<a id="テストマトリクス"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 16 | 36 | baseline。per-app key limit enforcement の有無を確認する。 |
| Android 17 | 36 | all other apps として 200,000 key limit の対象。 |
| Android 17 | 37 | non-system app では 50,000 key limit、limit 超過時に `ERROR_TOO_MANY_KEYS`。 |

#### 顧客向け説明

Android 17 では、Android Keystore に app ごとの key ownership limit が導入されます。limit を超えて key を作成しようとすると `KeyStoreException` で失敗します。

targetSdkVersion 37 以上の non-system app は 50,000 key limit と説明されており、limit 超過時の `getNumericErrorCode()` は `ERROR_TOO_MANY_KEYS` になります。targetSdkVersion 36 など all other apps では 200,000 key limit と `ERROR_INCORRECT_USAGE` が説明されているため、OS update 影響と targetSdkVersion 37 影響を分けて検証してください。

<a id="根拠evidence"></a>

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-all
- 検証対象の原文: Android 17 から app-owned Keystore keys に limit が enforce され、non-system target 37+ は 50,000 keys、all other apps は 200,000 keys。
- AOSP ファイル: `keystore/java/android/security/KeyStoreException.java`, `keystore/java/android/security/KeyStore2.java`, `keystore/java/android/security/KeyStoreSecurityLevel.java`, `core/api/current.txt`
- AOSP ソース文脈: `ERROR_TOO_MANY_KEYS` API surface と response code 29 / 30 から public error code への mapping。
- 差分解釈: added API surface / changed error-code mapping。
- ゲート結論: OS update で all-apps limit、target 37 で stricter limit / new numeric error code。enforcement 本体は keystore2 service 側の追加確認が必要。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](per-app-keystore-limits.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
