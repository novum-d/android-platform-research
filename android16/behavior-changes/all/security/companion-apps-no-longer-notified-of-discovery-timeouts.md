<a id="companion-apps-no-longer-notified-of-discovery-timeouts-調査レポート"></a>

# コンパニオンアプリへの探索タイムアウト通知の廃止 - 調査レポート

## 結論と対応

CDMの探索タイムアウトはアプリへ専用結果を直接返さず、ダイアログ終了後RESULT_USER_REJECTEDで通知する。 runtime処理変更。r36のFINISHED_TIMEOUT→cancel(RESULT_DISCOVERY_TIMEOUT)を削除し、r4はtimeoutメッセージと手動終了へ変更。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- `RESULT_DISCOVERY_TIMEOUT` だけに依存している timeout-specific retry / UI / analytics を棚卸しする。
- Android 16 では `RESULT_USER_REJECTED` が timeout dialog dismissal と user cancellation の両方を表し得る前提で、error message / retry CTA / support log を設計する。
- CDM flow の周辺に app 独自 timeout UI を出している場合、system timeout message と二重表示にならないか確認する。

### 主な未確認・制約

- 当初調査では、この挙動を直接確認するCTS・ユニットテストは検索範囲内で見つかっていない。システムUIの表示とアプリへの結果通知は、実機・エミュレーターで確認する候補として記録されている。
- 20秒/5分はAOSPソース値であり公式が延長上限を保証するものではない。OEM/製品UI実行は未確認。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16上でCDMの探索・associationフローを使用。target無関係。 CDM association discoveryのUI経路。確認した変更にtarget36 gateなし。

### OS更新・targetSdkVersion・Compat条件

CDM association discoveryのUI経路。確認した変更にtarget36 gateなし。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- `RESULT_DISCOVERY_TIMEOUT` だけに依存している timeout-specific retry / UI / analytics を棚卸しする。
- Android 16 では `RESULT_USER_REJECTED` が timeout dialog dismissal と user cancellation の両方を表し得る前提で、error message / retry CTA / support log を設計する。
- CDM flow の周辺に app 独自 timeout UI を出している場合、system timeout message と二重表示にならないか確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android 15 r36のCDM探索は既定20秒でtimeoutし、結果が空ならCompanionAssociationActivityがcancel(RESULT_DISCOVERY_TIMEOUT)へ進む。探索timeoutを起点にアプリへ失敗結果を返す経路がある。
- 比較先・旧target（35）の期待挙動: Android 16 r4／targetSdkVersion 35でも20秒のsoft timeoutで未発見なら探索を延長し、5分のhard timeout後は探索を止めて案内を表示する。timeoutだけでActivityを閉じず、利用者が取り消した時にRESULT_USER_REJECTEDで終了する。
- 比較先・新target（36）の期待挙動: Android 16 r4／targetSdkVersion 36でも35と同じ探索・終了経路を使う。20秒／5分は確認したAOSP値であり、実機やOEM UIで観測した値ではない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 当初調査では、この挙動を直接確認するCTS・ユニットテストは検索範囲内で見つかっていない。システムUIの表示とアプリへの結果通知は、実機・エミュレーターで確認する候補として記録されている。
- 20秒/5分はAOSPソース値であり公式が延長上限を保証するものではない。OEM/製品UI実行は未確認。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Companion apps no longer notified of discovery timeouts](https://developer.android.com/about/versions/16/behavior-changes-all#companion-device-timeout)
- 検証対象の説明: CDMの探索タイムアウトはアプリへ専用結果を直接返さず、ダイアログ終了後RESULT_USER_REJECTEDで通知する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `packages/CompanionDeviceManager/src/com/android/companiondevicemanager/CompanionDeviceDiscoveryService.java` — `TIMEOUT_SOFT|TIMEOUT_HARD|softTimeout\(|stopDiscoveryAndFinish|IN_PROGRESS_EXTENDED`。20秒soft→必要時延長、5分hardで探索停止。
- `platform/frameworks/base` / `packages/CompanionDeviceManager/src/com/android/companiondevicemanager/CompanionAssociationActivity.java` — `onDiscoveryStateChanged|case IN_PROGRESS_EXTENDED|case FINISHED_STOPPED|RESULT_USER_REJECTED`。timeoutはUIに表示し、Activity自動終了をしない。user cancelはrejected結果。

### 差分解釈

runtime処理変更。r36のFINISHED_TIMEOUT→cancel(RESULT_DISCOVERY_TIMEOUT)を削除し、r4はtimeoutメッセージと手動終了へ変更。

比較元で確認した挙動: Android 15 r36のCDM探索は既定20秒でtimeoutし、結果が空ならCompanionAssociationActivityがcancel(RESULT_DISCOVERY_TIMEOUT)へ進む。探索timeoutを起点にアプリへ失敗結果を返す経路がある。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「CDM association discoveryのUI経路。確認した変更にtarget36 gateなし。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

当初調査では、この挙動を直接確認するCTS・ユニットテストは検索範囲内で見つかっていない。システムUIの表示とアプリへの結果通知は、実機・エミュレーターで確認する候補として記録されている。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

CDMの探索タイムアウトはアプリへ専用結果を直接返さず、ダイアログ終了後RESULT_USER_REJECTEDで通知する。 runtime処理変更。r36のFINISHED_TIMEOUT→cancel(RESULT_DISCOVERY_TIMEOUT)を削除し、r4はtimeoutメッセージと手動終了へ変更。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [コンパニオンアプリへの探索タイムアウト通知の廃止 - 調査レポートの要約](../../../summaries/all/security/companion-apps-no-longer-notified-of-discovery-timeouts-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/frameworks/base`

- 公式リモートURL: https://android.googlesource.com/platform/frameworks/base
- チェックアウト先: `frameworks-base`
- 比較元タグ・解決済みコミット: `android-15.0.0_r36` → `396d32905ded85c082232bc510b525c9e372e585`
- 比較先タグ・解決済みコミット: `android-16.0.0_r4` → `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- packages/CompanionDeviceManager/src/com/android/companiondevicemanager/CompanionDeviceDiscoveryService.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- packages/CompanionDeviceManager/src/com/android/companiondevicemanager/CompanionAssociationActivity.java
```

## 所有者の判断

最終優先度:
- TBD by human

判断（Decision）:
- TBD by human

顧客説明優先度:
- TBD by human

リリース判定（Release readiness decision）:
- TBD by human

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: High → High。
- 今回の差分解釈: runtime処理変更。r36のFINISHED_TIMEOUT→cancel(RESULT_DISCOVERY_TIMEOUT)を削除し、r4はtimeoutメッセージと手動終了へ変更。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 では、Companion Device Manager の device discovery が timeout しても、companion app は `RESULT_DISCOVERY_TIMEOUT` を直接受け取らなくなる。代わりに CDM の system UI が timeout message を表示し、ユーザーが flow を閉じると app には `RESULT_USER_REJECTED` が返る。

Android 15 では 20 秒 timeout で discovery を終了し、app に `RESULT_DISCOVERY_TIMEOUT` を返していた。Android 16 では 20 秒は soft timeout になり、未発見なら UI message を出して探索を継続し、5 分 hard timeout またはユーザー操作で終了する。20 秒以内に 1 件以上見つかっている場合は追加探索を止める。

この変更は targetSdkVersion 36 化だけの影響ではない。Android 16 OS 上で CDM pairing / association discovery flow を使い、timeout result、retry、analytics、custom timeout UI に依存するアプリが確認対象になる。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: High

#### 最初に確認する対応候補

- `RESULT_DISCOVERY_TIMEOUT` だけに依存している timeout-specific retry / UI / analytics を棚卸しする。

- Android 16 では `RESULT_USER_REJECTED` が timeout dialog dismissal と user cancellation の両方を表し得る前提で、error message / retry CTA / support log を設計する。

- CDM flow の周辺に app 独自 timeout UI を出している場合、system timeout message と二重表示にならないか確認する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 当初調査では、この挙動を直接確認するCTS・ユニットテストは検索範囲内で見つかっていない。システムUIの表示とアプリへの結果通知は、実機・エミュレーターで確認する候補として記録されている。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `OS_UPDATE_ALL_APPS`

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで適用されるか | Yes / Conditional | 公式 all apps ページ掲載。AOSP の CDM discovery UI / service path で Android 15 から Android 16 への runtime behavior 差分を確認した。影響は `CompanionDeviceManager#associate()` を使う discovery flow に限られる。 |
| targetSdkVersion 36 以上が必要か | No | `CompanionAssociationActivity` / `CompanionDeviceDiscoveryService` / `CompanionDeviceManager` の確認範囲で targetSdkVersion 36 gate は見つからない。 |
| 追加の実行時条件があるか | Yes | Companion Device Manager の pairing / association discovery flow を使い、timeout result や探索時間に依存している場合。 |
| Compat Change ID が関係するか | No / Not found | 公式 compat framework changes ページで `Companion` / `DISCOVERY` / `TIMEOUT` 関連の該当項目は見つからない。AOSP confirmed path でも compat change gate は見つからない。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [x] OS update / all apps on Android 16 regardless of targetSdkVersion
- [ ] targetSdkVersion >= 36 on Android 16+
- [ ] targetSdkVersion >= 36, with additional runtime conditions
- [ ] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] Unknown / needs more evidence

必要な実行時条件:
- Androidバージョン: Android 16
- targetSdkVersion: 条件なし。targetSdkVersion 35 / 36 の両方が影響対象になり得る。
- 端末・形態: 条件なし。
- 権限・API・コンポーネント条件: `CompanionDeviceManager#associate()` / CDM association discovery flow を使うこと。
- アプリ・プロセス状態の条件: discovery timeout、user stop、または first 20 seconds 内の discovery result に依存する pairing flow。

Compat framework:
- Change ID: 見つからない。
- 変更名: N/A
- 既定状態: N/A
- テスト時の切替可否: N/A。`debug.cdm.discovery_timeout` sysprop は discovery timeout を短縮・調整する debug hook として AOSP に存在するが、app compat framework change ではない。

分類信頼度:
- High

分類根拠:
- 公式文書ページ: `behavior-changes-all` の Security section。
- 適用条件の公式記述: Android 16 上の companion device pairing flow の新挙動として説明されている。
- AOSPのtargetSdkVersion条件: 見つからない。
- Compat frameworkの項目: 見つからない。

<a id="変更内容what-changed"></a>

#### 変更内容

##### 変更点

- Android 15:
  - `CompanionDeviceDiscoveryService` は `TIMEOUT_DEFAULT = 20_000L` を使い、timeout 時に `DiscoveryState.FINISHED_TIMEOUT` を設定する。
  - `CompanionAssociationActivity#onDiscoveryStateChanged()` は `FINISHED_TIMEOUT` かつ scan result が空の場合、`cancel(RESULT_DISCOVERY_TIMEOUT, null)` を呼ぶ。
  - app callback / Activity result には timeout reason として `RESULT_DISCOVERY_TIMEOUT` / `REASON_DISCOVERY_TIMEOUT` が流れ得る。
- Android 16:
  - `TIMEOUT_DEFAULT` / `FINISHED_TIMEOUT` / `timeout()` が削除され、`TIMEOUT_SOFT = 20_000L` と `TIMEOUT_HARD = 300_000L` に分かれた。
  - 20 秒 soft timeout 時点で device が 0 件なら `DiscoveryState.IN_PROGRESS_EXTENDED` になり、CDM UI が soft timeout message を表示して探索を続ける。
  - 20 秒 soft timeout 時点で 1 件以上 device がある場合は `stopDiscoveryAndFinish()` を呼び、追加探索を止める。
  - hard timeout / user stop / cancel は `DiscoveryState.FINISHED_STOPPED` に収束し、scan result が空なら hard timeout message を表示する。
  - user が cancel / dismiss すると `cancel(RESULT_USER_REJECTED, null)` により app callback と Activity result に `RESULT_USER_REJECTED` が返る。

<a id="適用条件applicability"></a>

##### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

###### OS アップデート時の挙動

- Android 16 にアップデートしただけで適用されるか: Yes / Conditional。
- targetSdkVersion に依存しない根拠: AOSP confirmed path に targetSdkVersion 36 gate は見つからない。公式文書も all apps ページ。
- Android 15 以前での挙動: Android 15 baseline では 20 秒 discovery timeout が `RESULT_DISCOVERY_TIMEOUT` として app に直接通知され得る。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

###### targetSdkVersion 36 以上での挙動

- targetSdkVersion 36 以上で適用されるか: targetSdkVersion 36 は必要条件ではない。
- Android 16 以外で targetSdkVersion 36 にした場合の挙動: Android 15 OS 上では Android 16 の CDM timeout UI / soft-hard timeout path は確認できない。targetSdkVersion 36 だけで同じ挙動になる根拠はない。
- opt-out / temporary override の有無: app-facing opt-out は確認できない。debug sysprop `debug.cdm.discovery_timeout` は platform debug/testing 用であり、app mitigation ではない。

<a id="その他の条件other-conditions"></a>

###### その他の条件

- 端末・形態: 条件なし。
- permission: CDM association request に必要な companion profile permission / nearby discovery permission は別途関係するが、この timeout 挙動自体の gate ではない。
- API usage: `CompanionDeviceManager#associate()` / `AssociationRequest` / CDM discovery flow。
- manifest attribute: 条件なし。
- component boundary: CDM system UI / `CompanionDeviceDiscoveryService` を経由する association flow。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

##### OS / targetSdkVersion マトリクス

| シナリオ | 期待挙動 | 影響 |
| --- | --- | --- |
| Android 16 / targetSdkVersion 35 | CDM discovery timeout の直接 `RESULT_DISCOVERY_TIMEOUT` 通知は行われず、system UI message 後の user dismiss / cancel で `RESULT_USER_REJECTED` が返る | 影響あり |
| Android 16 / targetSdkVersion 36 | targetSdkVersion 35 と同じ。targetSdkVersion 36 固有ではない | 影響あり |
| Android 15 / targetSdkVersion 36 | Android 15 baseline では 20 秒 timeout で `RESULT_DISCOVERY_TIMEOUT` が返る path がある。targetSdkVersion 36 だけで Android 16 behavior になる根拠はない | 比較対象 |

##### 詳細シナリオマトリクス

| シナリオ | 期待挙動 / 調査結論 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / CDM pairing flow | 新挙動の対象。timeout は app へ直接 `RESULT_DISCOVERY_TIMEOUT` として返らない |
| Android 16 / targetSdkVersion 36 / CDM pairing flow | targetSdkVersion 35 と同様 |
| Android 16 / targetSdkVersion 35 / non-CDM pairing flow | 今回の CDM path では影響しない |
| Android 16 / targetSdkVersion 36 / non-CDM pairing flow | 今回の CDM path では影響しない |
| Android 16 / discovery timeout occurs | CDM UI が timeout message を表示し、app は user dismissal / cancel 後に `RESULT_USER_REJECTED` を受ける |
| Android 16 / app expects RESULT_DISCOVERY_TIMEOUT | timeout 分岐が実行されず、retry / analytics / support log がずれる可能性 |
| Android 16 / app receives RESULT_USER_REJECTED after timeout dialog dismissal | 公式文書と AOSP cancel path に整合 |
| Android 16 / user dismisses timeout dialog | app-facing result は `RESULT_USER_REJECTED` |
| Android 16 / user manually stops discovery | app-facing result は `RESULT_USER_REJECTED` |
| Android 16 / no devices discovered in first 20 seconds | `IN_PROGRESS_EXTENDED` になり soft timeout message を表示、探索継続 |
| Android 16 / at least one device discovered within first 20 seconds | soft timeout 時に `stopDiscoveryAndFinish()` し、追加探索を停止 |
| Android 16 / CDM stops searching for additional devices | 20 秒時点で device が 1 件以上ある場合に発生 |
| Android 16 / CDM continues search beyond original 20 seconds | 20 秒時点で device が 0 件の場合に発生。hard timeout は 5 分 |
| Android 16 / app custom timeout UI | CDM system timeout message と重複する可能性 |
| Android 16 / app retry behavior based on RESULT_DISCOVERY_TIMEOUT | Android 16 では見直しが必要 |
| Android 16 / app retry behavior based on RESULT_USER_REJECTED | timeout dismissal と user cancellation が同じ result code に見える前提で設計が必要 |
| Android 16 / metrics logging timeout as user rejection | analytics 上の timeout / user rejection 混同に注意 |
| Android 16 / BLE companion device | CDM BLE scan path は対象 |
| Android 16 / Bluetooth classic companion device | CDM Bluetooth discovery path は対象 |
| Android 16 / Wi-Fi / nearby device association if applicable | `WifiDeviceFilter` path は対象 |
| Android 15 / targetSdkVersion 35 / CDM discovery timeout | baseline は 20 秒 timeout direct result |
| Android 15 / targetSdkVersion 36 / same app behavior if technically comparable | Android 16 OS behavior と混同せず比較 |
| app updates result handling | `RESULT_USER_REJECTED` を generic failure として graceful retry / support messaging へ誘導 |
| app continues relying on RESULT_DISCOVERY_TIMEOUT | Android 16 で timeout-specific flow が動かない可能性 |

<a id="影響対象affected-app-types"></a>

#### 影響対象

- `CompanionDeviceManager` を使うアプリ。
- CDM association / pairing flow を使うアプリ。
- `RESULT_DISCOVERY_TIMEOUT` に依存するアプリ。
- `RESULT_USER_REJECTED` を単純な user cancellation として扱っているアプリ。
- pairing timeout / retry / fallback UI を独自実装しているアプリ。
- discovery timeout を analytics / customer support / fraud detection / onboarding funnel に使うアプリ。
- wearable / earbuds / health device / IoT / camera / tracker / automotive accessory をペアリングするアプリ。
- BLE / Bluetooth / Wi-Fi device filter を使うアプリ。
- companion app onboarding の user-visible failure / retry behavior が重要なアプリ。
- location privacy / nearby device discovery privacy に敏感なアプリ。

<a id="非影響または低影響expected-non-impact--lower-impact"></a>

#### 非影響または低影響

- CDM association / pairing flow を使わないアプリ。
- `RESULT_DISCOVERY_TIMEOUT` に依存しないアプリ。
- `RESULT_USER_REJECTED` を generic association failure として扱い、retry / fallback が破綻しないアプリ。
- 20 秒以内に対象 device が見つかり、ユーザーがその device を選択する flow。
- CDM ではなく app 独自の pairing flow だけを使う場合。ただし nearby discovery privacy / permission は別途確認が必要。
- Android 15 以前の端末。ただし targetSdkVersion 36 との比較は実機で分けて確認する。

### 対応と検証

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- `RESULT_DISCOVERY_TIMEOUT` だけに依存している timeout-specific retry / UI / analytics を棚卸しする。
- Android 16 では `RESULT_USER_REJECTED` が timeout dialog dismissal と user cancellation の両方を表し得る前提で、error message / retry CTA / support log を設計する。
- CDM flow の周辺に app 独自 timeout UI を出している場合、system timeout message と二重表示にならないか確認する。
- onboarding funnel / customer support metrics では、Android 16 以降の `RESULT_USER_REJECTED` 増加を timeout 由来と user cancellation 由来に機械的に分けられない可能性を明記する。
- 20 秒以内に複数 candidate device が出る想定の UI は、Android 16 で追加探索が止まることによる候補数の変化を確認する。

<a id="テスト観点test-points"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 36。
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較。
- `CompanionDeviceManager#associate()`。
- `AssociationRequest` filter combinations。
- discovery timeout。
- no device discovered。
- one or more devices discovered within first 20 seconds。
- multiple devices discovered after first 20 seconds。
- user dismisses timeout dialog。
- user manually stops discovery。
- `RESULT_DISCOVERY_TIMEOUT` callback / result。
- `RESULT_USER_REJECTED` callback / result。
- app retry / fallback / onboarding state。
- custom timeout UI and system timeout dialog interaction。
- logcat / `dumpsys companiondevice` / `dumpsys activity` / metrics。
- BLE / Bluetooth classic / Wi-Fi discovery variants if applicable。
- user-visible dialog screenshot / screen recording。
- analytics event mapping before / after。
- customer support logs / error reason text。
- accessibility / localization of timeout dialog if relevant。
- regression testing for pairing success, timeout, cancellation, and retry。

<a id="evidence-gaps--limits"></a>

#### 不足している根拠と制約

- CTS / unit test でこの exact behavior を検証する test は今回の grep 範囲では確認できなかった。UI behavior は実機 / emulator での manual / instrumentation verification が望ましい。
- 公式文書の「location privacy」について、AOSP code comment で直接その目的を説明する箇所は確認できなかった。privacy motivation は公式文書を根拠とし、AOSP は implementation evidence として扱う。
- `RESULT_DISCOVERY_TIMEOUT` 定数が残る理由は AOSP comment からは断定できない。互換性維持または他 path への残存利用の可能性として扱う。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

公式文書は以下を説明している。

- Android 16 は、悪意あるアプリからユーザーの location privacy を守るため、companion device pairing flow に新しい挙動を導入する。
- Android 16 上で動作する companion app は、`RESULT_DISCOVERY_TIMEOUT` による discovery timeout の直接通知を受けなくなる。
- 代わりに、timeout event は user-facing visual dialog でユーザーに通知される。
- ユーザーが dialog を dismiss すると、app は association failure として `RESULT_USER_REJECTED` を受ける。
- search duration は従来の 20 秒から延長され、ユーザーは探索中いつでも device discovery を止められる。
- 検索開始後 20 秒以内に少なくとも 1 device が見つかった場合、CDM は追加 device の探索を停止する。

##### 公式文書との差分確認

- requested anchor `#companion-device-timeout` は現在の公式 HTML 上で確認できた。
- 公式文書の該当 section は 2026-06-24 UTC 更新の Android 16 all apps ページに存在する。
- 依頼の Original statements は現在の公式本文と一致する。

<a id="解釈interpretation"></a>

##### 解釈

この Behavior Change は、CDM discovery timeout をアプリへ直接通知すると「近くに対象 device が存在しなかった」ことをアプリが推測できるため、その情報を system UI 側に閉じ込める privacy hardening と解釈できる。

ただし `RESULT_DISCOVERY_TIMEOUT` 定数自体は Android 16 API surface に残る。互換性リスクは API 削除ではなく、Android 16 の CDM discovery timeout 実行時 path が app-facing result を `RESULT_USER_REJECTED` に変える点にある。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `frameworks-base/core/java/android/companion/CompanionDeviceManager.java`
- `frameworks-base/core/java/android/companion/AssociationRequest.java`
- `frameworks-base/core/api/current.txt`
- `frameworks-base/packages/CompanionDeviceManager/src/com/android/companiondevicemanager/CompanionAssociationActivity.java`
- `frameworks-base/packages/CompanionDeviceManager/src/com/android/companiondevicemanager/CompanionDeviceDiscoveryService.java`
- `frameworks-base/packages/CompanionDeviceManager/src/com/android/companiondevicemanager/Utils.java`
- `frameworks-base/packages/CompanionDeviceManager/res/layout/activity_confirmation.xml`
- `frameworks-base/packages/CompanionDeviceManager/res/values/strings.xml`
- `frameworks-base/services/companion/java/com/android/server/companion/association/AssociationRequestsProcessor.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15 の基準挙動（baseline） | Android 16 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `CompanionDeviceManager#associate()` | CDM association request を system service へ渡し、callback で result を受ける。 | 同じ public entry point。profile permission 追加などはあるが timeout behavior gate はない。 | app が CDM pairing flow を開始する public API。 |
| `CompanionDeviceManager.RESULT_DISCOVERY_TIMEOUT` / `RESULT_USER_REJECTED` | `RESULT_DISCOVERY_TIMEOUT = 2`、`RESULT_USER_REJECTED = 1`。 | 定数は引き続き存在。 | API 削除ではなく result delivery path の挙動変更である根拠。 |
| `CompanionDeviceDiscoveryService.TIMEOUT_DEFAULT` | `20_000L`。`mTimeoutRunnable = this::timeout`。 | `TIMEOUT_SOFT = 20_000L`、`TIMEOUT_HARD = 300_000L`。soft / hard timeout に分離。 | search duration extension と 20 秒 soft timeout の根拠。 |
| `CompanionDeviceDiscoveryService.DiscoveryState` | `FINISHED_TIMEOUT` が存在。 | `FINISHED_TIMEOUT` が消え、`IN_PROGRESS_EXTENDED` と `FINISHED_STOPPED` になる。 | timeout を app result として直接表現しなくなった根拠。 |
| `CompanionDeviceDiscoveryService#softTimeout()` | 該当なし。20 秒で timeout finish。 | 0 件なら `IN_PROGRESS_EXTENDED`、1 件以上なら `stopDiscoveryAndFinish()`。 | 未発見時は UI message 表示・探索継続、発見済みなら追加探索停止の根拠。 |
| `CompanionDeviceDiscoveryService#scheduleTimeout()` | 20 秒 timeout runnable だけを post。 | soft timeout と 5 分 hard timeout を post。 | 検索時間延長の実装根拠。 |
| `CompanionAssociationActivity#onDiscoveryStateChanged()` | `FINISHED_TIMEOUT` かつ result 空なら `cancel(RESULT_DISCOVERY_TIMEOUT, null)`。 | `IN_PROGRESS_EXTENDED` で soft message 表示、`FINISHED_STOPPED` で hard message 表示。自動 `RESULT_DISCOVERY_TIMEOUT` cancel は削除。 | app-facing result code 変更の中心。 |
| `CompanionAssociationActivity#cancel()` / `onNegativeButtonClick()` | user rejection は `RESULT_USER_REJECTED`。timeout は別 path。 | user cancel / dismiss 後に `RESULT_USER_REJECTED` を callback と Activity result に送る。 | timeout dialog dismissal 後に app が `RESULT_USER_REJECTED` を受ける根拠。 |
| `activity_confirmation.xml` / `strings.xml` | timeout message UI はない。 | `timeout_message` TextView、soft / hard timeout message が追加。 | system visual dialog / CDM UI が timeout をユーザーへ表示する根拠。 |
| `Utils.RESULT_CODE_TO_REASON` | `RESULT_DISCOVERY_TIMEOUT` -> `REASON_DISCOVERY_TIMEOUT`、`RESULT_USER_REJECTED` -> `REASON_USER_REJECTED`。 | mapping 自体は残る。 | result code 定数と reason は残るが、timeout path から直接使われにくくなる根拠。 |

必須記入項目（Required context）:
- 入口 / 呼出元: app `CompanionDeviceManager#associate()` -> system service association request -> CDM package `CompanionAssociationActivity` / `CompanionDeviceDiscoveryService` -> app callback `CompanionDeviceManager.Callback#onFailure(...)` または Activity result。
- 関連クラス・サービスの責務: `CompanionDeviceDiscoveryService` は Bluetooth / BLE / Wi-Fi filter に基づく device discovery と timeout scheduling を担当し、`CompanionAssociationActivity` は system UI と app-facing result を担当する。
- アプリAPI・システムイベントから変更箇所への経路: app が CDM association を開始し、CDM UI が device discovery を開始する。20 秒 soft timeout / hard timeout / user stop / device found event が LiveData state として activity に流れ、activity が UI message または callback result に変換する。
- 関連しない経路を除外した理由: companion device presence、virtual device、data sync、transport、bond management は CDM 全体の別機能であり、discovery timeout result 変更の根拠ではないため除外した。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| `RESULT_DISCOVERY_TIMEOUT` import と `cancel(RESULT_DISCOVERY_TIMEOUT, null)` が `CompanionAssociationActivity` から削除 | app へ timeout を直接返す path の removed behavior。 | 公式文書の「no longer directly notified」に対応。 | High |
| `TIMEOUT_DEFAULT = 20_000L` が `TIMEOUT_SOFT = 20_000L` / `TIMEOUT_HARD = 300_000L` に変更 | timeout の意味が「終了」から「soft message + extended search」に変わった changed behavior。 | 公式文書の「search duration has also been extended」に対応。 | High |
| `FINISHED_TIMEOUT` が削除され `IN_PROGRESS_EXTENDED` が追加 | timeout event が app-facing failure ではなく UI state へ寄った changed condition。 | system visual dialog / timeout message 表示の根拠。 | High |
| `softTimeout()` が 0 件なら message 表示、1 件以上なら stop | first 20 seconds の discovery result による分岐追加。 | 公式文書の「If at least one device was discovered within the first 20 seconds...」に対応。 | High |
| `timeout_message` TextView と soft / hard timeout strings 追加 | user-facing visual timeout UI の added behavior。 | 公式文書の「user is notified ... with a visual dialog」に対応。 | High |
| targetSdkVersion / compat gate が見つからない | OS update all-apps behavior として解釈。 | classification を `OS_UPDATE_ALL_APPS` とする根拠。 | High |
| API surface 上 `RESULT_DISCOVERY_TIMEOUT` / `RESULT_USER_REJECTED` は維持 | API deletion ではない。 | app の compile break ではなく runtime result semantics の変更。 | High |

必須分類（Required interpretation）:
- Added behavior: Android 16 で timeout message UI、soft timeout state、hard timeout が追加。
- Removed behavior: Android 15 の timeout direct callback `cancel(RESULT_DISCOVERY_TIMEOUT, null)` path が削除。
- Changed condition / gate: 20 秒時点で device 0 件なら探索継続 + UI message、1 件以上なら追加探索停止。
- Changed default: discovery timeout が app-facing direct failure ではなく user-facing UI + user rejection result に寄る。
- No behavior change found: `RESULT_DISCOVERY_TIMEOUT` 定数自体は current API surface に残る。

<a id="事実facts"></a>

##### 事実

- 公式文書はこの項目を Android 16 all apps / Security として掲載している。
- 公式文書は `RESULT_DISCOVERY_TIMEOUT` の直接通知をやめ、timeout dialog dismissal 後に `RESULT_USER_REJECTED` を返すと説明している。
- Android 15 `CompanionAssociationActivity#onDiscoveryStateChanged()` は `FINISHED_TIMEOUT` かつ scan result empty の場合に `cancel(RESULT_DISCOVERY_TIMEOUT, null)` を呼ぶ。
- Android 15 `CompanionDeviceDiscoveryService` は `TIMEOUT_DEFAULT = 20_000L` を使う。
- Android 16 `CompanionDeviceDiscoveryService` は `TIMEOUT_SOFT = 20_000L` と `TIMEOUT_HARD = 300_000L` を使う。
- Android 16 `CompanionDeviceDiscoveryService#softTimeout()` は、device 未発見なら `IN_PROGRESS_EXTENDED`、device 発見済みなら `stopDiscoveryAndFinish()` を呼ぶ。
- Android 16 `CompanionAssociationActivity#onDiscoveryStateChanged()` は `IN_PROGRESS_EXTENDED` で soft timeout message を表示し、`FINISHED_STOPPED` で scan result が空なら hard timeout message を表示する。
- Android 16 `CompanionAssociationActivity#onNegativeButtonClick()` は `cancel(RESULT_USER_REJECTED, null)` を呼ぶ。
- Android 16 `CompanionAssociationActivity#cancel()` は app callback `onFailure(errorCode, errorMessage)` と Activity result に同じ error code を送る。
- Android 16 API surface に `RESULT_DISCOVERY_TIMEOUT = 2` と `RESULT_USER_REJECTED = 1` は残っている。

<a id="観察observations"></a>

##### 観察

- Android 16 では discovery timeout と user manual stop / dismiss が app result code 上は `RESULT_USER_REJECTED` に収束しやすい。app は `RESULT_USER_REJECTED` を純粋な user cancellation として扱うと、timeout を user rejection と誤分類する可能性がある。
- `RESULT_DISCOVERY_TIMEOUT` / `REASON_DISCOVERY_TIMEOUT` は mapping と API に残るが、Android 16 の通常 timeout path から app に直接返る根拠は確認できない。
- 20 秒以内に device が見つかった場合、multi-device flow でも追加探索が止まるため、従来より「後から見つかる候補 device」を UI に追加し続ける時間が短くなる可能性がある。
- CDM UI 側に timeout message が追加されたため、app 独自の timeout UI / retry prompt と重複する可能性がある。

<a id="仮説hypotheses"></a>

##### 仮説

- 直接 `RESULT_DISCOVERY_TIMEOUT` を返さない理由は、対象 device が近くに存在しない、Bluetooth / Wi-Fi が有効でない、または探索条件に一致しないといった近接・場所に関する情報を app に渡しにくくする privacy hardening と考えられる。
- `RESULT_DISCOVERY_TIMEOUT` 定数が残るのは backward compatibility、既存 API surface、または別 path / legacy path との互換性維持のためと考えられる。
- 公式文書の「visual dialog」は AOSP 上では `CompanionAssociationActivity` の system-controlled association UI 内の timeout message / confirmation dialog として実装されている。

<a id="結論conclusions"></a>

##### 調査上の結論

- 顧客向け分類は `OS_UPDATE_ALL_APPS`。Android 16 OS 上で CDM pairing / discovery flow を使う app は、targetSdkVersion 35 のままでも影響を受け得る。
- targetSdkVersion 36 化だけの影響ではない。Android 15 OS 上で targetSdkVersion 36 にしても、この Android 16 CDM timeout behavior が発生する根拠はない。
- `RESULT_DISCOVERY_TIMEOUT` による retry / analytics / support log / UI 分岐に依存する app は、Android 16 では `RESULT_USER_REJECTED` と system timeout UI を考慮して pairing failure handling を見直す必要がある。
- app 側の推奨対応は、`RESULT_DISCOVERY_TIMEOUT` だけに依存せず、`RESULT_USER_REJECTED` でも timeout dialog dismissal / manual cancellation / generic rejection を区別できない前提で graceful retry / support messaging を設計することである。

<a id="適用ゲート根拠applicability-gate-evidence"></a>

##### 適用ゲート根拠

- targetSdkVersionによる適用条件: 見つからない。
- CompatChanges.isChangeEnabled / ChangeId: 見つからない。
- @EnabledAfter / @EnabledSince / default state: 見つからない。
- Build.VERSION / SDK_INT gate: CDM package は Android 16 platform implementation として差し替わる。app code 上の SDK_INT gate ではない。
- DeviceConfig / resources config: 見つからない。
- Permission/AppOps gate: CDM association flow に必要な permission はあるが、この timeout behavior の gate ではない。
- Manifest/property gate: 見つからない。
- No gate found: `CompanionAssociationActivity` / `CompanionDeviceDiscoveryService` の confirmed path に targetSdkVersion / compat gate は見つからない。
- Gate conclusion: Android 16 OS 上で CDM association discovery flow を使う全アプリに条件付きで適用。
- Reasoning from source context: app-facing timeout result を送っていた Android 15 UI path が Android 16 で削除され、targetSdkVersion 判定なしに CDM package の runtime state machine が変わっているため。

### 調査情報と参照

<a id="基本情報metadata"></a>

#### 基本情報

<a id="調査対象-android-バージョンandroid-versions"></a>

##### 調査対象 Android バージョン

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

注記:
- AOSP checkout `frameworks-base` は clean で、`android-15.0.0_r36` / `android-16.0.0_r4` tag の存在を確認した。

以前のtargetSdkVersion:
- 35

対象targetSdkVersion:
- 36

<a id="behavior-change-文書behavior-change-source"></a>

##### Behavior Change 文書

文書:
- https://developer.android.com/about/versions/16/behavior-changes-all#companion-device-timeout

Page:
- Behavior changes: all apps

カテゴリ:
- Security

セクション:
- Companion apps no longer notified of discovery timeouts

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-06

<a id="信頼度confidence"></a>

##### 信頼度

- High

理由:
- 公式文書は Android 16 all apps / Security section として、targetSdkVersion に関係なく Android 16 上の companion app に適用される変更を説明している。
- Android 15 baseline では discovery timeout 時に `CompanionAssociationActivity` が `RESULT_DISCOVERY_TIMEOUT` で cancel する実装を確認した。
- Android 16 target では discovery state から `FINISHED_TIMEOUT` がなくなり、20 秒の soft timeout、5 分の hard timeout、timeout message UI、user cancel / dismiss 後の `RESULT_USER_REJECTED` path を確認した。
- targetSdkVersion gate / compat framework gate は確認できない。

### 所有者の判断

<a id="human-decision-placeholder"></a>


最終優先度:
- TBD by human

判断（Decision）:
- TBD by human

顧客説明優先度:
- TBD by human

リリース判定（Release readiness decision）:
- TBD by human

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date-1"></a>

##### 調査日

- 2026-08-22

<a id="公式ドキュメント再確認original-documentation-recheck"></a>

##### 公式ドキュメント再確認

- Android 16 の all-apps / target Behavior Change ページを再取得し、このレポートが参照する公式 section の掲載と適用範囲を再確認した。
- 公式ページの最終更新表示: all-apps: 2026-08-14 UTC / target: 2026-08-17 UTC。
- Android 16 compat framework 一覧も 2026-08-22 に再取得した。
- 既存の引用は短い要約として扱い、適用条件は公式ページ種別と AOSP gate の両方で再評価した。

<a id="aosp-証拠ワークスペースaosp-evidence-workspaces"></a>

##### AOSP 証拠ワークスペース


###### `platform/frameworks/base`

- AOSPプロジェクト: `platform/frameworks/base`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/base`
- チェックアウト先: `frameworks-base/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `396d32905ded85c082232bc510b525c9e372e585`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較コマンド: `git -C frameworks-base diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


<a id="ソース文脈差分解釈の再確認source-context-reviewed--diff-interpretation"></a>

##### ソース文脈・差分解釈の再確認

- 各 official remote で Android 15 / 16 の最新通常リリースタグが `android-15.0.0_r36` / `android-16.0.0_r4` のままであることを確認した。
- 上表の project-level `--name-only` 比較を再実行し、既存本文の path / symbol 別 source context、gate、追加・削除・条件変更・既定値変更・差分なしの解釈を再確認した。
- タグと解決済み commit が既存調査の比較対象から変わっていないため、本文の evidence record を別タグへ機械的に置換していない。
- 実機 Observed は新規実施していない。既存の「未実施」「未確認」および不足根拠はそのまま維持した。

<a id="事実facts-1"></a>

##### 事実

- `android-15.0.0_r36` と `android-16.0.0_r4` は 2026-08-22 時点の最新通常リリースタグである。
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
- 全件再検証の横断記録は [`android16/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/all/security/companion-apps-no-longer-notified-of-discovery-timeouts-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

Behavior Change:
- Companion apps no longer notified of discovery timeouts

公式文書:
- https://developer.android.com/about/versions/16/behavior-changes-all#companion-device-timeout

カテゴリ:
- Security

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 影響 |
| --- | --- |
| Android 16 / targetSdkVersion 35 | CDM timeout direct callback は `RESULT_DISCOVERY_TIMEOUT` ではなく、system UI dismissal 後の `RESULT_USER_REJECTED` になる |
| Android 16 / targetSdkVersion 36 | targetSdkVersion 35 と同様。targetSdkVersion 36 固有ではない |
| Android 15 / targetSdkVersion 36 | Android 15 baseline では 20 秒 timeout direct `RESULT_DISCOVERY_TIMEOUT` path がある |
| CDM pairing flow 不使用 | 今回の変更は基本的に影響しない |
| 20 秒以内に device が 0 件 | Android 16 は soft timeout message を表示し、探索継続 |
| 20 秒以内に device が 1 件以上 | Android 16 は追加探索を停止 |
| user dismiss / manual stop | app は `RESULT_USER_REJECTED` を受ける |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 OS（Device OS） | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 15 | 35 | 20 秒 timeout で `RESULT_DISCOVERY_TIMEOUT` が返る baseline |
| Android 16 | 35 | timeout message 表示後、dismiss / cancel で `RESULT_USER_REJECTED` |
| Android 16 | 36 | targetSdkVersion 35 と同様 |
| Android 15 | 36 | 技術的に検証可能なら比較。Android 16 OS update impact と混同しない |

追加テスト:
- no device discovered
- one or more devices discovered within first 20 seconds
- multiple devices discovered after first 20 seconds
- user dismisses timeout dialog
- user manually stops discovery
- BLE / Bluetooth classic / Wi-Fi filters
- app custom timeout UI
- analytics mapping before / after

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

この変更は targetSdkVersion 36 化だけで発生するものではなく、Android 16 OS 上で CDM の companion device pairing flow を使う場合に影響します。Android 16 では discovery timeout が app に直接 `RESULT_DISCOVERY_TIMEOUT` として返らず、system UI が timeout を表示した後、ユーザーが flow を閉じると app には `RESULT_USER_REJECTED` が返ります。

そのため、`RESULT_DISCOVERY_TIMEOUT` を retry、analytics、customer support reason に使っている場合は、Android 16 で timeout が user rejection として見える可能性を前提に動作確認してください。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: Android 16 all apps / Security / Companion apps no longer notified of discovery timeouts
- AOSP files:
  - `core/java/android/companion/CompanionDeviceManager.java`
  - `core/api/current.txt`
  - `packages/CompanionDeviceManager/src/com/android/companiondevicemanager/CompanionAssociationActivity.java`
  - `packages/CompanionDeviceManager/src/com/android/companiondevicemanager/CompanionDeviceDiscoveryService.java`
  - `packages/CompanionDeviceManager/res/layout/activity_confirmation.xml`
  - `packages/CompanionDeviceManager/res/values/strings.xml`
- AOSP source context:
  - Android 15: `FINISHED_TIMEOUT` -> `cancel(RESULT_DISCOVERY_TIMEOUT, null)`
  - Android 16: `IN_PROGRESS_EXTENDED` / `FINISHED_STOPPED` -> timeout message UI -> user cancel path `RESULT_USER_REJECTED`
- 差分解釈:
  - removed behavior: direct `RESULT_DISCOVERY_TIMEOUT` timeout callback path
  - added behavior: soft / hard timeout and visual timeout message
  - changed condition: 20 秒時点で device 0 件なら探索継続、1 件以上なら追加探索停止
- Gate conclusion:
  - Android 16 OS 上、CDM discovery flow を使う全アプリに targetSdkVersion と無関係に影響し得る。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](companion-apps-no-longer-notified-of-discovery-timeouts.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
