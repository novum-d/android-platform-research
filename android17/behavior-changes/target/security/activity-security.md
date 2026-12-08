

# Activity 起動のセキュリティ強化

## 結論と対応

Android17/target37以上のActivity security制限に備え、PendingIntent/IntentSenderのBAL権限付与を明示的に見直す。通常はALLOW_IF_VISIBLEを検討し、ALLOW_ALWAYSは必要なケースに限定する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- MODE_BACKGROUND_ACTIVITY_START_ALLOWED依存と画面起動経路を棚卸しする。
- visible/background、creator/sender、intent trampolineを分けて試験する。

### 主な未確認・制約

- 実機画面起動とOEM差は未検証。将来companion target38制限は現行17の要件にしない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- target37以上、BAL/ASM条件、caller visibility、PendingIntent/IntentSender、task状態。
- BALの他の既存target14/15/16条件とASM37条件を混同しない。

### OS更新・targetSdkVersion・Compat条件

BackgroundActivityStartController.ASM_RESTRICTIONS230590090/@EnabledAfter(BAKLAVA)。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- MODE_BACKGROUND_ACTIVITY_START_ALLOWED依存と画面起動経路を棚卸しする。
- visible/background、creator/sender、intent trampolineを分けて試験する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4/target36ではASM_RESTRICTIONS230590090のdefaultは無効。従来のBAL制限やPendingIntent creator/sender条件は存在し、全起動自由という意味ではない。
- 比較先・旧target（36）の期待挙動: Android17/target36は230590090のdefault無効を保持する。他の既存BAL制限・visible/permission/intent経路の判定は引き続きある。
- 比較先・新target（37）の期待挙動: Android17/target37は230590090がdefault有効。ASM/BAL条件と明示opt-inを満たす必要があり、ALLOW_ALWAYSだけで全ての制限を回避するとは期待しない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 実機画面起動とOEM差は未検証。将来companion target38制限は現行17の要件にしない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Activity Security](https://developer.android.com/about/versions/17/behavior-changes-17#activity-security)
- 検証対象の説明: BAL制限をIntentSenderへ拡張し、旧ALLOW_ALLOWEDからALLOW_IF_VISIBLE等の細分化opt-inへ移行を求める。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `services/core/java/com/android/server/wm/BackgroundActivityStartController.java` — `ASM_RESTRICTIONS / CompatChanges.isChangeEnabled`。230590090のtarget37 default gateとBAL/ASMの適用判定を確認。RESTRICT_COMPANION_BALのtarget38条件は現行37とは分離。
- `platform/frameworks/base` / `core/java/android/app/ActivityOptions.java` — `MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE / MODE_BACKGROUND_ACTIVITY_START_ALLOW_ALWAYS`。PendingIntent creator/senderのBAL opt-in modeを指定するAPI契約。ALLOW_ALWAYSが全てのActivity security制限を無条件回避するとは扱わない。
- `platform/frameworks/base` / `services/core/java/com/android/server/wm/ActivityStarter.java` — `BackgroundActivityStartController`。Activity開始要求からBAL/ASM判定を実行するcaller。公開modeの指定から実際のstart可否を決めるservice経路へ接続。

### 差分解釈

Android 16側の該当pathを明示diffし、Android 17で追加または更新された条件と比較した。

比較元で確認した挙動: Android16r4/target36ではASM_RESTRICTIONS230590090のdefaultは無効。従来のBAL制限やPendingIntent creator/sender条件は存在し、全起動自由という意味ではない。

Android 17 r1 → r2で再確認した点: asmRestrictionsV2 feature flag条件を撤去しCompat IDだけでASM有効を判定。RESTRICT_COMPANION_BAL525133623/@EnabledAfter(CINNAMON_BUN)はfuture target38条件として別扱い。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「BackgroundActivityStartController.ASM_RESTRICTIONS230590090/@EnabledAfter(BAKLAVA)。」であり、分類 `TARGET_SDK_37_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

実機画面起動とOEM差は未検証。将来companion target38制限は現行17の要件にしない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android17/target37以上のActivity security制限に備え、PendingIntent/IntentSenderのBAL権限付与を明示的に見直す。通常はALLOW_IF_VISIBLEを検討し、ALLOW_ALWAYSは必要なケースに限定する。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [Activity 起動のセキュリティ強化の要約](../../../summaries/target/security/activity-security-summary.md)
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
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/app/PendingIntent.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/app/PendingIntent.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/content/IntentSender.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/content/IntentSender.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/app/ActivityOptions.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/app/ActivityOptions.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/wm/ActivityStarter.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/wm/ActivityStarter.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/wm/ActivityTaskManagerService.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/wm/ActivityTaskManagerService.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/wm/BackgroundActivityStartController.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/wm/BackgroundActivityStartController.java
```

## 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_37_CONDITIONAL` → `TARGET_SDK_37_CONDITIONAL`。信頼度: High → High。
- 今回の差分解釈: asmRestrictionsV2 feature flag条件を撤去しCompat IDだけでASM有効を判定。RESTRICT_COMPANION_BAL525133623/@EnabledAfter(CINNAMON_BUN)はfuture target38条件として別扱い。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、Background Activity Launch (BAL) restrictions がさらに強化され、PendingIntent / IntentSender 経由の Activity 起動でも、起動を許可する条件をより明示的に選ぶ必要がある。従来の broad opt-in である `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` は deprecated になり、通常は `MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE`、本当に常時許可が必要な特殊用途だけ `MODE_BACKGROUND_ACTIVITY_START_ALLOW_ALWAYS` を使う設計へ移行する。

AOSP では `BackgroundActivityStartController.ASM_RESTRICTIONS = 230590090L` が `@EnabledAfter(targetSdkVersion = BAKLAVA)` として定義されている。これは Android 16 target までは互換扱い、Android 17 / targetSdkVersion 37 以上では新しい Activity Security rules が enabled になることを示す。

この変更は、通知、アラーム、認証、決済、デバイス連携、外部アプリ連携などで background から画面を起動する設計に影響する。特に PendingIntent を他者に渡す、または IntentSender を実行する箇所は、visible 条件で十分か、常時許可が本当に必要かを見直す必要がある。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

#### 最初に確認する対応候補

- 必須対応候補: `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` と PendingIntent / IntentSender 経由の Activity 起動箇所を棚卸しする。

- 対応候補: `ALLOW_IF_VISIBLE` へ移行し、background 状態では通知タップなど user-mediated path にする。通知経由の場合は Activity PendingIntent を直接使っているか、broadcast / service trampoline を挟んでいないか確認する。

- テスト: targetSdkVersion 36 / 37、caller visible / background、`ALLOW_IF_VISIBLE` / `ALLOW_ALWAYS` を分けて検証する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- TARGET_SDK_37_CONDITIONAL

公式文書からの適用条件判断:
- 公式文書は、Android 17 で Activity 起動まわりを secure-by-default に近づけ、Background Activity Launch (BAL) restrictions を refined し、IntentSender にも protection を拡張すると説明している。
- 開発者は legacy `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` から、`MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` や `MODE_BACKGROUND_ACTIVITY_START_ALLOW_ALWAYS` のような granular controls へ移行する必要がある。
- Activity security guide は、foreground ではない app、visible activity を持たない app、または他 app から受け取った `PendingIntent` が Activity を起動しようとする場合を BAL と説明している。また、通知タップのように system が送信した `PendingIntent` からの起動は、background activity start が許可される例外として説明している。
- Activity security guide は、`PendingIntent` / `IntentSender` による起動では creator または sender のどちらかが BAL privileges を明示的に opt-in し、かつその app が BAL exception を満たす必要があると説明している。通常はユーザーが直接操作している sender 側が `MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` を使うことが推奨される。
- AOSP では `BackgroundActivityStartController.ASM_RESTRICTIONS = 230590090L` が `@EnabledAfter(targetSdkVersion = BAKLAVA)` として定義され、Android 17 target 相当から activity security rules が有効になることを示す。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | 主条件ではない | `ASM_RESTRICTIONS` は `@EnabledAfter(targetSdkVersion = BAKLAVA)`。旧 targetSdkVersion は compat default で緩和される。 |
| targetSdkVersion 37 以上が必要か | Yes | `BAKLAVA` は Android 16 / API 36 相当で、`EnabledAfter` により Android 17 / API 37 target から有効。 |
| 追加の実行時条件があるか | ある | PendingIntent / IntentSender 経由の background activity start、ActivityOptions BAL mode、caller / real caller の visibility、permission / allowlist 状態。 |
| Compat Change ID が関係するか | Yes | `ASM_RESTRICTIONS = 230590090L`。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [ ] targetSdkVersion に関係なく Android 17 の全アプリへ適用
- [ ] Android 17 以上かつ targetSdkVersion 37 以上で適用
- [x] targetSdkVersion 37 以上かつ追加の実行時条件を満たす場合に適用
- [ ] Mainline / Google Play system update に依存
- [ ] API 追加のみであり、挙動変更ではない
- [ ] 未確認 / 追加 evidence が必要

必要な実行時条件:
- Androidバージョン: Android 17 以上。
- targetSdkVersion: 37 以上。
- API condition: `PendingIntent` / `IntentSender` 実行時に `ActivityOptions#setPendingIntentBackgroundActivityStartMode` または関連 BAL mode を使う。
- App state condition: caller / real caller が background か visible か、visible window / foreground process / permission / allowlist / grace period のどれに該当するか。
- Option condition: `MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` は visible 条件だけを評価し、`MODE_BACKGROUND_ACTIVITY_START_ALLOW_ALWAYS` は permission / allowlist など広い exemption を許す。

Compat framework:
- Change ID: `230590090L`
- 変更名: `ASM_RESTRICTIONS`
- 既定状態: `@EnabledAfter(targetSdkVersion = BAKLAVA)`。targetSdkVersion 37 以上で enabled。
- テスト時に切り替え可能か: `@Overridable` 付き compat change のため切り替え可能。

分類信頼度:
- High

分類根拠:
- 公式 Behavior Change 文書は Activity Security / BAL / IntentSender hardening を Android 17 target changes として説明している。
- 公式 Activity security guide は、通知タップを system-sent `PendingIntent` による BAL exception の例として示し、sender 側 opt-in では `ALLOW_IF_VISIBLE` を推奨している。
- AOSP `ActivityOptions` は `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` を deprecated とし、`ALLOW_IF_VISIBLE` / `ALLOW_ALWAYS` への移行を明記している。
- AOSP `BackgroundActivityStartController` は `ASM_RESTRICTIONS` ChangeId を `@EnabledAfter(BAKLAVA)` として定義する。
- AOSP `BackgroundActivityStartController` は `MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` の場合に caller / real caller の visible / foreground 系 check に限定する。
- AOSP `MODE_BACKGROUND_ACTIVITY_START_ALLOW_ALWAYS` の場合に BAL permission、SYSTEM_ALERT_WINDOW、allowlisted uid / component などの広い exemption を評価する。

<a id="変更内容what-changed"></a>

#### 変更内容

公式文書上の変更点:
- Android 17 は Activity 起動まわりを secure-by-default に近づける。
- BAL restrictions が refined され、IntentSender に protection が拡張される。
- `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` 依存から granular controls への移行が必要。
- `MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` は calling app が visible な場合に activity start を限定する。
- Activity security guide は、通知タップを system-sent `PendingIntent` による許可例外として扱う。
- `PendingIntent` / `IntentSender` では、creator または sender が BAL privileges を opt-in し、かつその app が visible window などの BAL exception を満たす必要がある。
- strict mode / lint checks により legacy pattern の検出が推奨される。

AOSP で確認した変更点:
- `ActivityOptions.MODE_BACKGROUND_ACTIVITY_START_ALLOWED` は deprecated となり、`ALLOW_IF_VISIBLE` または `ALLOW_ALWAYS` の利用を案内する。
- `ActivityOptions.MODE_BACKGROUND_ACTIVITY_START_ALLOW_ALWAYS` は、privileged context を含む広い BAL privileges を付与する mode として定義され、慎重な利用が必要と説明される。
- `ActivityOptions.MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` は、app が visible window を持つ場合だけ BAL privileges を付与する推奨 mode として定義される。
- `BackgroundActivityStartController.ASM_RESTRICTIONS` は `@EnabledAfter(targetSdkVersion = BAKLAVA)` かつ `@Overridable` の compat change。
- `BackgroundActivityStartController.checkBackgroundActivityStartAllowedByCaller` / `checkBackgroundActivityStartAllowedByRealCaller` は `ALLOW_IF_VISIBLE` の場合に visible / foreground 系 check に限定する。
- `ALLOW_ALWAYS` の場合は BAL permission、SYSTEM_ALERT_WINDOW、allowlisted uid / component など広い exemption を評価する。

#### 開発者影響

影響を受ける可能性が高いアプリ:
- notification / alarm / reminder から画面起動するアプリ
- authentication / payment / device pairing で PendingIntent を使うアプリ
- companion device / external device prompt に応答して画面起動するアプリ
- 他アプリや system component に IntentSender を渡すアプリ

対応候補:
- `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` の利用箇所を棚卸しする。
- ほとんどの user-visible flow では `MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` に移行する。
- connected device prompt など visible でなくても直ちに画面起動が必要な特殊用途だけ `MODE_BACKGROUND_ACTIVITY_START_ALLOW_ALWAYS` を検討する。
- 通知タップ、表示中 popup、表示中 Activity のボタン押下など、ユーザー操作に直結する PendingIntent 実行は `ALLOW_IF_VISIBLE` で足りるかを優先確認する。Foreground Service からユーザー操作なしで Activity を直接起動する設計は、通知経由などの user-mediated path へ変更する。
- 通知経由の起動は、notification の `contentIntent` / action が Activity PendingIntent か、broadcast / service trampoline かを分けて確認する。前者は影響限定的、後者は設計変更候補として扱う。
- targetSdkVersion 37 で caller visible / background、real caller visible / background、permission / allowlist ありなしを分けてテストする。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-uber-driver--doordash-dasher-の緊急画面注文画面起動"></a>

##### 例1: Uber Driver / DoorDash Dasher の緊急画面・注文画面起動

- 具体サービス例: Uber Driver、DoorDash Dasher、出前館配達員アプリ、タクシー配車ドライバーアプリ。
- 影響を受ける実装パターン: background service / receiver がユーザー操作なしで Activity を前面起動する、または broad `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` に依存する PendingIntent を渡す実装。
- 発生条件: Android 17 / targetSdkVersion 37 以上で `ASM_RESTRICTIONS` が有効になり、caller / real caller が visible ではないのに `ALLOW_IF_VISIBLE` 相当の flow で Activity 起動しようとする場合。
- ユーザーに見える症状: 新規注文、緊急確認、デバイス接続 prompt などが自動で前面表示されず、通知経由の操作が必要になる可能性。
- 技術的に起きていること: BAL privileges が granular mode で評価され、visible window を持たない caller には `ALLOW_IF_VISIBLE` での background Activity start が許可されない。
- 推奨対応シーン: driver / delivery / field service の high-priority prompt、connected device prompt、alarm / reminder 起動。
- 検証観点: notification tap 直結の Activity PendingIntent、broadcast / service trampoline、caller visible / background、`ALLOW_ALWAYS` が本当に必要な flow。
- 根拠: `ASM_RESTRICTIONS` `@EnabledAfter(BAKLAVA)`、`ALLOW_IF_VISIBLE` / `ALLOW_ALWAYS` branch、Activity security guide。
- Confidence（信頼度）: High。
- 注意: 上記サービスで発生確認した事実ではない。通知タップから直接 Activity PendingIntent を開く flow は通常影響が限定的。

<a id="例2example-2-google-calendar--slack--microsoft-teams-の通知タップリマインダー"></a>

##### 例2: Google Calendar / Slack / Microsoft Teams の通知タップ・リマインダー

- 具体サービス例: Google Calendar、Slack、Microsoft Teams、Todoist。
- 影響を受ける実装パターン: notification action や reminder から直接 Activity PendingIntent ではなく、broadcast receiver / service を挟んで後から Activity を起動する notification trampoline 型実装。
- 発生条件: targetSdkVersion 37 で background component が user-mediated exception から外れた状態で Activity を起動する場合。
- ユーザーに見える症状: 通知をタップしても対象画面が開かない、非同期処理後の確認画面が前面表示されない可能性。
- 技術的に起きていること: system-sent notification PendingIntent 自体は許可例外になり得るが、receiver / service を挟んで再度 background start すると BAL 判定対象になる。
- 推奨対応シーン: notification contentIntent / action、calendar reminder、chat call / meeting join、auth prompt。
- 検証観点: Activity PendingIntent 直結か、trampoline か、非同期処理後の startActivity か、`ALLOW_IF_VISIBLE` で足りるか。
- 根拠: 公式 Activity security guide、report の notification tap 例外整理、AOSP の real caller / caller visibility branch。
- Confidence（信頼度）: High。
- 注意: 上記サービスで発生確認した事実ではない。通知設計と PendingIntent 実行経路を個別に確認する必要がある。

### 対応と検証

<a id="テスト観点test-matrix"></a>

#### 検証観点

| 端末 OS | targetSdkVersion | BAL mode | Caller state | 期待挙動 |
| --- | --- | --- | --- | --- |
| Android 17 | 36 | `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` | background | 互換扱い。`ASM_RESTRICTIONS` は デフォルト無効。 |
| Android 17 | 37 | `MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` | visible | Activity start が許可される想定。 |
| Android 17 | 37 | `MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` | background | Activity start が拒否される想定。 |
| Android 17 | 37 | `MODE_BACKGROUND_ACTIVITY_START_ALLOW_ALWAYS` | background + valid exemption | Activity start が許可される可能性。用途を限定して確認が必要。 |

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

ページタイトル:
- Behavior changes: Apps targeting Android 17 or higher

ページ URL:
- https://developer.android.com/about/versions/17/behavior-changes-17

セクションタイトル:
- Activity Security

検証対象の原文:
- Android 17 は secure-by-default architecture へ移行し、phishing、interaction hijacking、confused deputy attacks などを緩和する。
- BAL restrictions が refined され、protections が `IntentSender` に拡張される。
- 開発者は legacy `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` から、`MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` などの granular controls へ移行する必要がある。

参考 URL:
- https://developer.android.com/guide/components/activities/secure-bal

参考 URL から確認した補足:
- BAL は、foreground ではない app、visible activity を持たない app、または他 app から受け取った `PendingIntent` が Activity を起動しようとする場合に発生する。
- Background activity start が許可される例外には、app が visible window を持つ場合、system が送信した `PendingIntent` から Activity が起動される場合、launcher / widget などユーザー操作に基づく場合が含まれる。
- `PendingIntent` / `IntentSender` による Activity 起動では、creator または sender が BAL privileges を opt-in しており、かつその app が BAL exception を満たす必要がある。
- sender 側 opt-in では `MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` が推奨される。この mode は、`PendingIntent` 送信時に sender app が画面上で visible な場合だけ許可するため、ユーザー操作に紐づく起動であることを強める。

<a id="解釈interpretation"></a>

##### 解釈

この変更は、background から Activity を起動できる条件を targetSdkVersion 37 以上でより限定する Activity launch security change である。ユーザーに見えている文脈からの起動は `ALLOW_IF_VISIBLE` で許可し、visible でない状態からの起動は通知タップなど、より明示的な user interaction path に寄せることが求められる。

通知タップについては、system が通知の `PendingIntent` を送信する flow であり、公式 guide 上も許可例外として扱われる。そのため、他アプリ操作中に Foreground Service notification や push notification をユーザーがタップし、通知の Activity `PendingIntent` が直接 Activity を起動する場合は、通常 BAL 制限の主な問題ではない。一方、通知タップ後に broadcast receiver / service / 非同期 callback を挟み、その component から改めて Activity を起動する実装では、system-sent notification tap の例外から外れる可能性があるため、別途確認が必要である。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

##### チェックアウト状態

根拠利用前に確認したコマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list android-17.0.0_r1
```

結果:
- `frameworks-base` working tree: clean at the time of investigation.
- 比較元タグ: `android-16.0.0_r4` exists.
- 比較先タグ: `android-17.0.0_r1` exists.

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `core/java/android/app/ActivityOptions.java`
- `core/java/android/app/PendingIntent.java`
- `core/java/android/content/IntentSender.java`
- `services/core/java/com/android/server/wm/BackgroundActivityStartController.java`
- `services/core/java/com/android/server/wm/ActivityStarter.java`
- `services/core/java/com/android/server/wm/ActivityTaskManagerService.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 16 baseline | Android 17 behavior | 関連性 |
| --- | --- | --- | --- |
| `ActivityOptions.MODE_BACKGROUND_ACTIVITY_START_ALLOWED` | BAL broad opt-in として利用 | deprecated。`ALLOW_IF_VISIBLE` / `ALLOW_ALWAYS` への移行を案内 | 公式文書の legacy constant migration。 |
| `ActivityOptions.MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` | 既存だが Android 17 で推奨 migration path として強調 | visible window を持つ場合だけ BAL privileges を付与する mode | 推奨される granular control。 |
| `ActivityOptions.MODE_BACKGROUND_ACTIVITY_START_ALLOW_ALWAYS` | 既存だが Android 17 で broad privilege として明確化 | privileged context を含む広い BAL privileges を付与 | 特殊用途向けの強い opt-in。 |
| `BackgroundActivityStartController.ASM_RESTRICTIONS` | ChangeId はあるが Android 17 target までは disabled | `@EnabledAfter(targetSdkVersion = BAKLAVA)` により targetSdkVersion 37 以上で enabled | targetSdkVersion ゲートの中核 evidence。 |
| `checkBackgroundActivityStartAllowedByCaller` | broad BAL exemption を評価 | `ALLOW_IF_VISIBLE` では caller visible / non-app visible / foreground process のみ評価 | visible-only mode の enforcement。 |
| `checkBackgroundActivityStartAllowedByRealCaller` | broad BAL exemption を評価 | `ALLOW_IF_VISIBLE` では real caller visible / foreground 系のみ評価。`ALLOW_ALWAYS` で permission / allowlist 系を評価 | IntentSender / PendingIntent sender 側の enforcement。 |

Source context の補足:
- 入口 / 呼出元: `PendingIntent.send()` / `IntentSender` 実行時に `ActivityOptions` の BAL mode が `BackgroundActivityStartController` へ渡る。
- 関連性: Activity 起動の可否を最終的に判断する WM policy が、ActivityOptions の mode と caller visibility を使って BAL を許可 / 拒否する。
- Baseline Android behavior: Android 16 target 相当では `ASM_RESTRICTIONS` が compat デフォルト無効。
- Target Android behavior: Android 17 / targetSdkVersion 37 以上では `ASM_RESTRICTIONS` が enabled になり、visible-only / always の granular mode に基づく判定が適用される。
- Source diff type: changed condition / gate、changed default、added API guidance。
- Excluded code paths: ordinary foreground `startActivity`、accessibility global actions、drag and drop など BAL / IntentSender 起動と直接関係しない activity launch path は除外した。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 観測した diff | 解釈 | Behavior Change との関連 | 信頼度 |
| --- | --- | --- | --- |
| `ASM_RESTRICTIONS` `@EnabledAfter(BAKLAVA)` | changed condition / gate | Android 17 target で Activity Security rules が enabled | High |
| `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` deprecated | changed API guidance | broad opt-in から granular mode への移行を促す | High |
| `ALLOW_IF_VISIBLE` visible-only branch | changed behavior | visible な caller / real caller だけ BAL privileges を許可 | High |
| `ALLOW_ALWAYS` broad exemption branch | changed behavior | 常時許可が必要な特殊用途を explicit opt-in に分離 | High |

<a id="事実観察仮説結論"></a>

#### 事実・観察・仮説・調査上の結論

<a id="事実facts"></a>

##### 事実

- `frameworks-base` の `android-16.0.0_r4` と `android-17.0.0_r1` tag は存在し、調査時点の working tree は clean。
- `ActivityOptions.MODE_BACKGROUND_ACTIVITY_START_ALLOWED` は deprecated で、`ALLOW_IF_VISIBLE` / `ALLOW_ALWAYS` への移行を案内している。
- `MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` は app が visible window を持つ場合だけ BAL privileges を付与する。
- `MODE_BACKGROUND_ACTIVITY_START_ALLOW_ALWAYS` は privileged context を含む広い BAL privileges を付与する。
- `BackgroundActivityStartController.ASM_RESTRICTIONS = 230590090L` は `@EnabledAfter(targetSdkVersion = BAKLAVA)` と `@Overridable` を持つ。
- `ALLOW_IF_VISIBLE` の場合、caller / real caller の判定は visible / foreground 系 check に限定される。

<a id="観察observations"></a>

##### 観察

- 公式文書の「secure-by-default」「IntentSender への BAL protection 拡張」は、AOSP 上では `ActivityOptions` の granular modes と WM の BAL evaluation branch として確認できる。
- `ALLOW_ALWAYS` は従来の broad allow と近いが、名前と documentation がより明示的になり、通常用途では `ALLOW_IF_VISIBLE` が推奨される。
- `ASM_RESTRICTIONS` は targetSdkVersion 37 以上で有効になるため、OS update だけではなく target update 時の互換性リスクとして扱うべきである。

<a id="仮説hypotheses"></a>

##### 仮説

- strict mode / lint checks は `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` や broad PendingIntent BAL opt-in の利用を検出し、Android 17 target 移行前の修正を促す目的で追加されている。

<a id="結論conclusions"></a>

##### 調査上の結論

- この Behavior Change は `TARGET_SDK_37_CONDITIONAL` と分類する。
- PendingIntent / IntentSender 経由で background activity start を許可しているアプリは、targetSdkVersion 37 で `ALLOW_IF_VISIBLE` または `ALLOW_ALWAYS` への明示的な移行判断が必要。
- 通常用途では `ALLOW_IF_VISIBLE` を優先し、visible でない状態からの画面起動は通知などの user-mediated path へ寄せるべきである。
- Foreground Service や通知を使っていても、それ自体が background Activity 起動を常に許可するわけではない。ユーザーが通知、popup、visible Activity 上のボタンを明示的にタップして PendingIntent / IntentSender を実行する flow では影響は限定的と考えられる一方、service / receiver がユーザー操作なしで Activity を前面表示しようとする flow は制限対象になり得る。
- 他アプリを操作中に Foreground Service notification や push notification をユーザーがタップする flow は、通知 `contentIntent` / action の PendingIntent が直接 Activity を開く限り user-mediated launch として扱えるため、通常は BAL 制限の主な問題ではない。ただし、通知タップ後に broadcast receiver / service を挟み、その component から改めて Activity を起動する notification trampoline 型の実装や、tap 後に非同期処理を経て background から起動する実装は別途制限対象になり得る。
- 信頼度は High。AOSP targetSdk gate、API deprecation、visible-only enforcement branch が確認できた。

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
- https://developer.android.com/guide/components/activities/secure-bal
- https://developer.android.com/reference/android/app/ActivityOptions#MODE_BACKGROUND_ACTIVITY_START_ALLOWED
- https://developer.android.com/reference/android/app/ActivityOptions#MODE_BACKGROUND_ACTIVITY_START_ALLOW_ALWAYS
- https://developer.android.com/reference/android/app/ActivityOptions#MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE
- https://developer.android.com/reference/android/content/IntentSender

セクション:
- Activity Security

ページ種別:
- Android 17 以上をターゲットにするアプリ

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-18

<a id="信頼度confidence"></a>

##### 信頼度

- High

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

<a id="事実facts-1"></a>

##### 事実

- `android-16.0.0_r4` と `android-17.0.0_r1` は 2026-08-22 時点の最新通常リリースタグである。
- 上表に再検証時の working tree 状態を記録し、official remote、両タグ、解決済み commit を確認した。展開中または dirty の working tree は根拠に使用していない。
- 公式 section と AOSP evidence の比較 pair は一致している。

<a id="観察observations-1"></a>

##### 観察

- 最新タグが変わっていないため、今回の再検証で既存の source diff 解釈を変更する新しい AOSP tag evidence は生じなかった。
- report 内に残る Medium / Low confidence、OEM / Mainline / QPR 条件、未確認の module enforcement は解消したものとして扱わない。

<a id="仮説hypotheses-1"></a>

##### 仮説

- 新しい仮説は追加しない。既存本文で仮説または可能性として記載した事項は、実機・製品 build・未確認 module の evidence が得られるまで事実へ昇格しない。

<a id="結論conclusions-1"></a>

##### 調査上の結論

- 既存本文の主分類、confidence、対応候補を維持する。既存の不足根拠がある場合はその制約も維持する。
- 全件再検証の横断記録は [`android17/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 17 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/target/security/activity-security-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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
| Android 17 / targetSdkVersion 36 | compat default では `ASM_RESTRICTIONS` disabled。 |
| Android 17 / targetSdkVersion 37 + `ALLOW_IF_VISIBLE` | caller / real caller が visible / foreground の場合に限定して BAL を許可。 |
| Android 17 / targetSdkVersion 37 + `ALLOW_ALWAYS` | BAL permission、SYSTEM_ALERT_WINDOW、allowlist など広い exemption を評価。特殊用途向け。 |

<a id="根拠evidence"></a>

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-17
- 公式 Activity security guide: https://developer.android.com/guide/components/activities/secure-bal
- AOSP: `core/java/android/app/ActivityOptions.java` の `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` は deprecated。
- AOSP: `MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` は visible window がある場合だけ BAL privileges を付与。
- AOSP: `MODE_BACKGROUND_ACTIVITY_START_ALLOW_ALWAYS` は広い BAL privileges を付与する特殊用途向け mode。
- AOSP: `services/core/java/com/android/server/wm/BackgroundActivityStartController.java` の `ASM_RESTRICTIONS = 230590090L`
- AOSP: `ASM_RESTRICTIONS` は `@EnabledAfter(targetSdkVersion = BAKLAVA)` かつ `@Overridable`。
- AOSP: `ALLOW_IF_VISIBLE` の場合、caller / real caller visible / foreground 系 check に限定される。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](activity-security.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
