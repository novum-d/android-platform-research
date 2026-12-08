<a id="apps-targeting-android-16-cross-reference-調査レポート"></a>

# Android 16対象アプリへの相互参照 調査レポート

## 結論と対応

この項目はAndroid 16のtarget専用ページへの案内であり、独立した実行時の挙動変更ではない。targetSdkVersion 36への対応要否は参照先の各調査単位で判定する。

- 主分類: UNKNOWN_NEEDS_MORE_EVIDENCE
- 信頼度: High for documentation role; Low for runtime applicability, because no runtime behavior exists for this item
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 既存の対応と検証の候補を用途に合わせて確認し、個別アプリの実装・実機結果を記録する。

### 主な未確認・制約

- 信頼度の高評価は文書の参照導線としての位置づけに対するもので、個々の実行時適用条件を保証するものではない。当初調査で指定アンカーは確認できず、最寄りの公式ページ間リンクを対象としている。
- 参照項目のためruntime分類はUNKNOWNを維持し、文書役割Highとruntime適用Lowを分ける。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- 文書冒頭の相互参照であり独立したランタイム変更ではない。 runtime適用条件なし。target36ページ内の個別各項目で判定する。

### OS更新・targetSdkVersion・Compat条件

runtime適用条件なし。target36ページ内の個別各項目で判定する。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 既存の対応と検証の候補を用途に合わせて確認し、個別アプリの実装・実機結果を記録する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: この項目はAndroid16のall-appsページからtarget専用ページへ進むための文書上の案内であり、Android15上の動作を定義しない。API定数の存在を実行時の比較結果へ代用しない。
- 比較先・旧target（35）の期待挙動: 独立した実行時の期待結果は該当しない。Android16／targetSdkVersion 35での適用可否は参照先の各項目で判定し、all-apps変更や明示的opt-inも別に確認する。
- 比較先・新target（36）の期待挙動: 独立した実行時の期待結果は該当しない。Android16／targetSdkVersion 36での適用可否は各項目の個別ゲート・端末条件・例外で判定する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 信頼度の高評価は文書の参照導線としての位置づけに対するもので、個々の実行時適用条件を保証するものではない。当初調査で指定アンカーは確認できず、最寄りの公式ページ間リンクを対象としている。
- 参照項目のためruntime分類はUNKNOWNを維持し、文書役割Highとruntime適用Lowを分ける。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [ページ冒頭の全アプリ/target別案内](https://developer.android.com/about/versions/16/behavior-changes-all)
- 検証対象の説明: 全アプリ向けページ冒頭はtargetSdkVersion 36以上向け変更一覧も確認するよう案内している。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈



### 差分解釈

公式all-apps冒頭からtarget専用ページへの参照。独立runtime statementではないため、機械的なソースdiff/gateを割り当てない。

比較元で確認した挙動: この項目はAndroid16のall-appsページからtarget専用ページへ進むための文書上の案内であり、Android15上の動作を定義しない。API定数の存在を実行時の比較結果へ代用しない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「runtime適用条件なし。target36ページ内の個別各項目で判定する。」であり、分類 `UNKNOWN_NEEDS_MORE_EVIDENCE` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

信頼度の高評価は文書の参照導線としての位置づけに対するもので、個々の実行時適用条件を保証するものではない。当初調査で指定アンカーは確認できず、最寄りの公式ページ間リンクを対象としている。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

この項目はAndroid 16のtarget専用ページへの案内であり、独立した実行時の挙動変更ではない。targetSdkVersion 36への対応要否は参照先の各調査単位で判定する。 信頼度はHigh for documentation role; Low for runtime applicability, because no runtime behavior exists for this item。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [Android 16対象アプリへの相互参照 調査レポートの要約](../../../summaries/all/overview/apps-targeting-android-16-cross-reference-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

## 所有者の判断

最終優先度:
- TBD by human

最終 severity（Final Severity）:
- TBD by human

顧客説明優先度:
- TBD by human

分類ラベル追加要否（Need repository classification label update）:
- TBD by human

リリース判定（Release readiness decision）:
- TBD by human

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `UNKNOWN_NEEDS_MORE_EVIDENCE` → `UNKNOWN_NEEDS_MORE_EVIDENCE`。信頼度: High for documentation role; Low for runtime applicability, because no runtime behavior exists for this item → High for documentation role; Low for runtime applicability, because no runtime behavior exists for this item。
- 今回の差分解釈: 公式all-apps冒頭からtarget専用ページへの参照。独立runtime statementではないため、機械的なソースdiff/gateを割り当てない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

- この項目は independent runtime behavior change ではなく、Android 16 behavior-change investigation 全体の triage / report classification / QA matrix 設計のための documentation cross-reference である。
- 顧客向け説明では、Android 16 OS update impact、targetSdkVersion 36 migration impact、両方を同時に行った場合の combined impact を必ず分離する。
- all-apps page の statement は、Android 16 上での OS-version-gated impact を示す starting point であり、targetSdkVersion gate が絶対に存在しないことの AOSP 証明ではない。各 concrete section で確認する。
- target-only page の statement は、targetSdkVersion 36 以上の migration impact を示す starting point であり、Android 15 上でも同じかどうかは各 concrete section で確認する。

- 主分類: `UNKNOWN_NEEDS_MORE_EVIDENCE`
- 信頼度: High for documentation role; Low for runtime applicability, because no runtime behavior exists for this item

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 信頼度の高評価は文書の参照導線としての位置づけに対するもので、個々の実行時適用条件を保証するものではない。当初調査で指定アンカーは確認できず、最寄りの公式ページ間リンクを対象としている。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `UNKNOWN_NEEDS_MORE_EVIDENCE`

分類注記（Classification note）:
- この項目は documentation cross-reference であり、独立した Android runtime behavior change ではない。
- `android16/behavior-changes/APPLICABILITY_CLASSIFICATION.md` には `DOCUMENTATION_REFERENCE_ONLY` / `OVERVIEW_ONLY` に相当する正式ラベルがないため、許可済みラベルとして `UNKNOWN_NEEDS_MORE_EVIDENCE` を使用する。
- ただし「runtime 挙動が未知」という意味ではなく、「分類ラベル体系に documentation-only を表す正式ラベルがない」という意味である。
- concrete behavior change の分類は、各 child section の report で `OS_UPDATE_ALL_APPS` / `TARGET_SDK_36` / `TARGET_SDK_36_CONDITIONAL` などを個別に判定する。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| この cross-reference 自体が runtime behavior change か | No | 公式 all-apps 冒頭の target-only ページへの導線であり、具体的な API / service / framework 実装に対応しない。 |
| all-apps ページの挙動は targetSdkVersion に依存しないか | Officially Yes | 公式 all-apps ページは、Android 16 上で実行される全アプリに適用される変更であり targetSdkVersion に関係しないと説明している。 |
| target-only ページの挙動は targetSdkVersion 36 以上に限定されるか | Officially Yes | 公式 target-only ページは、Android 16 以上を target するアプリにのみ適用される変更と説明している。 |
| `#targeting-16` anchor は現行 HTML 上で確認できたか | No / nearest content found | `targeting-16` 文字列は現行 all-apps HTML では見つからない。最寄りの公式内容は冒頭の target-only page link。 |
| AOSP implementation evidence は必要か | Not for this cross-reference | cross-reference 自体には実装がない。API 36 の定義として `Build.VERSION_CODES.BAKLAVA = 36` を確認した。 |
| report placement の意味 | Overview under all/ | 依頼に従い `android16/behavior-changes/all/overview/` に置くが、これは runtime all-apps behavior ではなく overview / navigation guidance。 |

<a id="適用条件applicability"></a>

#### 適用条件

##### Android 16 / targetSdkVersion 35

- all-apps behavior changes: 公式分類上は適用対象。
- target-only behavior changes: 原則適用対象外。ただし child section の AOSP evidence で別条件があれば個別に扱う。
- この cross-reference: runtime impact なし。QA / report review guidance として有効。

##### Android 16 / targetSdkVersion 36

- all-apps behavior changes: 適用対象。
- target-only behavior changes: 適用対象。
- この cross-reference: runtime impact なし。両ページを review すべきという調査導線。

##### Android 15 / targetSdkVersion 36

- Android 16 all-apps behavior changes: 原則 Android 16 runtime ではないため適用対象外。
- Android 16 target-only behavior changes: child section によっては Android 15 上でも targetSdkVersion 36 により影響する可能性があるため個別確認。
- この cross-reference: runtime impact なし。migration planning guidance として有効。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

| シナリオ | 期待挙動 / 調査結論 |
| --- | --- |
| Documentation cross-reference only | independent runtime change なし。 |
| Android 16 / targetSdkVersion 35 / all-apps behavior changes | 公式分類上、Android 16 runtime により適用対象。 |
| Android 16 / targetSdkVersion 36 / all-apps behavior changes | 公式分類上、targetSdkVersion 35 と同様に適用対象。 |
| Android 16 / targetSdkVersion 35 / target-only behavior changes | 原則対象外。 |
| Android 16 / targetSdkVersion 36 / target-only behavior changes | 公式分類上、適用対象。 |
| Android 15 / targetSdkVersion 35 / Android 16 all-apps behavior changes | 原則対象外。Android 16 runtime が必要。 |
| Android 15 / targetSdkVersion 36 / Android 16 target-only behavior changes | child section ごとに確認。targetSdkVersion gate のみなら影響し得る。 |
| Android 16 OS update only / targetSdkVersion unchanged at 35 | all-apps changes を重点確認。target-only changes は原則対象外。 |
| targetSdkVersion 36 migration only / Android 15 runtime | target-only changes のうち Android 15 runtime でも成立するものを確認。 |
| Android 16 OS update plus targetSdkVersion 36 migration | all-apps + target-only の両方を確認。 |
| all-apps page section / OS-version-gated behavior | `all/` 配下に report。AOSP で target gate の有無を確認。 |
| target-only page section / targetSdkVersion-gated behavior | `target/` 配下に report。AOSP で targetSdkVersion gate を確認。 |
| behavior change with compat framework Change ID | Change ID / default state / override 可否を child report で確認。 |
| behavior change without compat framework Change ID | code path / API surface / docs による分類根拠を child report に記録。 |
| official documentation says all apps / AOSP shows no target gate | `OS_UPDATE_ALL_APPS` 候補。 |
| official documentation says target-only / AOSP shows targetSdkVersion gate | `TARGET_SDK_36` または `TARGET_SDK_36_CONDITIONAL` 候補。 |
| official documentation / AOSP evidence mismatch | mismatch を report に明記し confidence を下げる。 |
| report output under `android16/behavior-changes/all/` | all-apps page または依頼上 all-apps scope。OS update impact として扱うが child evidence で確認。 |
| report output under `android16/behavior-changes/target/` | target-only page scope。targetSdkVersion migration impact として扱うが child evidence で確認。 |

<a id="影響対象affected-app--team-categories"></a>

#### 影響対象

- Android 16 OS アップデートのみを受けるアプリ
- targetSdkVersion 35 のまま Android 16 上で動作するアプリ
- targetSdkVersion 36 へ移行するアプリ
- Android 15 上で targetSdkVersion 36 へ移行するアプリ
- Android 16 OS アップデートと targetSdkVersion 36 移行を同時に行うアプリ
- Android 16 all-apps behavior changes だけを確認しているアプリ
- Android 16 target-only behavior changes だけを確認しているアプリ
- OS-update impact と targetSdkVersion migration impact を顧客説明で分ける必要があるアプリ / チーム
- QA matrix / release readiness / customer communication を分類別に整理する必要があるチーム

### 対応と検証

<a id="テスト観点test-viewpoints"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 36
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較
- all-apps page の各 concrete behavior change
- target-only page の各 concrete behavior change
- OS update only scenario
- targetSdkVersion update only scenario
- OS update plus targetSdkVersion update scenario
- compat framework flags enabled / disabled where available
- app manifest targetSdkVersion verification
- runtime `Build.VERSION.SDK_INT` verification
- compileSdkVersion と targetSdkVersion の区別
- report / summary が all-apps と target-only を混同していないこと
- customer-facing explanation が OS update impact と targetSdkVersion migration impact を分離していること

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="all-apps-page"></a>

##### 全アプリ向けのページ

公式 all-apps page は、Android 16 platform には app に影響する可能性のある behavior changes があり、それらは Android 16 上で実行される全アプリに targetSdkVersion に関係なく適用される、と説明している。また、Android 16 を target するアプリだけに影響する behavior changes も確認するよう促している。

<a id="target-only-page"></a>

##### 対象SDKを更新するアプリ向けのページ

公式 target-only page は、Android 16 には app に影響する可能性のある behavior changes があり、それらは Android 16 以上を target するアプリにのみ適用される、と説明している。また、targetSdkVersion に関係なく Android 16 上の全アプリに影響する behavior changes も確認するよう促している。

<a id="anchor-validation"></a>

##### 公式セクションの確認

- Requested URL: `https://developer.android.com/about/versions/16/behavior-changes-all#targeting-16`
- 現行 HTML で `targeting-16` 文字列は確認できなかった。
- 公式ページ上の最寄り content は、all-apps page 冒頭の “behavior changes that only affect apps targeting Android 16” link であり、リンク先は `behavior-changes-16` page。
- したがって、この report では `#targeting-16` を concrete section anchor ではなく、all-apps page 冒頭の target-only page cross-reference を指す依頼上の識別子として扱う。

<a id="documentation-drift"></a>

##### 公式本文との差分

- 依頼文の all-apps page statements と target-only page statements は、現行公式本文と実質一致する。
- 差分は、requested anchor `#targeting-16` が現行 HTML で検出できなかった点。

<a id="facts"></a>

#### 事実

- all-apps page は、Android 16 上で実行される全アプリに targetSdkVersion に関係なく適用される behavior changes を扱う。
- target-only page は、Android 16 / API level 36 以上を target するアプリにのみ適用される behavior changes を扱う。
- all-apps page と target-only page は相互に参照し、開発者に両方を確認するよう促している。
- この cross-reference 自体は documentation navigation / overview guidance であり、AOSP の service / framework code path に対応する runtime behavior change ではない。
- `frameworks-base/core/java/android/os/Build.java` では `Build.VERSION_CODES.BAKLAVA = 36` が定義されている。
- `Build.VERSION.SDK_INT` は実行中 device の major SDK version を表す runtime value として定義されている。
- `frameworks-base` checkout は clean で、依頼 tag の存在を確認済み。

<a id="observations"></a>

#### 観察

- この項目を `OS_UPDATE_ALL_APPS` と分類すると、documentation cross-reference 自体が Android 16 OS 上で runtime behavior を変えるように誤読される可能性がある。
- この項目を `TARGET_SDK_36` と分類すると、all-apps page 全体まで targetSdkVersion-gated と誤読される可能性がある。
- 既存 repo には `android16/behavior-changes/all/` と `android16/behavior-changes/target/` の両方があり、report placement は公式ページ分類と顧客説明の分離に重要である。
- concrete behavior-change section では、公式ページ分類だけでなく AOSP gate evidence / compat Change ID / targetSdkVersion gate の有無を個別に確認する必要がある。
- targetSdkVersion 36 migration と Android 16 OS update は同時に行われることが多いが、影響分析では分離しないと QA 範囲と顧客説明が混ざる。

<a id="hypotheses"></a>

#### 仮説

- 今後 repository の classification labels に `DOCUMENTATION_REFERENCE_ONLY` または `OVERVIEW_ONLY` が追加されれば、この項目はそれに再分類するのが最も正確である。
- `#targeting-16` anchor は過去の generated anchor / navigation link / prompt-side identifier だった可能性がある。現行公式 HTML では、リンク先 `behavior-changes-16` page への cross-reference として扱うのが妥当である。
- target-only page 内の concrete behavior changes には、Android 15 device 上でも targetSdkVersion 36 にした場合に影響がある項目と、Android 16 runtime が必要な項目が混在し得る。各 child report で個別に matrix を作る必要がある。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `frameworks-base/core/java/android/os/Build.java`
- `frameworks-base/core/api/current.txt`（cross-reference 自体に対応する API diff なし）

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15の基準動作 | Android 16の調査対象動作 | relevance |
| --- | --- | --- | --- |
| `Build.VERSION_CODES.BAKLAVA` | Android 15 では Android 16 API level の runtime target ではない。 | `BAKLAVA = 36` として定義。 | targetSdkVersion 36 / API level 36 を説明する基礎定義。 |
| `Build.VERSION.SDK_INT` | 実行中 platform の major SDK version を示す。 | 同様。 | Android 16 runtime かどうかを app / test が判定する基礎。 |
| documentation cross-reference | N/A | N/A | AOSP implementation path は存在しない。 |

<a id="diff-interpretation"></a>

##### 差分解釈

| 確認項目 | 解釈 | 信頼度 |
| --- | --- | --- |
| cross-reference 自体の API / service 実装 | なし。documentation overview / navigation guidance。 | High |
| `BAKLAVA = 36` | Android 16 / API level 36 の定義として存在。 | High |
| targetSdkVersion gate | この item 自体には gate なし。concrete child changes で個別確認。 | High |
| compat framework Change ID | この item 自体にはなし。concrete child changes で個別確認。 | High |
| CTS / unit test | この item 自体にはなし。concrete child behavior change の test を参照する。 | High |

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
- https://developer.android.com/about/versions/16/behavior-changes-all#targeting-16

Page:
- Behavior changes: all apps

Linked target page:
- https://developer.android.com/about/versions/16/behavior-changes-16

カテゴリ:
- Overview / Cross-reference

セクション:
- Apps targeting Android 16 cross-reference

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-06

<a id="信頼度confidence"></a>

##### 信頼度

- High for documentation role
- Low for runtime applicability, because no runtime behavior exists for this item

理由:
- 公式 all-apps page と target-only page の冒頭文言を再確認した。
- 現行 all-apps HTML では requested anchor `#targeting-16` に対応する heading / id は確認できなかった。
- AOSP では Android 16 / API 36 の定義として `Build.VERSION_CODES.BAKLAVA = 36` と `Build.VERSION.SDK_INT` を確認したが、この cross-reference 自体に対応する実装 entry point は存在しない。

### 所有者の判断

<a id="human-decision-placeholder"></a>


最終優先度:
- TBD by human

最終 severity（Final Severity）:
- TBD by human

顧客説明優先度:
- TBD by human

分類ラベル追加要否（Need repository classification label update）:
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

[関連要約](../../../summaries/all/overview/apps-targeting-android-16-cross-reference-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 documentation cross-reference

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

公式文書:
- https://developer.android.com/about/versions/16/behavior-changes-all#targeting-16
- https://developer.android.com/about/versions/16/behavior-changes-16

カテゴリ:
- Overview / Cross-reference

<a id="anchor--documentation-note"></a>

#### 公式セクションに関する注意

- requested anchor: `#targeting-16`
- 現行 all-apps HTML では `targeting-16` 文字列は確認できなかった。
- 最寄りの公式内容は、all-apps page 冒頭の target-only page への cross-link。

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

事実:
- all-apps page は Android 16 runtime 上の全アプリ向け変更を扱う。
- target-only page は Android 16 / API 36 以上を target するアプリ向け変更を扱う。
- cross-reference 自体には AOSP implementation path がない。

観察:
- `OS_UPDATE_ALL_APPS` と分類すると documentation-only item を runtime change と誤読しやすい。
- `TARGET_SDK_36` と分類すると all-apps page 全体まで target-gated と誤読しやすい。

仮説:
- repository に `DOCUMENTATION_REFERENCE_ONLY` label が追加されれば、この item は再分類すべき。

調査上の結論:
- この item は investigation / triage / QA matrix の導線であり、child behavior-change section ごとに AOSP evidence を取る必要がある。

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 結論 |
| --- | --- |
| Documentation cross-reference only | runtime impact なし |
| Android 16 / targetSdkVersion 35 / all-apps changes | 対象 |
| Android 16 / targetSdkVersion 36 / all-apps changes | 対象 |
| Android 16 / targetSdkVersion 35 / target-only changes | 原則対象外 |
| Android 16 / targetSdkVersion 36 / target-only changes | 対象 |
| Android 15 / targetSdkVersion 36 | target-only child section ごとに確認 |
| Android 16 OS update only | all-apps changes を重点確認 |
| targetSdkVersion 36 migration only | target-only changes を重点確認 |
| OS update plus target migration | all-apps + target-only の両方を確認 |

<a id="テスト観点test-viewpoints-1"></a>

#### 検証観点

- Android 15 / targetSdkVersion 35
- Android 16 / targetSdkVersion 35
- Android 16 / targetSdkVersion 36
- Android 15 / targetSdkVersion 36
- runtime `Build.VERSION.SDK_INT`
- manifest targetSdkVersion
- compileSdkVersion と targetSdkVersion の区別
- all-apps report と target-only report の分類混同がないこと
- customer-facing explanation が OS update impact と targetSdkVersion migration impact を分けていること

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](apps-targeting-android-16-cross-reference.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
