<a id="companiondevicemanager-による-bluetooth-bond-削除-api"></a>

# CompanionDeviceManagerによるBluetoothボンド削除API

## 結論と対応

CDM associationで管理しているBluetooth機器をremoveBond(int)でunpairし、bond state broadcastで監視できる。 API_ADDITION_ONLYの説明を維持するが、removeBond method/bodyはr36とr4で同じflagged準備実装。初公開時点をソース存在だけで断定しない。

- 主分類: API_ADDITION_ONLY
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- associationId が現在の package / user の association か。
- association に Bluetooth MAC address があるか。
- `BLUETOOTH_CONNECT` の grant 状態。

### 主な未確認・制約

- Android 15タグにflag付き定義があっても、一般向けSDKでの公開状態は確定しない。原調査ではSDKの実物による確認を追加事項としており、非同期処理の完了も戻り値だけでは判断しない。
- Android15/16の製品android.jarによる公開面と、削除完了broadcastの実機受信は未検証。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16上でCDMに関連付いた機器に新APIを明示使用。 BLUETOOTH_CONNECT、既存CDM association、呼出元ownership、MAC address。実runtimeにtarget36 gateなし。

### OS更新・targetSdkVersion・Compat条件

BLUETOOTH_CONNECT、既存CDM association、呼出元ownership、MAC address。実runtimeにtarget36 gateなし。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- associationId が現在の package / user の association か。
- association に Bluetooth MAC address があるか。
- `BLUETOOTH_CONNECT` の grant 状態。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36にもCompanionDeviceManager.removeBond(int)のflagged methodとservice実装がある。BLUETOOTH_CONNECTとassociationの所有者・機器アドレスを確認してBluetoothDevice.removeBond()へ進むが、製品android.jarで通常公開されていたかは未確認。
- 比較先・旧target（35）の期待挙動: Android16 r4／targetSdkVersion 35でも利用可能なSDKから明示的にAPIを呼び、権限・association所有者・MAC条件を満たせばボンド削除を要求する。trueは要求開始を示し、削除完了はACTION_BOND_STATE_CHANGEDで確認する必要がある。
- 比較先・新target（36）の期待挙動: Android16 r4／targetSdkVersion 36でも35と同じAPI処理。確認したserviceにtarget36ゲートはなく、target36化だけでボンド削除は起こらない。既存アプリの自動的な挙動変更ではなく、API採用時の動作となる。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- Android 15タグにflag付き定義があっても、一般向けSDKでの公開状態は確定しない。原調査ではSDKの実物による確認を追加事項としており、非同期処理の完了も戻り値だけでは判断しない。
- Android15/16の製品android.jarによる公開面と、削除完了broadcastの実機受信は未検証。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [New way to remove bluetooth bond](https://developer.android.com/about/versions/16/behavior-changes-16#bond-removal-api)
- 検証対象の説明: CDM associationで管理しているBluetooth機器をremoveBond(int)でunpairし、bond state broadcastで監視できる。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/android/companion/CompanionDeviceManager.java` — `boolean removeBond\(int|FLAG_UNPAIR_ASSOCIATED_DEVICE|BLUETOOTH_CONNECT`。booleanは削除完了ではなく即時エラー/開始要求。
- `platform/frameworks/base` / `services/companion/java/com/android/server/companion/CompanionDeviceManagerService.java` — `boolean removeBond\(int|getAssociationWithCallerChecks|doesn.t have a device address|return btDevice.removeBond`。association所有者とMACを確認しBluetoothDevice.removeBondへ。

### 差分解釈

API_ADDITION_ONLYの説明を維持するが、removeBond method/bodyはr36とr4で同じflagged準備実装。初公開時点をソース存在だけで断定しない。

比較元で確認した挙動: Android15 r36にもCompanionDeviceManager.removeBond(int)のflagged methodとservice実装がある。BLUETOOTH_CONNECTとassociationの所有者・機器アドレスを確認してBluetoothDevice.removeBond()へ進むが、製品android.jarで通常公開されていたかは未確認。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「BLUETOOTH_CONNECT、既存CDM association、呼出元ownership、MAC address。実runtimeにtarget36 gateなし。」であり、分類 `API_ADDITION_ONLY` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

Android 15タグにflag付き定義があっても、一般向けSDKでの公開状態は確定しない。原調査ではSDKの実物による確認を追加事項としており、非同期処理の完了も戻り値だけでは判断しない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

CDM associationで管理しているBluetooth機器をremoveBond(int)でunpairし、bond state broadcastで監視できる。 API_ADDITION_ONLYの説明を維持するが、removeBond method/bodyはr36とr4で同じflagged準備実装。初公開時点をソース存在だけで断定しない。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [CompanionDeviceManagerによるBluetoothボンド削除APIの要約](../../../summaries/target/connectivity/new-way-to-remove-bluetooth-bond-summary.md)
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
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/java/android/companion/CompanionDeviceManager.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- services/companion/java/com/android/server/companion/CompanionDeviceManagerService.java
```

## 所有者の判断

- 状態: Pending Human Decision
- 最終優先度、採用可否、顧客説明優先度は repository owner が決定する。
- [Android 16 Decision Log](../../../decisions/DECISION_LOG.md)

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `API_ADDITION_ONLY` → `API_ADDITION_ONLY`。信頼度: Medium → Medium。
- 今回の差分解釈: API_ADDITION_ONLYの説明を維持するが、removeBond method/bodyはr36とr4で同じflagged準備実装。初公開時点をソース存在だけで断定しない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 では、Companion Device Manager（CDM）で管理している Bluetooth 機器について、アプリが `CompanionDeviceManager.removeBond(associationId)` を使って bond 削除を要求できる。これは既存アプリへ自動適用される挙動変更ではなく、CDM association を持つアプリが採用できる API である。

呼び出しは非同期で、戻り値は削除開始要求の成否を示す。完了結果は `BluetoothDevice.ACTION_BOND_STATE_CHANGED` で監視する。association が呼び出し元アプリのものではない、device MAC address がない、`BLUETOOTH_CONNECT` がない、といった場合は正常な削除経路に入らない。

- 主分類: `API_ADDITION_ONLY`
- 信頼度: Medium

#### 最初に確認する対応候補

- associationId が現在の package / user の association か。

- association に Bluetooth MAC address があるか。

- `BLUETOOTH_CONNECT` の grant 状態。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- Android 15タグにflag付き定義があっても、一般向けSDKでの公開状態は確定しない。原調査ではSDKの実物による確認を追加事項としており、非同期処理の完了も戻り値だけでは判断しない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `API_ADDITION_ONLY`

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで既存アプリの挙動が変わるか | No | API を呼ばない既存アプリへ自動適用される処理ではない。 |
| targetSdkVersion 36 以上が実行時ゲートか | No evidence | AOSP の API / service 実装に targetSdkVersion 判定はない。公式文書は Android 16 を対象にするアプリ向けの新 API として案内する。 |
| 追加条件があるか | Yes | 有効な CDM association、device MAC address、`BLUETOOTH_CONNECT`、Bluetooth 利用可能状態が必要。 |
| Compat Change ID があるか | No | この API 専用の compat change は確認できない。 |

<a id="適用条件applicability"></a>

#### 適用条件

- Androidバージョン: Android 16 以上で公開 API として採用する。
- targetSdkVersion: 公式ページは Android 16 target 向けとして掲載するが、AOSP runtime path に targetSdkVersion gate は確認できない。
- Permission: `BLUETOOTH_CONNECT`。
- Association: 呼び出し元 package / user が管理できる association であること。
- Device data: association に Bluetooth MAC address があること。
- API usage: アプリが明示的に `removeBond(associationId)` を呼ぶこと。
- Compat framework: 専用 Change ID なし。

<a id="変更内容what-changed"></a>

#### 変更内容

Android 16 の開発者向け API として、CDM association を起点に Bluetooth bond 削除を要求する公開経路が案内された。service は association ownership と device address を確認し、対象 `BluetoothDevice` の `removeBond()` を呼ぶ。

比較元 `android-15.0.0_r36` にも同じ method と service path が `@FlaggedApi` を伴って存在する。そのため、AOSP source の追加差分ではなく、Android 16 SDK で開発者が利用する API の公開・採用機会として扱う。既存挙動の変更とは分類しない。

#### 関連成果物

- [1ページ要約](../../../summaries/target/connectivity/new-way-to-remove-bluetooth-bond-summary.md)
- [Connectivity / Security ケース別ガイド](../../case-guides/connectivity-and-security.md#bluetooth-bond-loss--encryption--unpair)

### 対応と検証

#### 対応候補と検証方法

```kotlin
// 移行例。既存の repository / use case / state management に合わせて調整する。
val started = companionDeviceManager.removeBond(associationId)
if (!started) {
    // 即時エラー。完了通知ではない。
}
// 完了は ACTION_BOND_STATE_CHANGED を既存の監視層で受け取る。
```

確認項目:
- associationId が現在の package / user の association か。
- association に Bluetooth MAC address があるか。
- `BLUETOOTH_CONNECT` の grant 状態。
- 戻り値 `false` と、開始後の `BOND_NONE` / failure を区別できるか。
- bond 削除後も CDM association を保持するか、別操作で削除するか。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文の要点statement"></a>

##### 原文の要点

公式文書は、Android 16 を対象にするアプリが CDM association で管理される Bluetooth device を、新しい `CompanionDeviceManager.removeBond(int)` API で unpair できると説明する。また、bond state の変化は `ACTION_BOND_STATE_CHANGED` で監視するよう案内している。

<a id="解釈interpretation"></a>

##### 解釈

- 新 API を呼ばないアプリに強制される変更ではない。
- `associationId` は任意の Bluetooth device を指定する識別子ではなく、呼び出し元が管理できる CDM association を指す。
- `true` は bond 削除完了ではなく、非同期処理を開始できたことを表す。
- 既存の接続切断、association 削除、bond 削除は同一操作ではないため、アプリの状態管理で区別する必要がある。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="aosp-証拠ワークスペースaosp-evidence-workspaces"></a>

##### AOSP 証拠ワークスペース


###### `platform/frameworks/base`

- AOSPプロジェクト: `platform/frameworks/base`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/base`
- チェックアウト先: `frameworks-base/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `396d32905ded85c082232bc510b525c9e372e585`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較コマンド: `git -C frameworks-base diff --no-renames android-15.0.0_r36 android-16.0.0_r4 -- core/java/android/companion services/companion core/api/current.txt`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree は根拠に含めない。Android 15 製品 SDK の flag 最終状態は別途確認が必要。


<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `core/java/android/companion/CompanionDeviceManager.java`
- `core/java/android/companion/ICompanionDeviceManager.aidl`
- `services/companion/java/com/android/server/companion/CompanionDeviceManagerService.java`
- `core/java/android/companion/flags.aconfig`
- `core/api/current.txt`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15の基準動作 | Android 16 behavior | 関連性 |
| --- | --- | --- | --- |
| `CompanionDeviceManager.removeBond(int)` | `@FlaggedApi` 付きで source / `current.txt` に存在 | `@FlaggedApi` 付きで存在し、公式 Android 16 文書が public API として案内 | app-facing entry point。 |
| `ICompanionDeviceManager.removeBond(...)` | binder method が存在 | binder method が存在 | framework API から system service への境界。 |
| `CompanionDeviceManagerService.removeBond(...)` | association ownership と MAC address を確認して `BluetoothDevice.removeBond()` を呼ぶ | 同じ主要経路 | permission / association / device 条件の根拠。 |
| `ACTION_BOND_STATE_CHANGED` | bond state の監視 signal | 非同期完了を監視する signal | 公式文書の結果監視方法。 |

- 入口 / 呼出元: アプリの `CompanionDeviceManager.removeBond(associationId)`。
- 実行経路: framework API -> binder -> `CompanionDeviceManagerService` -> association caller check -> MAC address 解決 -> `BluetoothDevice.removeBond()`。
- Excluded paths: CDM `disassociate()` は association record の削除であり Bluetooth bond 削除そのものではない。Android 16 の remote bond loss 自動処理も、アプリが明示的に呼ぶ本 APIとは別項目である。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認結果 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| 両タグに method / binder / service path が存在 | No behavior change found | source 実装の新規追加ではなく Android 16 SDK の API 公開・採用 guidance とみなす | High |
| Android 16 公式文書が target 16 アプリ向けに API を案内 | API availability / adoption change | `API_ADDITION_ONLY` の根拠 | High |
| runtime path に targetSdkVersion 判定なし | No target gate found | targetSdkVersion 36 で既存挙動が自動変更される項目ではない | High |
| association ownership / address / permission check がある | Conditional API operation | 利用可能な対象を CDM 管理機器へ限定 | High |

<a id="事実観察仮説結論"></a>

#### 事実・観察・仮説・調査上の結論

<a id="事実facts"></a>

##### 事実

- 公式文書は `CompanionDeviceManager.removeBond(int)` を Android 16 向けの新しい bond 削除 API として案内する。
- API は `BLUETOOTH_CONNECT` を要求し、非同期完了は `ACTION_BOND_STATE_CHANGED` で監視する。
- system service は caller が association を管理できることと device MAC address を確認する。
- 比較元・比較先の両 AOSP タグに `@FlaggedApi` 付き method と service implementation が存在する。
- 専用の targetSdkVersion gate / Compat Change ID は確認できない。

<a id="観察observations"></a>

##### 観察

- AOSP tag 間の source 追加では API の公開時期を説明できず、公式 Android 16 SDK guidance と AOSP 実装を組み合わせる必要がある。
- bond 削除と CDM association 削除を同じ状態遷移として扱うと、アプリ側の device 管理が不整合になる可能性がある。

<a id="仮説hypotheses"></a>

##### 仮説

- Android 15 tag の `@FlaggedApi` は開発中 API surface を含むため、一般アプリが利用した Android 15 製品 SDK の公開状態とは一致しない可能性がある。これは SDK artifact で追加確認する。

<a id="結論conclusions"></a>

##### 調査上の結論

- 主分類は `API_ADDITION_ONLY`。
- 既存アプリの強制移行ではなく、CDM で Bluetooth device を管理するアプリの実装選択肢である。
- 採用時は association、bond、接続状態を分離し、戻り値と `ACTION_BOND_STATE_CHANGED` の両方を扱う。
- Confidence は Medium。Android 16 の利用方法は明確だが、Android 15 製品 SDK との公開差の説明には SDK artifact 確認が残る。

### 調査情報と参照

<a id="基本情報metadata"></a>

#### 基本情報

<a id="調査対象-android-バージョンandroid-versions"></a>

##### 調査対象 Android バージョン

比較元:
- `android-15.0.0_r36`

比較先:
- `android-16.0.0_r4`

以前のtargetSdkVersion:
- 35

対象targetSdkVersion:
- 36

<a id="behavior-change-文書behavior-change-source"></a>

##### Behavior Change 文書

文書:
- https://developer.android.com/about/versions/16/behavior-changes-16#bond-removal-api

セクション:
- New way to remove bluetooth bond

<a id="調査日investigation-date"></a>

##### 調査日

- 2026-08-22

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

Android 16 での公開 API と実装経路は公式文書および AOSP で確認できた。一方、比較元タグにも `@FlaggedApi` 付きの source / API surface が存在するため、Android 15 製品 SDK での公開可否はタグ差分だけでは断定せず、Android 15 / 16 SDK の `android.jar` による追加確認を残す。

### 所有者の判断

<a id="human-decision"></a>


- 状態: Pending Human Decision
- 最終優先度、採用可否、顧客説明優先度は repository owner が決定する。
- [Android 16 Decision Log](../../../decisions/DECISION_LOG.md)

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

<a id="aosp-証拠ワークスペースaosp-evidence-workspaces-1"></a>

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

<a id="human-decision-1"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/target/connectivity/new-way-to-remove-bluetooth-bond-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

#### 対象

- Android 15 `android-15.0.0_r36` -> Android 16 `android-16.0.0_r4`
- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-16#bond-removal-api
- 主レポート: [CompanionDeviceManager による Bluetooth bond 削除 API](new-way-to-remove-bluetooth-bond.md)

#### シナリオマトリクス

| シナリオ | 期待結果 |
| --- | --- |
| API を呼ばない既存アプリ | 挙動変更なし。 |
| 有効な association + permission + MAC address | bond 削除の非同期処理を開始し得る。 |
| association を管理できない | service の caller check により許可されない。 |
| association に MAC address がない | `IllegalArgumentException`。 |
| `removeBond()` が `true` を返す | 完了ではない。broadcast で最終状態を確認する。 |

#### 根拠

- 公式 Android 16 Behavior Change section。
- `CompanionDeviceManager.removeBond(int)`、`ICompanionDeviceManager.removeBond(...)`。
- `CompanionDeviceManagerService.removeBond(...)` の association ownership / MAC address / `BluetoothDevice.removeBond()` 経路。
- 比較元と比較先の両タグに `@FlaggedApi` 付き source があるため、source追加ではなく API 公開・採用機会として分類。

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

- 事実: Android 16 公式文書が public API と非同期監視方法を案内する。AOSP runtime target gate はない。
- 観察: Android 15 AOSP tag にも flagged source があるため、製品 SDK surface の確認が必要。
- 仮説: baseline tag の flagged surface は Android 15 一般 SDK の利用可否と一致しない可能性がある。
- 調査上の結論: `API_ADDITION_ONLY`。API を採用する CDM 管理アプリだけが対応対象。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](new-way-to-remove-bluetooth-bond.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
