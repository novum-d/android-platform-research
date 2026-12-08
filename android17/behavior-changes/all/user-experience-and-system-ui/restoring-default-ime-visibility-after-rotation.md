<a id="rotation-後の-default-ime-visibility-復元"></a>

# 回転後の既定IME表示状態の復元

## 結論と対応

Android17ではActivity再生成時、以前表示されていたことだけを理由にIMEが自動復元されないと公式文書が説明する。r2のWMSはflag有効時にwindowの明示表示要求を参照するが、TaskSnapshotのIME surfaceによる別の復元経路も残る。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 回転後のIME表示が必要な画面で明示要求・windowSoftInputMode・focus設計を確認する。

### 主な未確認・制約

- flagの出荷既定値とsnapshot/lifecycle別の実機復元は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Activityがconfiguration changeを処理せず再生成される場合。
- 確認経路にはtarget37 gateなし。snapshot fallbackとは分ける。

### OS更新・targetSdkVersion・Compat条件

WindowManagerService.shouldRestoreImeVisibility(): disableImeRestoreOnActivityCreate → isRequestedVisible(ime); else mLastImeShown; 最後にsnapshot.hasImeSurface()。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 回転後のIME表示が必要な画面で明示要求・windowSoftInputMode・focus設計を確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4にもdisableImeRestoreOnActivityCreate分岐がある。falseならActivity.mLastImeShown、trueならwindow明示要求を評価し、TaskSnapshotのfallbackもある。出荷flag状態は未確認。
- 比較先・旧target（36）の期待挙動: Android17/target36でも同じflag条件。以前表示されていたというActivity記録だけに依存する復元と、window明示要求/snapshot経路を分ける。
- 比較先・新target（37）の期待挙動: Android17/target37も同条件でtarget37 gateは確認していない。IMEが絶対に復元しないという期待にはせず、focus/softInputMode/snapshot等をそろえる。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- flagの出荷既定値とsnapshot/lifecycle別の実機復元は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Restoring default IME visibility after rotation](https://developer.android.com/about/versions/17/behavior-changes-all#ime-rotate)
- 検証対象の説明: アプリ未処理のconfiguration change後には以前のIME表示状態を復元せず、必要なら明示要求する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `services/core/java/com/android/server/wm/WindowManagerService.java` — `shouldRestoreImeVisibility`。flag有効時はwindowの明示IME要求、無効時はActivityのmLastImeShownを評価する。その後にTaskSnapshot.hasImeSurfaceのfallbackが残るため絶対に復元しないとは言わない。
- `platform/frameworks/base` / `services/core/java/com/android/server/inputmethod/ImeVisibilityStateComputer.java` — `shouldRestoreImeVisibility`。inputmethod側がWMSの復元判定を使うcaller。softInputMode、window focusとshow requestに基づく表示判断を接続。
- `platform/frameworks/base` / `services/core/java/com/android/server/wm/ActivityRecord.java` — `mLastImeShown`。Activityの以前のIME表示状態を保持するfield。新flag有効時にこのfieldだけでは復元条件にならないことを対照する。

### 差分解釈

Android16r4にも同flag/branchがある。公式17挙動とsourcepathの対応は確認したが、16→17のflag配布default差は未確認。

比較元で確認した挙動: Android16r4にもdisableImeRestoreOnActivityCreate分岐がある。falseならActivity.mLastImeShown、trueならwindow明示要求を評価し、TaskSnapshotのfallbackもある。出荷flag状態は未確認。

Android 17 r1 → r2で再確認した点: r1→r2で当該分岐の実質変更なし。16r4にもflag分岐があり、sourceだけで17での出荷default切替までは証明できない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「WindowManagerService.shouldRestoreImeVisibility(): disableImeRestoreOnActivityCreate → isRequestedVisible(ime); else mLastImeShown; 最後にsnapshot.hasImeSurface()。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

flagの出荷既定値とsnapshot/lifecycle別の実機復元は未検証。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android17ではActivity再生成時、以前表示されていたことだけを理由にIMEが自動復元されないと公式文書が説明する。r2のWMSはflag有効時にwindowの明示表示要求を参照するが、TaskSnapshotのIME surfaceによる別の復元経路も残る。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [回転後の既定IME表示状態の復元の要約](../../../summaries/all/user-experience-and-system-ui/restoring-default-ime-visibility-after-rotation-summary.md)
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
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/wm/WindowManagerService.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/wm/WindowManagerService.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/inputmethod/ImeVisibilityStateComputer.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/inputmethod/ImeVisibilityStateComputer.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/wm/WindowManagerInternal.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/wm/WindowManagerInternal.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/wm/ActivityRecord.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/wm/ActivityRecord.java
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
- 今回の差分解釈: r1→r2で当該分岐の実質変更なし。16r4にもflag分岐があり、sourceだけで17での出荷default切替までは証明できない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、rotation などの configuration change が発生し、その変更を app 自身が処理しない場合、変更前に表示されていた IME / soft keyboard visibility が自動復元されない、と公式文書は説明している。

Android 17 AOSP の `WindowManagerService.shouldRestoreImeVisibility()` は、`disable_ime_restore_on_activity_create` flag が有効な場合、Activity に保存された `mLastImeShown` ではなく、対象 window が明示的に IME visibility を request しているかを確認する。つまり、Activity recreation 後に「前回 IME が表示されていた」という状態だけでは復元根拠にならず、app 側の明示的な表示要求が重要になる。

確認済みの source path には targetSdkVersion ゲートがないため、分類は `OS_UPDATE_ALL_APPS` とする。ただし同じ flag と分岐は `android-16.0.0_r4` にも存在し、`frameworks-base` の tag diff だけでは Android 17 release での flag default 有効化を確認できないため、信頼度は Medium とする。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

#### 最初に確認する対応候補

- rotation / configuration change 後も keyboard 表示が必要な screen を棚卸しする。

- manifest で妥当な場合は `android:windowSoftInputMode="stateAlwaysVisible"` を検討する。

- Activity recreation 後に keyboard が必要な場合は、focus 設定後に `WindowInsetsController.show(WindowInsets.Type.ime())` などで明示 request する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 同じflagと分岐がAndroid 16にも存在するため、`frameworks-base`のタグ差分だけではAndroid 17リリースでのflag既定有効化を確認できない。
- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- OS_UPDATE_ALL_APPS

公式文書からの初期適用条件判断:
- 公式文書は Android 17 の `Behavior changes: all apps` ページにこの項目を掲載している。
- 原文は、Android 17 から device configuration change、たとえば rotation が発生し、それを app 自身が処理しない場合、以前の IME visibility は復元されないと説明している。
- 原文には targetSdkVersion 条件は記載されていない。
- Android 17 AOSP 根拠 上も `targetSdkVersion` / compat ChangeId gate は確認できなかった。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | Yes / 条件付き | `behavior-changes-all` 掲載項目であり、AOSP の IME restore 判断に targetSdkVersion ゲートは見つからない。 |
| targetSdkVersion 37 以上が必要か | No | `WindowManagerService.shouldRestoreImeVisibility()` と `ImeVisibilityStateComputer.shouldRestoreImeVisibility()` に targetSdkVersion 分岐はない。 |
| 追加の実行時条件があるか | ある | configuration change 後の Activity recreation、focused editor、IME visibility restore 判断、明示的な IME 表示要求の有無に依存する。 |
| Compat Change ID が関係するか | 確認できず | `@ChangeId` / `CompatChanges.isChangeEnabled` は該当 path で確認できなかった。実装は aconfig flag `disable_ime_restore_on_activity_create` を参照する。 |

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
- Androidバージョン: 公式文書上は Android 17 以上。
- targetSdkVersion: 条件なし。AOSP の確認済み path に targetSdkVersion ゲートはない。
- 端末・形態: rotation など configuration change が発生する端末状態。
- 権限・API・コンポーネント条件: IME / soft keyboard、focused text field、`android:windowSoftInputMode`、`WindowInsetsController.show()`、`InputMethodManager`。
- アプリ・プロセス状態の条件: app が configuration change を自身で処理せず、Activity recreation 後に以前の IME visibility が自動復元されることを期待している場合。変更後も keyboard が必要なら app が明示的に表示要求する必要がある。

Compat framework:
- Change ID: 確認できず
- 変更名: なし
- 既定状態: compat framework では確認できず
- テスト時の切り替え可否: compat change としての切り替えは未確認。実装は aconfig flag `disable_ime_restore_on_activity_create` を参照する。

分類信頼度:
- Medium

分類根拠:
- 公式ドキュメントページ: `behavior-changes-all`
- 検証対象の適用条件文: Android 17 から、app が処理しない configuration change 後に previous IME visibility は復元されない。
- AOSPのtargetSdkVersion条件: 確認した IME restore path では見つからない。
- Compat frameworkの項目: 見つからない。
- 補足: `frameworks-base`上ではAndroid 16 tagにも同じaconfig flagと`WindowManagerService`分岐が存在するため、Android 17で実際に有効になる条件はrelease flag/config側の差分で説明される可能性がある。

<a id="適用条件applicability"></a>

#### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

##### OS アップデート時の挙動

- Android 17 に OS アップデートしただけで適用されるか: Yes / 条件付き。
- targetSdkVersion に依存しない根拠: 公式文書は all apps ページに掲載し、targetSdkVersion 条件を示していない。AOSP の確認済み path に targetSdkVersion ゲートはない。
- Android 16以前での挙動: tag上の`frameworks-base`には同じflagと分岐が存在するため、Android 16 releaseで実際に観測される挙動はflag default / release configに依存する可能性がある。公式文書はAndroid 17からの挙動変更として説明している。

<a id="targetsdkversion-37-以上での挙動targetsdkversion-37-behavior"></a>

##### targetSdkVersion 37 以上での挙動

- targetSdkVersion 37 以上で適用されるか: targetSdkVersion 37 は必要条件ではない。
- Android 17 / targetSdkVersion 36: 条件を満たす場合、previous IME visibility は自動復元されない想定。
- Android 17 / targetSdkVersion 37: targetSdkVersion 36 と同じ想定。
- opt-out / temporary override の有無: 公式文書に app 向け opt-out は記載されていない。対応は明示的な IME 表示要求。

<a id="その他の条件other-conditions"></a>

##### その他の条件

- 端末・形態: rotation など configuration change が発生する端末状態。
- app configuration handling: app が configuration change を自身で処理しない場合が主対象。
- UI state: text input があり、変更後も keyboard を表示しておく必要がある screen。
- API usage: `android:windowSoftInputMode`、`WindowInsetsController.show(WindowInsets.Type.ime())`、`InputMethodManager.showSoftInput()`、focus management。
- not affected / lower risk: rotation 後に keyboard 表示を必要としない screen、入力欄がない screen、app 側で configuration change と IME 表示を明示的に制御している screen。

#### 開発者影響

影響を受ける可能性がある app:
- 検索画面、ログイン画面、チャット画面、メモ入力、業務入力フォームなど、rotation 後も keyboard 表示を継続したい screen。
- `EditText` / text field に focus がある状態で rotation し、Activity recreation 後に keyboard が自動で戻ることを期待している app。
- E2E テストや UI テストで「rotation 後も keyboard が表示されている」ことを前提にしている app。

影響が限定的な app:
- rotation 後に keyboard 表示を必要としない app。
- 入力欄がない screen。
- app 側で configuration change を処理し、必要なタイミングで明示的に IME 表示を request している app。

ユーザー影響:
- rotation 後に keyboard が閉じたままになり、ユーザーが再度 text field を tap する必要が出る。
- 入力継続が重要な画面では、手戻り感や入力中断として見える可能性がある。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-line--slack--gmail-のメッセージ作成画面"></a>

##### 例1: LINE / Slack / Gmail のメッセージ作成画面

- 具体サービス例: LINE、Slack、Gmail、Microsoft Outlook。
- 影響を受ける実装パターン: text field に focus がある状態で端末回転後、system の IME 自動復元に依存して compose field へ戻す実装。
- 発生条件: Android 17 で app が configuration change を処理せず Activity が recreate され、IME 表示を明示 request していない場合。
- ユーザーに見える症状: 返信やメール作成中に回転すると keyboard が閉じ、再度入力欄を tap する必要が出る可能性。
- 技術的に起きていること: window focus は復元されても、変更前に表示されていた IME visibility を system が自動復元しない。
- 推奨対応シーン: chat compose、email compose、comment input など入力継続性が重要な画面。
- 検証観点: portrait / landscape 切替、Activity recreation、`windowSoftInputMode`、`WindowInsetsController.show()` の有無。
- 根拠: 公式文書、`ImeVisibilityStateComputer.shouldRestoreImeVisibility()` / WindowManager IME restore path の AOSP source context。
- Confidence（信頼度）: Medium。
- 注意: 上記サービスで発生確認した事実ではない。実際の影響は Activity lifecycle と IME 表示制御に依存する。

<a id="例2example-2-google-docs--microsoft-excel--notion-の編集画面"></a>

##### 例2: Google Docs / Microsoft Excel / Notion の編集画面

- 具体サービス例: Google Docs、Microsoft Excel、Notion、Airtable。
- 影響を受ける実装パターン: rotation 後も同じセル・段落・入力欄で keyboard が開いたままになることを前提にした編集 UI。
- 発生条件: Android 17 で configuration change 後に focus / IME visibility を app が再適用しない場合。
- ユーザーに見える症状: 表計算や文書入力中に keyboard が閉じ、連続入力が中断される可能性。
- 技術的に起きていること: app が IME visibility を lifecycle 内で明示しないと、system は以前の keyboard 表示状態を既定では復元しない。
- 推奨対応シーン: tablet / foldable / landscape 対応の編集画面、入力欄が多数ある業務フォーム。
- 検証観点: focus restore、selection restore、keyboard visibility、hardware keyboard 接続時との差分。
- 根拠: 公式文書と report の OS update behavior / recommended action。
- Confidence（信頼度）: Medium。
- 注意: 上記サービスで発生確認した事実ではない。入力画面の lifecycle 実装ごとに確認が必要。

<a id="顧客向け説明customer-facing-explanation"></a>

#### 顧客向け説明

Android 17 では、画面回転などで app が処理しない configuration change が発生した後、変更前に表示されていた keyboard は system によって自動復元されません。

rotation 後も keyboard を表示したい画面では、`android:windowSoftInputMode="stateAlwaysVisible"` を設定するか、Activity lifecycle 内で `WindowInsetsController.show(WindowInsets.Type.ime())` などを使って明示的に IME 表示を request してください。targetSdkVersion 37 への変更だけで発生する差分ではなく、Android 17 端末上で条件を満たす入力画面に影響する可能性があります。

### 対応と検証

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

開発者向け対応候補:
- rotation / configuration change 後も keyboard 表示が必要な screen を棚卸しする。
- manifest で妥当な場合は `android:windowSoftInputMode="stateAlwaysVisible"` を検討する。
- Activity recreation 後に keyboard が必要な場合は、focus 設定後に `WindowInsetsController.show(WindowInsets.Type.ime())` などで明示 request する。
- app が `configChanges` を処理する場合は、`onConfigurationChanged()` 内で focus と IME visibility の期待状態を再適用する。
- Android 17 / targetSdkVersion 36 と Android 17 / targetSdkVersion 37 の両方で、rotation 前後の focus と IME visibility を確認する。

<a id="テスト観点test-matrix"></a>

#### 検証観点

| 端末 OS | targetSdkVersion | 条件 | 期待挙動 |
| --- | --- | --- | --- |
| Android 16 | 36 | keyboard 表示中に rotation、app は configuration change を処理しない | baseline。release flag/config により restore 挙動が異なる可能性があるため実機確認する。 |
| Android 17 | 36 | keyboard 表示中に rotation、app は configuration change を処理しない | previous IME visibility は自動復元されない想定。 |
| Android 17 | 37 | keyboard 表示中に rotation、app は configuration change を処理しない | targetSdkVersion 36 と同じ想定。 |
| Android 17 | 37 | `stateAlwaysVisible` または programmatic show を使用 | keyboard が必要な画面では明示 request により表示される想定。 |

<a id="未解決事項open-questions"></a>

#### 未解決事項

- Android 17 release build で `disable_ime_restore_on_activity_create` がどの release flag/config により有効化されるか。
- Android 16 release build で同 flag が無効だったことを、frameworks-base 以外の release config evidence で確認できるか。
- foldable / multi-window / hardware keyboard 接続時など、rotation 以外の configuration change で同じ扱いになるか。

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

Page title:
- Behavior changes: all apps

Page URL:
- https://developer.android.com/about/versions/17/behavior-changes-all

ページ種別:
- all apps

Section title:
- Restoring default IME visibility after rotation

検証対象の原文:
- Beginning with Android 17, when the device's configuration changes, for example through rotation, and this is not handled by the app itself, the previous IME visibility is not restored.
- If the app needs the keyboard to be visible after an unhandled configuration change, the app must explicitly request it.
- Mitigation options are setting `android:windowSoftInputMode` to `stateAlwaysVisible`, requesting the soft keyboard in `Activity.onCreate()`, or adding / using `onConfigurationChanged()`.

<a id="解釈interpretation"></a>

##### 解釈

この変更は、configuration change 後の IME visibility restoration default を変える挙動変更である。Android 17 では、app が configuration change を処理していない場合、system は previous IME visibility を自動復元しない。keyboard が必要な screen では、manifest または code で明示的に表示要求を行う。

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
- `core/java/android/view/inputmethod/flags.aconfig`
- `services/core/java/com/android/server/inputmethod/ImeVisibilityStateComputer.java`
- `services/core/java/com/android/server/wm/WindowManagerInternal.java`
- `services/core/java/com/android/server/wm/WindowManagerService.java`
- `services/core/java/com/android/server/wm/ActivityRecord.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 16 の基準挙動（baseline） | Android 17 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `core/java/android/view/inputmethod/flags.aconfig` / `disable_ime_restore_on_activity_create` | flag 定義は存在する | flag 定義は存在する。説明は Activity recreation、たとえば rotation 後の明示 request なし IME restore を無効化するもの | Behavior Change の文言と直接一致する feature flag |
| `ImeVisibilityStateComputer.computeState()` | focused editor かつ `shouldRestoreImeVisibility(state)` が true の場合、`SHOW_RESTORE_IME_VISIBILITY` で IME 表示を復元する | 同じ caller path | IME visibility restore を実際に show decision へ変換する entry point |
| `ImeVisibilityStateComputer.shouldRestoreImeVisibility()` | `SOFT_INPUT_STATE_ALWAYS_HIDDEN`、または forward navigation 付き `SOFT_INPUT_STATE_HIDDEN` では restore しない。その後 WM に問い合わせる | 同じ condition。targetSdkVersion ゲートはない | `windowSoftInputMode` の hidden 系例外を反映し、WM 側 restore 判断へ接続する |
| `WindowManagerInternal.shouldRestoreImeVisibility()` | IME target window について restore 可否を WM に問い合わせる抽象 API | 同じ API | inputmethod service と window manager の境界 |
| `WindowManagerService.shouldRestoreImeVisibility()` | `disableImeRestoreOnActivityCreate()` が true の場合は `imeTargetWindow.isRequestedVisible(WindowInsets.Type.ime())` を優先し、false の場合は `ActivityRecord.mLastImeShown` を restore 根拠にする。その後 task snapshot の IME surface も確認する | 同じ構造。targetSdkVersion ゲートはない | previous IME visibility を復元するかどうかの中心判断。flag 有効時は明示 request がある場合だけ Activity recreate 後の restore を許す方向になる |
| `ActivityRecord.mLastImeShown` | Activity 非表示時に IME がその Activity に表示されていたかを記録する | 同じ state | flag 無効時に previous IME visibility restore の根拠になる保存状態 |

<a id="実装-pathruntime-path"></a>

<a id="実装-path"></a>

##### 実装経路

想定される path:
1. rotation などの configuration change が発生する。
2. app が configuration change を自身で処理しない場合、Activity recreation が起きる。
3. 新しい window が focused editor を持つと、`ImeVisibilityStateComputer.computeState()` が IME visibility を計算する。
4. `shouldRestoreImeVisibility()` が true の場合だけ `SHOW_RESTORE_IME_VISIBILITY` として IME を表示する。
5. `WindowManagerService.shouldRestoreImeVisibility()` では、`disable_ime_restore_on_activity_create` が有効な場合、`mLastImeShown` ではなく `isRequestedVisible(WindowInsets.Type.ime())` を restore 根拠として扱う。
6. app が `stateAlwaysVisible` や `WindowInsetsController.show(WindowInsets.Type.ime())` などで明示的に要求していない場合、previous IME visibility は復元されにくくなる。

<a id="差分確認diff-review"></a>

##### 差分確認

確認コマンド:

```bash
git -C frameworks-base diff android-16.0.0_r4 android-17.0.0_r1 -- \
  core/java/android/view/inputmethod/flags.aconfig \
  services/core/java/com/android/server/inputmethod/ImeVisibilityStateComputer.java \
  services/core/java/com/android/server/wm/WindowManagerService.java
```

確認結果:
- `disable_ime_restore_on_activity_create` flag は Android 17 tag に存在する。
- 同じ flag は `android-16.0.0_r4` にも存在する。
- `WindowManagerService.shouldRestoreImeVisibility()` の core condition も `android-16.0.0_r4` と `android-17.0.0_r1` の両方に存在する。
- 確認済み path では `targetSdkVersion`、`@ChangeId`、`CompatChanges.isChangeEnabled` は見つからない。

差分解釈:
- Source diff type: changed default / changed condition の候補。ただし `frameworks-base` の比較だけでは flag default の release 有効化差分は確認できない。
- Behavior Change を支える evidence: Android 17 tag 上の code path は、flag 有効時に previous `mLastImeShown` ではなく明示的な IME visibility request を restore 根拠にする。
- 分類を支える evidence: targetSdkVersion ゲートが見つからないため、公式文書の all apps 記述と合わせて `OS_UPDATE_ALL_APPS` と判断する。

<a id="関連しない--除外した-path"></a>

##### 関連しない / 除外した経路

- `WindowManagerService.shouldRestoreImeVisibility()` 内の task snapshot `hasImeSurface()` は、task snapshot に IME surface が残っている場合の restore 判断であり、targetSdkVersion ゲートではない。
- `SOFT_INPUT_STATE_ALWAYS_HIDDEN` と forward navigation 付き `SOFT_INPUT_STATE_HIDDEN` は既存の softInputMode 例外であり、Android 17 固有の targetSdk gate ではない。
- `InputMethodUtils.isSoftInputModeStateVisibleAllowed(int targetSdkVersion, ...)` は soft input mode state visible の別制約であり、本項目の Activity recreation 後の previous IME visibility restore 抑止 path とは分けて扱う。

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
- https://developer.android.com/guide/topics/manifest/activity-element#wsoft
- https://developer.android.com/reference/android/app/Activity#onCreate(android.os.Bundle)
- https://developer.android.com/reference/android/app/Activity#onConfigurationChanged(android.content.res.Configuration)
- https://developer.android.com/reference/android/view/WindowInsetsController#show(int)

セクション:
- Restoring default IME visibility after rotation

ページ種別:
- Behavior changes: all apps

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-18

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

理由:
- 公式文書と Android 17 `frameworks-base` 上の実装 path は一致している。
- 実装 path に targetSdkVersion ゲートは見つからない。
- ただし `disable_ime_restore_on_activity_create` は `android-16.0.0_r4` にも存在し、`android-16.0.0_r4` -> `android-17.0.0_r1` の `frameworks-base` 差分だけでは flag default / release config の有効化差分を確認できない。そのため High confidence にはしない。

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

[関連要約](../../../summaries/all/user-experience-and-system-ui/restoring-default-ime-visibility-after-rotation-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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
| Android 17 / targetSdkVersion 36 | 条件を満たす場合、unhandled configuration change 後に previous IME visibility は自動復元されない想定。 |
| Android 17 / targetSdkVersion 37 | targetSdkVersion 36 と同じ想定。targetSdkVersion 37 は必要条件ではない。 |
| Android 17 / targetSdkVersion 37 + 明示 IME 表示要求 | `stateAlwaysVisible` や programmatic show により、必要な画面で keyboard 表示を request できる。 |

<a id="テストマトリクス"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 16 | 36 | baseline。release flag/config により restore 挙動が異なる可能性があるため実機確認する。 |
| Android 17 | 36 | previous IME visibility は自動復元されない想定。 |
| Android 17 | 37 | targetSdkVersion 36 と同じ期待。targetSdkVersion 条件は確認されていない。 |

#### 顧客向け説明

Android 17 では、画面回転などで app が処理しない configuration change が発生した後、変更前に表示されていた keyboard は system によって自動復元されません。

rotation 後も keyboard を表示したい場合は、`android:windowSoftInputMode="stateAlwaysVisible"` を設定するか、`Activity.onCreate()` または `onConfigurationChanged()` で明示的に IME 表示を request してください。

<a id="根拠evidence"></a>

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-all
- 検証対象の原文: Android 17 から、app が処理しない configuration change 後に previous IME visibility は復元されない。
- AOSP ファイル: `core/java/android/view/inputmethod/flags.aconfig`, `services/core/java/com/android/server/inputmethod/ImeVisibilityStateComputer.java`, `services/core/java/com/android/server/wm/WindowManagerService.java`, `services/core/java/com/android/server/wm/ActivityRecord.java`
- AOSP ソース文脈: `ImeVisibilityStateComputer.computeState()` が restore 判断を show decision へ変換し、`WindowManagerService.shouldRestoreImeVisibility()` が `disableImeRestoreOnActivityCreate()` 有効時に明示的な IME visibility request を restore 根拠にする。
- 差分解釈: changed default / changed condition の候補。ただし同 flag と分岐は `android-16.0.0_r4` にも存在し、`frameworks-base` だけでは release flag/config の有効化差分を確認できない。
- ゲート結論: targetSdkVersion ゲートと compat ChangeId は確認できない。分類は `OS_UPDATE_ALL_APPS`、confidence は Medium。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](restoring-default-ime-visibility-after-rotation.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
