<a id="safer-intents"></a>

# Intentの安全性強化

## 結論と対応

受信アプリがmanifest intentMatchingFlagsで厳格matchingへopt-inし、明示Intentもfilter/action整合を求める。 主要matching関数はr36にも存在し該当差分なし。r4でもreceiver manifest flagを使うopt-inとresolver除去/warningの直接対応を再確認した。

- 主分類: OPT_IN_ONLY
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- exported components の intent filters と、外部 app から届く explicit intents を棚卸しする。
- `android:intentMatchingFlags="enforceIntentFilter"` を application-level で入れる前に、partner app / SDK / launcher / notification / shortcut 連携を検証する。
- 互換性が必要な component は component-level `none` で一時的に除外する。

### 主な未確認・制約

- 対象SDK 35での明示的有効化と将来の既定強制適用については、原調査の実装解釈・計画に関する推論を含む。実機・CTS・SDKツールで確認済みの結果とは区別する。
- target35のmanifest設定保存と製品SDK/tooling、実機のpartner連携は未実施。API35以前の別AppCompat matching経路やStrictMode telemetryを新規opt-inの実blockと混同しない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16、複数アプリ間、明示opt-inしたアプリ/component。 enableIntentMatchingFlags feature flag+component enforceIntentFilter。same-app、system/root、filter無しはskip、component noneは抑止。enforce pathにtarget36 gateなし。

### OS更新・targetSdkVersion・Compat条件

enableIntentMatchingFlags feature flag+component enforceIntentFilter。same-app、system/root、filter無しはskip、component noneは抑止。enforce pathにtarget36 gateなし。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- exported components の intent filters と、外部 app から届く explicit intents を棚卸しする。
- `android:intentMatchingFlags="enforceIntentFilter"` を application-level で入れる前に、partner app / SDK / launcher / notification / shortcut 連携を検証する。
- 互換性が必要な component は component-level `none` で一時的に除外する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36にもintentMatchingFlagsを使う主要matching関数があり、feature flag有効時には受信側enforceIntentFilter指定で不一致の解決候補を除去する。same-app、system／root、filterなしは除外される。feature flag無効時には別の旧AppCompat matching処理へ戻る。
- 比較先・旧target（35）の期待挙動: Android16 r4／targetSdkVersion 35でも、新しいmatching経路が有効かつ受信componentがmanifestでopt-inしていれば、cross-appの不一致や許可されないnull actionをblockする。none指定・同一アプリ等の例外は優先され、target35であること自体はこの経路の免除条件ではない。
- 比較先・新target（36）の期待挙動: Android16 r4／targetSdkVersion 36でも35と同じ受信側opt-inと例外条件。target36化だけでこの新しいmatching強制を開始しない。既存の旧AppCompat保護・StrictMode通知など別経路は、opt-inの既定状態と切り分ける。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 対象SDK 35での明示的有効化と将来の既定強制適用については、原調査の実装解釈・計画に関する推論を含む。実機・CTS・SDKツールで確認済みの結果とは区別する。
- target35のmanifest設定保存と製品SDK/tooling、実機のpartner連携は未実施。API35以前の別AppCompat matching経路やStrictMode telemetryを新規opt-inの実blockと混同しない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Safer Intents](https://developer.android.com/about/versions/16/behavior-changes-16#safer-intents)
- 検証対象の説明: 受信アプリがmanifest intentMatchingFlagsで厳格matchingへopt-inし、明示Intentもfilter/action整合を求める。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `services/core/java/com/android/server/pm/SaferIntentUtils.java` — `enforceIntentFilterMatchingWithIntentMatchingFlags|isSameApp|comp == null|INTENT_MATCHING_FLAGS_NONE|INTENT_MATCHING_FLAGS_ENFORCE_INTENT_FILTER|blockIntent|Access blocked|resolveInfos.remove`。受信側manifest opt-in、same-app/system-root/filter無し例外、warning+実際のresolver削除。
- `platform/frameworks/base` / `core/res/res/values/attrs_manifest.xml` — `name="intentMatchingFlags"|name="none" value="0x0001"|name="enforceIntentFilter"|name="allowNullAction"`。application/component attributeとnone優先、enforce/allowNullActionの値。

### 差分解釈

主要matching関数はr36にも存在し該当差分なし。r4でもreceiver manifest flagを使うopt-inとresolver除去/warningの直接対応を再確認した。

比較元で確認した挙動: Android15 r36にもintentMatchingFlagsを使う主要matching関数があり、feature flag有効時には受信側enforceIntentFilter指定で不一致の解決候補を除去する。same-app、system／root、filterなしは除外される。feature flag無効時には別の旧AppCompat matching処理へ戻る。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「enableIntentMatchingFlags feature flag+component enforceIntentFilter。same-app、system/root、filter無しはskip、component noneは抑止。enforce pathにtarget36 gateなし。」であり、分類 `OPT_IN_ONLY` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

対象SDK 35での明示的有効化と将来の既定強制適用については、原調査の実装解釈・計画に関する推論を含む。実機・CTS・SDKツールで確認済みの結果とは区別する。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

受信アプリがmanifest intentMatchingFlagsで厳格matchingへopt-inし、明示Intentもfilter/action整合を求める。 主要matching関数はr36にも存在し該当差分なし。r4でもreceiver manifest flagを使うopt-inとresolver除去/warningの直接対応を再確認した。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [Intentの安全性強化の要約](../../../summaries/target/security/safer-intents-summary.md)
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
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- services/core/java/com/android/server/pm/SaferIntentUtils.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/res/res/values/attrs_manifest.xml
```

## 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OPT_IN_ONLY` → `OPT_IN_ONLY`。信頼度: High → High。
- 今回の差分解釈: 主要matching関数はr36にも存在し該当差分なし。r4でもreceiver manifest flagを使うopt-inとresolver除去/warningの直接対応を再確認した。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

- Android 16 の Safer Intents は receiving app が manifest で opt-in した場合に、cross-app incoming intents をより厳格に matching する security feature として整理できる。
- explicit intent が target component の intent filter に match しない場合、または action が null で `allowNullAction` がない場合、opt-in 済み component では resolution result から削除される。
- same-app intent handling は明示的に skip される。
- `intentMatchingFlags` 未指定では enforcement されないため、Android 16 初期時点の impact は opt-in に限定される。
- AOSP evidence では targetSdkVersion 36 gate は確認できないため、「targetSdkVersion 36 化だけで壊れる」と説明してはいけない。
- 将来 default / opt-out / mandatory enforcement への移行は公式 roadmap として記録するが、Android 16 `android-16.0.0_r4` の AOSP evidence では具体的 gate は確認できなかった。

- 主分類: `OPT_IN_ONLY`
- 信頼度: High

#### 最初に確認する対応候補

- exported components の intent filters と、外部 app から届く explicit intents を棚卸しする。

- `android:intentMatchingFlags="enforceIntentFilter"` を application-level で入れる前に、partner app / SDK / launcher / notification / shortcut 連携を検証する。

- 互換性が必要な component は component-level `none` で一時的に除外する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 対象SDK 35での明示的有効化と将来の既定強制適用については、原調査の実装解釈・計画に関する推論を含む。実機・CTS・SDKツールで確認済みの結果とは区別する。

### 対象条件と影響

<a id="applicability-classification"></a>

#### 適用条件分類

主分類: `OPT_IN_ONLY`

追加条件:

- Android 16 以上の platform / `enable_intent_matching_flags` feature flag が有効
- receiving app または receiving component が `android:intentMatchingFlags` で `enforceIntentFilter` に opt-in
- cross-app intent resolution が発生
- target component が intent filter を持つ
- incoming explicit intent が filter に match しない、または action が null で `allowNullAction` がない

Classification caveat:

- AOSP evidence では targetSdkVersion 36 gate は確認できなかった。
- `OPT_IN_ONLY` は、公式文書の opt-in statement と AOSP manifest opt-in gate に直接対応する分類。
- 顧客向けには「Android 16 へ OS update しただけ」「targetSdkVersion 36 にしただけ」「manifest opt-in した時」を分けて説明する。

Compat framework:

- AppCompat fallback path の Change ID: `161252188` / `ENFORCE_INTENTS_TO_MATCH_INTENT_FILTERS`
- 既定状態: `@Disabled`
- Override: `@Overridable`
- Android 16 documented opt-in path は manifest `intentMatchingFlags`
- 公式 compat framework changes ページでは Safer Intents 関連 entry は確認できなかったため、force-enable / force-disable は公式 evidence から断定しない。

<a id="expected-behavior-matrix"></a>

#### 期待挙動の比較

| 条件 | 期待挙動 | 顧客向け説明 |
|---|---|---|
| Android 16 / targetSdkVersion 35 | `intentMatchingFlags` 未指定なら従来挙動。AOSP 上、opt-in 指定があれば enforcement される可能性は残る | OS update だけでは通常 impact なし |
| Android 16 / targetSdkVersion 36 | `intentMatchingFlags` 未指定なら従来挙動。opt-in した receiving app / component だけ enforcement | targetSdkVersion 36 化だけではなく manifest opt-in が必要 |
| Android 15 / targetSdkVersion 36 | Android 16 documented opt-in behavior の対象外。attr / feature flag 状態は platform build 依存 | Android 15 端末上の target 36 検証は参考扱い |

<a id="detailed-scenario-matrix"></a>

#### 詳細シナリオの比較

| 条件 | 期待挙動 |
|---|---|
| Android 16 / targetSdkVersion 36 / no `android:intentMatchingFlags` | enforcement なし。従来挙動 |
| application-level `enforceIntentFilter` | component が override しなければ app 内 components に継承 |
| component-level `enforceIntentFilter` | 該当 component に enforcement |
| application-level `enforceIntentFilter` + component-level `none` | component-level `none` が優先され、該当 component は opt-out |
| `enforceIntentFilter + allowNullAction` | filter match は要求するが null action は許容 |
| conflicting flags including `none` | `none` は special matching rules を無効化する意図。component flags 指定時は component が優先 |
| explicit intent matches target component's filter | block されない |
| explicit intent does not match target component's filter | cross-app かつ opt-in 済みなら block |
| intent without action | `allowNullAction` なしの opt-in component では block |
| same-app explicit intent | enforcement 対象外 |
| cross-app explicit intent | enforcement 対象 |
| exported receiver | cross-app receiver intent が filter 不一致なら block |
| exported activity | cross-app activity start が filter 不一致なら block |
| exported service | cross-app service resolution が filter 不一致なら block |
| exported provider | attr は parsing 対象だが、今回確認した runtime enforcement path は provider を直接扱わない |
| external partner app sends legacy explicit intent | filter/action が合わなければ integration break |
| blocked intent warning log | `PackageManager` tag で `"Intent does not match component's intent filter:"` / `"Access blocked:"` |
| app does not opt in | Android 16 初期時点では従来挙動 |
| app opts in globally but disables one receiver | receiver-level `none` により該当 receiver は除外 |

<a id="developer-impact"></a>

#### 開発者への影響

影響対象:

- Safer Intents に opt-in するアプリ
- exported activity / receiver / service / provider を持つアプリ
- cross-app explicit intents を受けるアプリ
- action のない intent を受ける可能性があるアプリ
- intent filter と一致しない explicit intent を受けるアプリ
- partner app / SDK / launcher / shortcut / notification / broadcast sender と連携するアプリ
- deep link / app link / custom action / implicit-to-explicit migration を行っているアプリ
- application-level enforcement と component-level override を混在させるアプリ
- Safer Intents に opt-in しないが、将来 default enforcement に備える必要があるアプリ

Android 16 初期時点では、opt-in しないアプリの既存 behavior は原則維持される。したがって、顧客向け説明では次を混ぜない。

- Android 16 へ OS update しただけの影響
- targetSdkVersion 36 化しただけの影響
- manifest で Safer Intents に opt-in した時の影響

### 対応と検証

<a id="recommended-action-candidates"></a>

#### 対応候補

- exported components の intent filters と、外部 app から届く explicit intents を棚卸しする。
- `android:intentMatchingFlags="enforceIntentFilter"` を application-level で入れる前に、partner app / SDK / launcher / notification / shortcut 連携を検証する。
- 互換性が必要な component は component-level `none` で一時的に除外する。
- null action を受ける正当な互換要件がある場合のみ `allowNullAction` を検討する。
- blocked intent log を QA で確認する。
- 将来 default enforcement に備え、opt-in しない場合でも explicit intent が target component の filter と一致するよう送信側 / 受信側を修正する。

<a id="test-considerations"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 36
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較
- `android:intentMatchingFlags` 未指定
- `android:intentMatchingFlags="enforceIntentFilter"`
- `android:intentMatchingFlags="none"`
- `android:intentMatchingFlags="enforceIntentFilter|allowNullAction"`
- application-level と component-level の override
- explicit intent が target component filter と一致する場合
- explicit intent が target component filter と一致しない場合
- action なし intent
- same-app intent
- cross-app intent
- exported activity / receiver / service / provider
- partner app からの legacy explicit intent
- blocked intent 時の app behavior
- logcat tag `PackageManager` の warning
- fallback / compatibility handling
- future default enforcement を想定した regression testing

### 調査の根拠

<a id="official-documentation-review"></a>

#### 公式ドキュメント確認

2026-07-03 に公式ドキュメントの Safer Intents セクションを再確認した。対象ページは 2026-07-01 UTC 更新として表示されていた。

確認した公式記述:

- Safer Intents は Android の intent resolution mechanism の security を高める multi-phase initiative。
- Android 15 では sending app 側に焦点があり、Android 16 では receiving app 側が manifest で strict intent resolution に opt-in できる。
- explicit intent が component を直接指定する場合、その component の intent filter と一致すべき。
- action がない intent は intent filter に match すべきではない。
- これらの変更は複数 app が関与する場合にだけ適用され、同一 app 内の intent handling には影響しない。
- Android 16 初期の impact は opt-in に限定されるが、将来は strict intent resolution を default にする roadmap がある。

依頼文の Original statements / Applicability details と公式本文に実質差分は見つからなかった。

<a id="facts"></a>

#### 事実

<a id="manifest-attribute--flags"></a>

##### Manifest属性とフラグ

Android 16 の `attrs_manifest.xml` には `android:intentMatchingFlags` が定義されている。この attribute は `<application>` と component tags に指定できる。

対象 tags:

- `<application>`
- `<activity>`
- `<activity-alias>`
- `<receiver>`
- `<service>`
- `<provider>`

Supported flags:

- `none` (`0x0001`): special matching rules を無効化する。conflicting values では `none` を優先する意図が documented。
- `enforceIntentFilter` (`0x0002`): incoming intents に対して strict matching を適用する。
- `allowNullAction` (`0x0004`): `enforceIntentFilter` と併用し、action が null の intent を許容する。

Reviewed source:

- `core/res/res/values/attrs_manifest.xml`
- `core/api/current.txt`
- `core/res/res/values/public-final.xml`

<a id="api-surface--android-15-baseline"></a>

##### API定義とAndroid 15の基準状態

Android 16 `core/api/current.txt` では `android.R.attr.intentMatchingFlags` が `@FlaggedApi("android.security.enable_intent_matching_flags")` 付きで public attr として固定 ID を持つ。

Android 15 tag にも同 attr と parsing / enforcement code は存在するが、API surface では public staging 側であり、Android 16 で public final attr に移っている。したがって Android 16 / API 36 SDK で manifest attribute として利用される behavior と整理する。

<a id="manifest-parsing--inheritance"></a>

##### Manifestの解析と継承

Application-level:

- `ParsingPackageUtils` が `R.styleable.AndroidManifestApplication_intentMatchingFlags` を読み、package-level flags に保存する。

Component-level:

- `ParsedActivityUtils`
- `ParsedServiceUtils`
- `ParsedProviderUtils`
- receiver / activity-alias parsing path

`ParsedMainComponentUtils.parseMainComponent(...)` は、`android.security.Flags.enableIntentMatchingFlags()` が有効な場合に application flags と component flags を解決し、component に保存する。

`resolveIntentMatchingFlags(applicationFlags, componentFlags)` の挙動:

- component flags が 0 の場合は application flags を継承する。
- component flags が指定されている場合は component flags を優先する。

Unit test evidence:

- `ParsedMainComponentUtilsTest#testResolveIntentMatchingFlags`
- application-level `enforceIntentFilter` + component-level `none` は `none`
- application-level `enforceIntentFilter|allowNullAction` + component-level `enforceIntentFilter` は `enforceIntentFilter`
- application-level 未指定 + component-level `enforceIntentFilter|allowNullAction` は component flags

<a id="enforcement-path"></a>

##### 制約を適用する処理経路

PackageManager の resolution path から `SaferIntentUtils.enforceIntentFilterMatching(...)` が呼ばれる。

Reviewed source:

- `services/core/java/com/android/server/pm/ComputerEngine.java`
- `services/core/java/com/android/server/pm/ResolveIntentHelper.java`
- `services/core/java/com/android/server/pm/SaferIntentUtils.java`

Android 16 の manifest opt-in path:

- `Flags.enableIntentMatchingFlags()` が true の場合、`enforceIntentFilterMatchingWithIntentMatchingFlags(...)` が使われる。
- caller が system / root 相当の場合は skip。
- caller と target component が same app の場合は `UserHandle.isSameApp(...)` で skip。
- target component に intent filter がない場合は skip。
- component flags が 0、`none`、または `enforceIntentFilter` を含まない場合は enforcement しない。
- `enforceIntentFilter` が有効な場合、explicit intent が target component の intent filter に match しないと block 対象。
- intent action が null の場合、`allowNullAction` がない限り block 対象。
- block 時は `PackageManager` tag で `"Intent does not match component's intent filter:"` と `"Access blocked:"` が warning log として出る。

<a id="component-scope"></a>

##### コンポーネントの適用範囲

AOSP の `SaferIntentUtils.infoToComponent(...)` は ActivityInfo と ServiceInfo を扱い、receiver は ActivityInfo として解決される。Provider は manifest attribute の parsing 対象だが、調査した intent resolution enforcement path では provider を intent で起動する経路は確認できなかった。

このため、顧客向けには exported provider を「attribute は指定可能だが、Safer Intents の主な runtime impact は activity / receiver / service の cross-app intent resolution」として分けて説明する。

<a id="android-15-sender-side--app-compat-path"></a>

##### Android 15の送信側処理とアプリ互換性処理の経路

`SaferIntentUtils` には Android 15 由来の AppCompat path もある。

- Change ID: `161252188`
- Symbol: `ENFORCE_INTENTS_TO_MATCH_INTENT_FILTERS`
- Annotation: `@Disabled`
- `@Overridable`

この path は `Flags.enforceIntentFilterMatch()` と compat change によって sending app 側の enforcement を扱う既存実装である。一方、Android 16 の公式 Safer Intents セクションで説明される主 mechanism は receiving app 側の manifest opt-in `android:intentMatchingFlags` である。

公式 Android 16 compat framework changes ページでは、2026-07-03 の検索時点で Safer Intents 関連 Change ID は確認できなかった。

<a id="observations"></a>

#### 観察

##### Receiving app opt-in の根拠

Android 16 の新 path は receiving app の manifest に保存された component flags を読み、`enforceIntentFilter` が指定された component だけで strict matching を有効化する。これは公式文書の「Android 16 では receiving app 側に control が移る」という説明と一致する。

<a id="explicit-intent-matching"></a>

##### 明示的Intentの照合

`SaferIntentUtils` は target component の `ParsedIntentInfo` から `IntentFilter` を取り出し、`IntentResolver.intentMatchesFilter(...)` で incoming intent と比較する。どの filter にも match しない場合、opt-in 済み component では resolution result から削除される。

<a id="null-action-intent"></a>

##### actionがnullのIntent

`args.intent.getAction() == null` の場合、`allowNullAction` がなければ block 対象になる。この経路は公式文書の「Intents Without an Action Cannot Match any Intent Filter」を実装で裏付けている。

##### Same-app は対象外

caller UID と target UID が same app の場合、enforcement loop は continue する。これにより同一アプリ内の explicit intent handling は対象外になる。

##### Opt-in disabled の場合

`intentMatchingFlags` 未指定では component flags は 0 となり、`enforceIntentFilter` が false になる。したがって Android 16 初期時点の影響は manifest opt-in に限定され、既存アプリ破壊リスクは抑えられる。

<a id="targetsdkversion-gate"></a>

##### targetSdkVersionによる適用条件

AOSP の `intentMatchingFlags` parsing / enforcement path では、targetSdkVersion 36 を直接確認する gate は見つからなかった。公式 behavior change page は target SDK 36 以上向けだが、実装上の主 gate は manifest opt-in である。

<a id="future-roadmap"></a>

##### 今後の計画

公式文書は将来 strict intent resolution を default behavior にする計画を述べている。しかし `android-16.0.0_r4` の AOSP evidence では、future default / opt-out / mandatory enforcement の具体的 API level gate、TODO、公開 compat entry は確認できなかった。

<a id="hypotheses"></a>

#### 仮説

- targetSdkVersion 35 のアプリでも、Android 16 上で `android:intentMatchingFlags` が parser に認識され、`enforceIntentFilter` が保存される場合、実装上は enforcement 対象になる可能性がある。
- 実務上は `intentMatchingFlags` が Android 16 SDK で public final attr になったため、targetSdkVersion 36 化と同時に opt-in するケースが中心になる可能性が高い。
- 将来 default enforcement になる場合、現在 opt-in していない receiving apps も cross-app explicit intent の filter mismatch による互換性問題を受ける可能性がある。

これらは AOSP 実装と公式 roadmap からの推論であり、実機 / CTS / SDK tooling で追加確認すべきである。

### 調査情報と参照

#### 調査メタデータ

- Androidバージョン: Android 16
- Version directory: `android16`
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 以前のtargetSdkVersion: 35
- 対象targetSdkVersion: 36
- Behavior Change section: Safer Intents
- 公式文書URL: https://developer.android.com/about/versions/16/behavior-changes-16#safer-intents
- Official documentation category: Security
- 適用条件分類: `OPT_IN_ONLY`
- 信頼度: High


Confidence note: 公式文書はAndroid 16初期impactをmanifest opt-inに限定している。AOSPでも`android:intentMatchingFlags` / feature flag / cross-app resolutionが実際の適用条件であり、targetSdkVersion 36だけでは有効にならないことを確認できるため、`OPT_IN_ONLY`としてHigh confidenceとする。

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date"></a>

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
- 全件再検証の横断記録は [`android16/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/target/security/safer-intents-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="key-evidence"></a>

#### 主要な根拠

- `android:intentMatchingFlags` は `<application>`, `<activity>`, `<activity-alias>`, `<receiver>`, `<service>`, `<provider>` で指定可能。
- supported flags は `enforceIntentFilter`, `none`, `allowNullAction`。
- component-level flags は application-level flags を override する。
- flags 未指定、`none`、または `enforceIntentFilter` なしの場合は enforcement されない。
- same-app caller は `UserHandle.isSameApp(...)` により skip される。
- blocked 時は `PackageManager` tag で `"Intent does not match component's intent filter:"` と `"Access blocked:"` が出る。

<a id="expected-behavior"></a>

#### 期待挙動

| 条件 | 期待挙動 |
|---|---|
| Android 16 / targetSdkVersion 35 / no opt-in | 従来挙動 |
| Android 16 / targetSdkVersion 36 / no opt-in | 従来挙動 |
| Android 16 / targetSdkVersion 36 / application-level opt-in | component に継承。component-level override 可能 |
| Android 16 / targetSdkVersion 36 / component-level `none` | 該当 component は enforcement なし |
| same-app explicit intent | enforcement 対象外 |
| cross-app explicit intent / filter mismatch | opt-in 済みなら block |
| null action intent | `allowNullAction` がなければ opt-in 済み component で block |

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](safer-intents.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
