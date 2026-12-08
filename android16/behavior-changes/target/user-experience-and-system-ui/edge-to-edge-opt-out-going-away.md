<a id="edge-to-edge-opt-out-going-away-調査レポート"></a>

# 画面端までの描画の適用除外を廃止 - 調査レポート

## 結論と対応

target36ではedge-to-edge opt-out属性が無効になるが、同じtarget36アプリでもAndroid15上では属性が引き続き機能する。 gate追加と既定変更。r36には377864165がなく、r4で@EnabledSince(BAKLAVA)とPhoneWindow/ActivityRecordへの接続が追加される。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- targetSdkVersion 36 対応前に、`windowOptOutEdgeToEdgeEnforcement` の利用箇所を棚卸しする。
- Android 16 端末または emulator で、該当画面の system bars / cutout / IME overlap を確認する。
- opt-out 前提の画面では、WindowInsets / Compose insets / Views edge-to-edge guidance に従って余白・スクロール領域・タップ領域を調整する。

### 主な未確認・制約

- 当初調査では、互換性フラグで旧挙動へ戻せる可能性は推定にとどまり、公開互換性一覧にも掲載を確認できていない。顧客向けの確実な切戻し手段として案内しない。
- 本Change IDは@Overridableなし。一般顧客への確実なcompat rollbackとしては案内しない。画面insets/IMEは実機未検証。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16上/target36以上、windowOptOutEdgeToEdgeEnforcement依存。 377864165はtarget36以上。Android16/target35は従来style opt-outを維持、Android15/target36も本新gateはない。

### OS更新・targetSdkVersion・Compat条件

377864165はtarget36以上。Android16/target35は従来style opt-outを維持、Android15/target36も本新gateはない。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- targetSdkVersion 36 対応前に、`windowOptOutEdgeToEdgeEnforcement` の利用箇所を棚卸しする。
- Android 16 端末または emulator で、該当画面の system bars / cutout / IME overlap を確認する。
- opt-out 前提の画面では、WindowInsets / Compose insets / Views edge-to-edge guidance に従って余白・スクロール領域・タップ領域を調整する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36のPhoneWindowはwindowOptOutEdgeToEdgeEnforcement=trueならstyle指定を優先してedge-to-edge強制を回避する。377864165によるtarget36のopt-out無効化は存在しないため、同じtarget36アプリでもこの属性を使う旧分岐が残る。
- 比較先・旧target（35）の期待挙動: Android16 r4／targetSdkVersion 35では377864165が既定無効で、従来のstyle opt-outを使用できる。Android15からの他のedge-to-edge適用条件は別として、OS更新だけでこの属性を無効化するゲートではない。
- 比較先・新target（36）の期待挙動: Android16 r4／targetSdkVersion 36では377864165が既定有効となり、style opt-outを無効化する。属性に依存せずinsets等へ対応する必要があるが、一般アプリで使える確実なcompat切戻し手段は確認していない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 当初調査では、互換性フラグで旧挙動へ戻せる可能性は推定にとどまり、公開互換性一覧にも掲載を確認できていない。顧客向けの確実な切戻し手段として案内しない。
- 本Change IDは@Overridableなし。一般顧客への確実なcompat rollbackとしては案内しない。画面insets/IMEは実機未検証。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Edge to edge opt-out going away](https://developer.android.com/about/versions/16/behavior-changes-16#edge-to-edge)
- 検証対象の説明: target36ではedge-to-edge opt-out属性が無効になるが、同じtarget36アプリでもAndroid15上では属性が引き続き機能する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/com/android/internal/policy/PhoneWindow.java` — `DISABLE_OPT_OUT_EDGE_TO_EDGE|boolean isOptOutEdgeToEdgeEnabled|isOptingOutEdgeToEdgeEnforcement`。377864165 target36 gateがstyle opt-outを無効化。
- `platform/frameworks/base` / `services/core/java/com/android/server/wm/ActivityRecord.java` — `isOptOutEdgeToEdgeEnabled|mOptOutEdgeToEdge`。WM ActivityRecordも同じ条件を利用。

### 差分解釈

gate追加と既定変更。r36には377864165がなく、r4で@EnabledSince(BAKLAVA)とPhoneWindow/ActivityRecordへの接続が追加される。

比較元で確認した挙動: Android15 r36のPhoneWindowはwindowOptOutEdgeToEdgeEnforcement=trueならstyle指定を優先してedge-to-edge強制を回避する。377864165によるtarget36のopt-out無効化は存在しないため、同じtarget36アプリでもこの属性を使う旧分岐が残る。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「377864165はtarget36以上。Android16/target35は従来style opt-outを維持、Android15/target36も本新gateはない。」であり、分類 `TARGET_SDK_36_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

当初調査では、互換性フラグで旧挙動へ戻せる可能性は推定にとどまり、公開互換性一覧にも掲載を確認できていない。顧客向けの確実な切戻し手段として案内しない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

target36ではedge-to-edge opt-out属性が無効になるが、同じtarget36アプリでもAndroid15上では属性が引き続き機能する。 gate追加と既定変更。r36には377864165がなく、r4で@EnabledSince(BAKLAVA)とPhoneWindow/ActivityRecordへの接続が追加される。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [画面端までの描画の適用除外を廃止 - 調査レポートの要約](../../../summaries/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away-summary.md)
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
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/java/com/android/internal/policy/PhoneWindow.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- services/core/java/com/android/server/wm/ActivityRecord.java
```

## 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_36_CONDITIONAL` → `TARGET_SDK_36_CONDITIONAL`。信頼度: High → High。
- 今回の差分解釈: gate追加と既定変更。r36には377864165がなく、r4で@EnabledSince(BAKLAVA)とPhoneWindow/ActivityRecordへの接続が追加される。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 では、targetSdkVersion 36 以上のアプリで `R.attr.windowOptOutEdgeToEdgeEnforcement` による edge-to-edge 強制の回避が無効になる。
Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下のアプリにこの変更が適用される根拠は確認していない。
影響があるのは、Android 15 の edge-to-edge 強制に対して opt-out 属性で対応していたアプリが、targetSdkVersion 36 に上げて Android 16 端末上で動く場合である。
対応候補は、opt-out 属性への依存をやめ、Compose / Views の insets 対応を実装・検証することである。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

#### 最初に確認する対応候補

- targetSdkVersion 36 対応前に、`windowOptOutEdgeToEdgeEnforcement` の利用箇所を棚卸しする。

- Android 16 端末または emulator で、該当画面の system bars / cutout / IME overlap を確認する。

- opt-out 前提の画面では、WindowInsets / Compose insets / Views edge-to-edge guidance に従って余白・スクロール領域・タップ領域を調整する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 当初調査では、互換性フラグで旧挙動へ戻せる可能性は推定にとどまり、公開互換性一覧にも掲載を確認できていない。顧客向けの確実な切戻し手段として案内しない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `TARGET_SDK_36_CONDITIONAL`

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで適用されるか | No | 公式文書は apps targeting Android 16 / API level 36 の変更として掲載。AOSP でも `DISABLE_OPT_OUT_EDGE_TO_EDGE` が `@EnabledSince(targetSdkVersion = BAKLAVA)` |
| targetSdkVersion 36 以上が必要か | Yes | `PhoneWindow.DISABLE_OPT_OUT_EDGE_TO_EDGE` Change ID 377864165 が `BAKLAVA` 以上で default enabled |
| 追加の実行時条件があるか | Yes | Android 16 端末上で実行され、アプリが `R.attr.windowOptOutEdgeToEdgeEnforcement=true` に依存している場合に実質影響が出る |
| Compat Change ID が関係するか | Yes | AOSP: `DISABLE_OPT_OUT_EDGE_TO_EDGE` / 377864165。公開 compat framework changes ページでは該当 ID / name は検索で見つからなかった |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [ ] OS update / all apps on Android 16 regardless of targetSdkVersion
- [ ] targetSdkVersion >= 36 on Android 16+
- [x] targetSdkVersion >= 36, with additional runtime conditions
- [ ] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] Unknown / needs more evidence

必要な実行時条件:
- Androidバージョン: Android 16 以上。公式文書は Android 15 端末上では opt-out が引き続き機能すると明記している。
- targetSdkVersion: 36 以上。
- 端末・形態: 特定 form factor 条件は確認していない。edge-to-edge 表示そのものは system bars / display cutout / insets を含む window 表示に関係する。
- 権限・API・コンポーネント条件: Activity / Window theme で `android:windowOptOutEdgeToEdgeEnforcement="true"` を使っていた場合に実質影響が出る。
- アプリ・プロセス状態の条件: Activity window 生成時、または application window 以外の window を追加する時の style 判定。

Compat framework:
- Change ID: 377864165
- 変更名: `DISABLE_OPT_OUT_EDGE_TO_EDGE`
- 既定状態: `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`。targetSdkVersion 36 以上で default enabled。
- テスト時の切替可否: AOSP の compat ChangeId として存在するため compat override 対象になり得る。ただし Android Developers の公開 compat framework changes ページでは該当 entry は見つからなかった。

分類信頼度:
- High

分類根拠:
- 公式文書ページ: `behavior-changes-16` の `User experience and system UI` セクション。
- 適用条件の公式記述: apps targeting Android 16 / API level 36 では opt-out 属性が deprecated and disabled。
- AOSPのtargetSdkVersion条件: `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` on Change ID 377864165。
- Compat frameworkの項目: AOSP annotation あり。公開 compat page は `377864165` / `DISABLE_OPT_OUT_EDGE_TO_EDGE` / `ENFORCE_EDGE_TO_EDGE` で検索したが該当なし。

<a id="変更内容what-changed"></a>

#### 変更内容

- Android 15 では、targetSdkVersion 35 以上のアプリに edge-to-edge が強制される一方、`windowOptOutEdgeToEdgeEnforcement=true` による opt-out が残っていた。
- Android 16 では、targetSdkVersion 36 以上のアプリに対して、その opt-out が無効化される。
- AOSP では `DISABLE_OPT_OUT_EDGE_TO_EDGE` Change ID が追加され、targetSdkVersion 36 以上で default enabled になる。
- `attrs.xml` の属性説明も、Android 15 の「将来 SDK で deprecated and disabled」から、Android 16 の「BAKLAVA 以上を target する app では ignored」に更新されている。

<a id="適用条件applicability"></a>

##### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

###### OS アップデート時の挙動

- Android 16 にアップデートしただけで適用されるか: 原則 No。
- targetSdkVersion に依存しない根拠: なし。AOSP の opt-out 無効化は `@EnabledSince(targetSdkVersion = BAKLAVA)` の compat change で制御される。
- Android 15 以前での挙動: Android 15 端末では、targetSdkVersion 36 のアプリでも `windowOptOutEdgeToEdgeEnforcement` は引き続き機能すると公式文書が明記している。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

###### targetSdkVersion 36 以上での挙動

- targetSdkVersion 36 以上で適用されるか: Yes。ただし Android 16 端末上での実行が必要。
- Android 16 以外で targetSdkVersion 36 にした場合の挙動: 公式文書上、Android 15 端末では opt-out は機能し続ける。
- opt-out / temporary override の有無: `R.attr.windowOptOutEdgeToEdgeEnforcement` による opt-out は Android 16 / targetSdkVersion 36 では無効。AOSP compat override でテスト上の切り替えは可能な可能性があるが、公開 compat page には該当 entry は見つからなかった。

<a id="その他の条件other-conditions"></a>

###### その他の条件

- 端末・形態: 特定の screen size / form factor gate は確認していない。
- permission: 権限条件なし。
- API usage: Window / Activity theme で `windowOptOutEdgeToEdgeEnforcement` を使っていた場合。
- manifest attribute: theme attribute `android:windowOptOutEdgeToEdgeEnforcement="true"`。
- component boundary: Activity window と、`WindowManagerGlobal.addView()` 経由の application window 以外の window private flag 付与で関連する。

<a id="影響分析impact-analysis"></a>

#### 影響分析

<a id="影響を受けるアプリaffected-apps"></a>

##### 影響を受けるアプリ

- Android 15 の edge-to-edge 強制に対して、`android:windowOptOutEdgeToEdgeEnforcement="true"` で一時回避していたアプリ。
- targetSdkVersion 36 へ更新し、Android 16 端末上で動作するアプリ。
- system bars / display cutout / IME / gesture navigation 周辺の insets 対応が不十分で、edge-to-edge 表示時にコンテンツがステータスバー・ナビゲーションバー・カットアウト領域と干渉するアプリ。

<a id="影響を受けないアプリnon-affected-apps"></a>

##### 影響を受けないアプリ

- targetSdkVersion 35 以下のまま Android 16 端末上で動作するアプリ。
- Android 15 端末上で動作する targetSdkVersion 36 アプリ。公式文書上、opt-out は引き続き機能する。
- すでに edge-to-edge / window insets 対応済みで、opt-out 属性に依存していないアプリ。
- `windowOptOutEdgeToEdgeEnforcement` を使っていないアプリ。

<a id="顧客影響customer-impact"></a>

#### 顧客影響

<a id="影響度impact-level"></a>

##### 影響度

- Medium

※ 仮評価。最終判断は人間が行う。

<a id="ビジネス影響business-impact"></a>

##### ビジネス影響

- ユーザー影響: edge-to-edge 未対応画面では、コンテンツ、ボタン、リスト末尾、入力欄が system bars や cutout と重なる可能性がある。
- 運用影響: targetSdkVersion 36 対応時の UI 回帰テスト対象が増える。
- 開発影響: opt-out 属性の削除と、Compose / Views それぞれの insets 対応が必要になる可能性がある。

### 対応と検証

<a id="対応候補required-actions"></a>

#### 対応候補

<a id="必須対応must"></a>

##### 必須対応

- targetSdkVersion 36 対応前に、`windowOptOutEdgeToEdgeEnforcement` の利用箇所を棚卸しする。
- Android 16 端末または emulator で、該当画面の system bars / cutout / IME overlap を確認する。
- opt-out 前提の画面では、WindowInsets / Compose insets / Views edge-to-edge guidance に従って余白・スクロール領域・タップ領域を調整する。

<a id="推奨対応recommended"></a>

##### 対応候補

- Android 15 / targetSdkVersion 36 と Android 16 / targetSdkVersion 36 を別シナリオとして比較し、公式文書にある OS 差分を確認する。
- UI screenshot / visual regression test に、gesture navigation、3-button navigation、landscape、display cutout、IME 表示を含める。
- `windowOptOutEdgeToEdgeEnforcement` は移行完了後に削除する。

<a id="任意対応optional"></a>

##### 任意対応

- compat override による isolated test が可能か、社内検証環境でのみ確認する。公開 compat page に掲載がないため、顧客向け rollback 手段としては扱わない。

<a id="検証方法verification-method"></a>

#### 検証方法

<a id="検証マトリクスmatrix"></a>

##### 検証マトリクス

| 端末 OS（Device OS） | targetSdkVersion | Compat flag | 期待挙動 |
| --- | --- | --- | --- |
| Android 15 | 35 | default | edge-to-edge enforcement は Android 15 の targetSdkVersion 35 変更として有効。ただし `windowOptOutEdgeToEdgeEnforcement=true` による opt-out は機能する |
| Android 15 | 36 | default | 公式文書上、`windowOptOutEdgeToEdgeEnforcement` は引き続き機能する |
| Android 16 | 35 | default | 本変更の opt-out 無効化は適用されない。OS アップデートだけでは targetSdkVersion 36 向け挙動にならない |
| Android 16 | 36 | default | `DISABLE_OPT_OUT_EDGE_TO_EDGE` が default enabled。`windowOptOutEdgeToEdgeEnforcement` は無効で edge-to-edge を opt-out できない |
| Android 16 | 35 | force-enabled if available | `DISABLE_OPT_OUT_EDGE_TO_EDGE` を強制有効化できる場合、targetSdkVersion 35 でも opt-out 無効化単体の影響を検証できる可能性がある |
| Android 16 | 36 | force-disabled if available | `DISABLE_OPT_OUT_EDGE_TO_EDGE` を強制無効化できる場合、旧 opt-out 挙動へ戻るかを検証できる可能性がある |

<a id="手順steps"></a>

##### 手順

- targetSdk変更: 同一 app で targetSdkVersion 35 と 36 の build variant を用意する。
- compat framework command: `adb shell am compat enable|disable 377864165 <package>` が利用可能か確認する。ただし公開 compat page に掲載がないため、利用可否は端末 build 依存として扱う。
- テスト方法: `windowOptOutEdgeToEdgeEnforcement=true` の Activity を用意し、status bar / navigation bar / IME / cutout と content の重なり、`decorFitsSystemWindows` 相当の挙動を確認する。
- 再現手順: Android 15 と Android 16 で同じ Activity を起動し、targetSdkVersion と compat override の組み合わせを切り替える。
- 期待結果: Android 16 / targetSdkVersion 36 / default では opt-out が効かず、edge-to-edge 前提の描画になる。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

検証対象 statement:

```text
For apps targeting Android 16 (API level 36), R.attr#windowOptOutEdgeToEdgeEnforcement is deprecated and disabled, and your app can't opt-out of going edge-to-edge.
```

適用条件として、公式文書は次も述べている。

```text
Android 15 device: R.attr#windowOptOutEdgeToEdgeEnforcement continues to work.
Android 16 device: R.attr#windowOptOutEdgeToEdgeEnforcement is disabled.
```

<a id="解釈interpretation"></a>

##### 解釈

この変更は Android 16 の `behavior-changes-16` に掲載されているため、初期分類は targetSdkVersion 36 以上向けである。
ただし targetSdkVersion 36 だけでは実質影響は発生せず、Android 16 端末上で実行され、かつアプリが `windowOptOutEdgeToEdgeEnforcement=true` に依存している場合に表示挙動が変わる。
Android 15 端末上では、targetSdkVersion 36 にしても opt-out は引き続き機能するという例外が公式文書で明示されている。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `core/java/com/android/internal/policy/PhoneWindow.java`
- `core/res/res/values/attrs.xml`
- `core/java/android/view/WindowManagerGlobal.java`
- `services/core/java/com/android/server/wm/ActivityRecord.java`
- `core/api/current.txt`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15 の基準挙動（baseline） | Android 16 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `PhoneWindow.DISABLE_OPT_OUT_EDGE_TO_EDGE` | Change ID 377864165 は存在しない | `@ChangeId` + `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` で追加 | 公式文書の「targetSdkVersion 36 以上で opt-out disabled」を直接制御する gate |
| `PhoneWindow.isEdgeToEdgeEnforced()` | style の `windowOptOutEdgeToEdgeEnforcement` が true なら edge-to-edge 強制を回避する | `isOptingOutEdgeToEdgeEnforcement()` 経由になり、opt-out enabled 判定が compat change に依存する | edge-to-edge を実際に強制するかどうかを判定する中心ロジック |
| `PhoneWindow.isOptOutEdgeToEdgeEnabled()` | なし | `DISABLE_OPT_OUT_EDGE_TO_EDGE` が enabled なら opt-out を false にする | targetSdkVersion 36 以上で style opt-out を無効化する直接根拠 |
| `attrs.xml` / `windowOptOutEdgeToEdgeEnforcement` | true の場合は enforcement が適用されないが、将来 SDK で disabled 予定 | BAKLAVA 以上を target する app では属性が ignored と明記 | public attr の開発者向け説明が公式 Behavior Change と一致する |
| `ActivityRecord.mOptOutEdgeToEdge` | style から opt-out を読む | style opt-out に加えて `PhoneWindow.isOptOutEdgeToEdgeEnabled()` を確認する | WindowManager 側の Activity 記録にも同じ opt-out 無効化 gate が反映されている |

必須記入項目（Required context）:
- 入口 / 呼出元: Activity window の theme 読み込み、`PhoneWindow.generateLayout()`、`WindowManagerGlobal.addView()`、`ActivityRecord` の theme attribute cache。
- 関連クラス・サービスの責務: `PhoneWindow` は app window の decor / system bars / edge-to-edge enforcement を設定する。`ActivityRecord` は WindowManager 側で Activity の window style 情報を保持する。
- アプリAPI・システムイベントから変更箇所への経路: app theme の `windowOptOutEdgeToEdgeEnforcement` -> `PhoneWindow.isEdgeToEdgeEnforced()` / `isOptingOutEdgeToEdgeEnforcement()` -> `PRIVATE_FLAG_EDGE_TO_EDGE_ENFORCED` と decor fitting / bar color の設定。
- 関連しない経路を除外した理由: SystemUI / PrintSpooler / tests の theme 利用は platform 内部アプリまたはテスト資産であり、顧客アプリ向け Behavior Change の適用 gate 判定には使わない。`OVERRIDE_LAYOUT_IN_DISPLAY_CUTOUT_MODE` は edge-to-edge enforcement に隣接する別 Change ID であり、本件の primary gate ではない。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| `DISABLE_OPT_OUT_EDGE_TO_EDGE = 377864165` と `@EnabledSince(BAKLAVA)` の追加 | Added behavior / changed condition | targetSdkVersion 36 以上で opt-out を無効化する条件が追加された | High |
| `isEdgeToEdgeEnforced()` が raw style boolean ではなく `isOptingOutEdgeToEdgeEnforcement()` を使うよう変更 | Changed condition / gate | style opt-out が compat change によって無視されるようになった | High |
| `attrs.xml` の説明が BAKLAVA 以上では ignored に変更 | API documentation behavior clarification | 公式 Behavior Change の開発者向け説明と一致する | High |
| `ActivityRecord` が `PhoneWindow.isOptOutEdgeToEdgeEnabled()` を考慮 | Added behavior / changed condition | WindowManager 側の Activity state にも同じ gate が伝播する | High |

必須分類（Required interpretation）:
- Added behavior: `DISABLE_OPT_OUT_EDGE_TO_EDGE` Change ID が Android 16 で追加された。
- Removed behavior: targetSdkVersion 36 以上かつ Android 16 上では、従来の style opt-out の効果が取り除かれる。
- Changed condition / gate: opt-out 判定が `windowStyle.getBoolean(...)` のみから、`isOptOutEdgeToEdgeEnabled()` との AND 条件に変わった。
- Changed default: targetSdkVersion 36 以上では `DISABLE_OPT_OUT_EDGE_TO_EDGE` が default enabled になり、opt-out enabled が false になる。
- No behavior change found: `R.attr.windowOptOutEdgeToEdgeEnforcement` の API surface 自体は残っている。既存属性の存在ではなく、実行時の解釈が変わっている。

<a id="事実evidence"></a>

##### 事実

- 公式文書は、この項目を apps targeting Android 16 / API level 36 の Behavior Change として掲載している。
- Android 16 AOSP の `PhoneWindow.java` には Change ID 377864165 `DISABLE_OPT_OUT_EDGE_TO_EDGE` が追加され、`@EnabledSince(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` が付いている。
- `Build.VERSION_CODES.BAKLAVA` は API level 36 である。
- Android 16 AOSP の `PhoneWindow.isOptOutEdgeToEdgeEnabled()` は、`DISABLE_OPT_OUT_EDGE_TO_EDGE` が enabled の場合に opt-out を許可しない。
- Android 16 AOSP の `attrs.xml` は、BAKLAVA 以上を target する app では `windowOptOutEdgeToEdgeEnforcement` が ignored と説明している。
- 公開 compat framework changes ページを `377864165`、`DISABLE_OPT_OUT_EDGE_TO_EDGE`、`309578419`、`ENFORCE_EDGE_TO_EDGE` で検索したが、該当 entry は見つからなかった。

<a id="観察observations"></a>

##### 観察

- Android 15 の `PhoneWindow.isEdgeToEdgeEnforced()` は style の opt-out boolean を直接見ていた。
- Android 16 では style boolean が true でも、compat change `DISABLE_OPT_OUT_EDGE_TO_EDGE` が enabled なら opt-out として扱われない。
- `WindowManagerGlobal.addView()` と `ActivityRecord` も `PhoneWindow` の helper を使うため、client side と server side の両方で opt-out enabled 判定がそろっている。

<a id="仮説hypotheses"></a>

##### 仮説

- 実機または CTS では、compat override により `DISABLE_OPT_OUT_EDGE_TO_EDGE` を force-disabled にすると旧 opt-out 挙動を再現できる可能性がある。ただし公開 compat ページに掲載されていないため、顧客向けには rollback 手段として案内しない。

<a id="結論conclusions"></a>

##### 調査上の結論

- 主分類は `TARGET_SDK_36_CONDITIONAL`。
- Android 16 / targetSdkVersion 35 では、本変更だけを理由に opt-out が無効になるとは判断しない。
- Android 16 / targetSdkVersion 36 では、`windowOptOutEdgeToEdgeEnforcement=true` に依存していた Activity / Window は opt-out できず、edge-to-edge 前提の insets 対応が必要になる。

<a id="適用ゲート根拠applicability-gate-evidence"></a>

##### 適用ゲート根拠

- targetSdkVersionによる適用条件: `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` on `DISABLE_OPT_OUT_EDGE_TO_EDGE`。
- CompatChanges.isChangeEnabled / ChangeId: `CompatChanges.isChangeEnabled(DISABLE_OPT_OUT_EDGE_TO_EDGE)` / `info.isChangeEnabled(DISABLE_OPT_OUT_EDGE_TO_EDGE)`。
- @EnabledAfter / @EnabledSince / default state: `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`。targetSdkVersion 36 以上で default enabled。
- Build.VERSION / SDK_INT gate: `Build.VERSION_CODES.BAKLAVA = 36`。
- DeviceConfig / resources config: 該当なし。
- Permission/AppOps gate: 該当なし。
- Manifest/property gate: theme attribute `windowOptOutEdgeToEdgeEnforcement=true` を使っている場合に影響が顕在化する。
- No gate found: 公開 compat framework changes ページには該当 entry が見つからなかった。
- Gate conclusion: Android 16 以上かつ targetSdkVersion 36 以上で `DISABLE_OPT_OUT_EDGE_TO_EDGE` が有効になり、style opt-out が無効化される。実質影響は opt-out 属性に依存していたアプリに限定される。
- Reasoning from source context: `PhoneWindow.isEdgeToEdgeEnforced()` が edge-to-edge enforcement の実行判定であり、その前段の opt-out 判定が targetSdkVersion 36 以上で無効化されるため。

<a id="結論conclusion"></a>

#### 結論

この変更は、Android 16 端末上で targetSdkVersion 36 以上にしたアプリに対し、`windowOptOutEdgeToEdgeEnforcement` による edge-to-edge 回避を無効化する。
OS アップデートだけで targetSdkVersion 35 以下のアプリへ同じ変更が適用されるとは説明しない。
顧客向けには、targetSdkVersion 36 対応時に opt-out 属性への依存をなくし、edge-to-edge / insets 対応を完了する必要がある、と説明する。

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

<a id="behavior-change-文書behavior-change-source"></a>

##### Behavior Change 文書

文書:
- https://developer.android.com/about/versions/16/behavior-changes-16#edge-to-edge

セクション:
- Edge to edge opt-out going away

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-30

<a id="信頼度confidence"></a>

##### 信頼度

- High

理由:
- 公式 Behavior Change 原文、AOSP の `@ChangeId` / `@EnabledSince(BAKLAVA)`、`PhoneWindow` の opt-out 判定、属性コメントの Android 16 差分が一致している。
- 公開 compat framework changes ページに Change ID は掲載されていないが、AOSP annotation で default state と targetSdkVersion gate を確認できる。

<a id="参照references"></a>

#### 参照

<a id="ドキュメントdocumentation"></a>

##### ドキュメント

- https://developer.android.com/about/versions/16/behavior-changes-16#edge-to-edge
- https://developer.android.com/about/versions/15/behavior-changes-15#edge-to-edge
- https://developer.android.com/reference/android/R.attr#windowOptOutEdgeToEdgeEnforcement
- https://developer.android.com/develop/ui/compose/layouts/insets
- https://developer.android.com/develop/ui/views/layout/edge-to-edge
- https://developer.android.com/about/versions/16/reference/compat-framework-changes

##### AOSP

- `core/java/com/android/internal/policy/PhoneWindow.java`
- `core/res/res/values/attrs.xml`
- `core/java/android/view/WindowManagerGlobal.java`
- `services/core/java/com/android/server/wm/ActivityRecord.java`
- `core/api/current.txt`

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

<a id="事実facts"></a>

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

[関連要約](../../../summaries/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

注記:

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 影響 |
| --- | --- |
| Android 16 / targetSdkVersion 35 | 本変更による opt-out 無効化は適用されない |
| Android 16 / targetSdkVersion 36 | opt-out 属性は無効。edge-to-edge を回避できない |
| Android 16 / targetSdkVersion 36 + 必須条件 | `windowOptOutEdgeToEdgeEnforcement` 依存画面で UI overlap / insets 不備が顕在化する可能性がある |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 OS（Device OS） | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 15 | 35 | edge-to-edge enforcement は Android 15 の targetSdkVersion 35 変更として有効。ただし opt-out 属性は機能する |
| Android 15 | 36 | 公式文書上、opt-out 属性は引き続き機能する |
| Android 16 | 35 | 本変更による opt-out 無効化は適用されない |
| Android 16 | 36 | opt-out 属性は無効。edge-to-edge 表示を前提に insets 対応が必要 |

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

Android 16 で targetSdkVersion を 36 以上にすると、Android 15 で一時回避として使えた `windowOptOutEdgeToEdgeEnforcement` が効かなくなります。
そのため、Android 16 端末では edge-to-edge 表示を前提に、ステータスバー、ナビゲーションバー、カットアウト、IME とコンテンツが重ならないように対応する必要があります。
targetSdkVersion 35 以下のまま Android 16 に OS アップデートしただけでは、この opt-out 無効化は原則として発生しません。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-16#edge-to-edge
- AOSP files: `PhoneWindow.java`, `attrs.xml`, `WindowManagerGlobal.java`, `ActivityRecord.java`, `current.txt`
- AOSP source context: `PhoneWindow.isEdgeToEdgeEnforced()` が `isOptingOutEdgeToEdgeEnforcement()` を呼び、`DISABLE_OPT_OUT_EDGE_TO_EDGE` Change ID で opt-out 可否を判定する。
- 差分解釈: added behavior / changed condition / changed default。Android 16 で opt-out 無効化 Change ID が追加され、targetSdkVersion 36 以上で default enabled になる。
- Gate conclusion: Android 16 以上かつ targetSdkVersion 36 以上で適用。実質影響は opt-out 属性に依存していたアプリに限定される。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](edge-to-edge-opt-out-going-away.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
