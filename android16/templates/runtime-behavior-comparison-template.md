<a id="behavior-change--api---実行挙動比較runtime-behavior-comparison"></a>

# [Behavior Change / API] - 実行挙動比較

<a id="位置づけscope"></a>

## 位置づけ

このファイルは、同じ入力条件に対する複数 API / 実装方式の実行順序、実行時刻、callback 選択、fallback を比較する companion document である。
Behavior Change の根拠、適用条件、classification、confidence、Human Decision は primary report / one-page summary を正とする。

Primary report:
- `<relative path>`

One-page summary:
- `<relative path>`

Implementation examples:
- `<relative path>`

<a id="対象target"></a>

## 対象

Android Behavior Change / API:
- 文書: `<URL>`
- セクション: `<Section Name>`

適用条件の要点:
- OS アップデート / 全アプリ:
- targetSdkVersion:
- その他の必須条件:

<a id="使い方how-to-use"></a>

## 使い方

- 比較対象には同じ入力、初期状態、clock、thread / lifecycle 条件を与える。
- conceptual timeline、API 仕様から導く expected behavior、実機で観測した observed behavior を分ける。
- 「処理される / されない」だけでなく、入口、選択順、開始、終了、次回予定、fallback を記録する。
- production code と挙動確認用の `sleep` / fake clock / event recorder を混同しない。
- API の優劣を一律に決めず、要件との対応関係を Human Decision の入力として示す。

<a id="比較契約comparison-contract"></a>

## 比較契約

| 条件 | 値 |
| --- | --- |
| Initial state | `<state>` |
| Input / event | `<input>` |
| Initial delay | `<duration / N/A>` |
| Period / delay | `<duration / N/A>` |
| Task duration | `<duration / N/A>` |
| Pause / freeze interval | `<interval / N/A>` |
| Thread / callback owner | `<owner>` |
| Android version | `<version>` |
| targetSdkVersion | `<version>` |
| Compat / manifest state | `<state>` |
| Clock | `<elapsed / wall clock / N/A>` |

比較を変える条件:
- `<condition>`

比較から除外する条件:
- `<excluded condition and reason>`

<a id="比較対象comparison-targets"></a>

## 比較対象


### A

- ID: A
- API / implementation: `<API A>`
- 調査の起点: `<entry>`
- Selection / scheduling semantics: `<semantics>`
- 代替経路: `<fallback>`


### B

- ID: B
- API / implementation: `<API B>`
- 調査の起点: `<entry>`
- Selection / scheduling semantics: `<semantics>`
- 代替経路: `<fallback>`


### C

- ID: C
- API / implementation: `<API C>`
- 調査の起点: `<entry>`
- Selection / scheduling semantics: `<semantics>`
- 代替経路: `<fallback>`


<a id="早見比較at-a-glance"></a>

## 早見比較

| 比較項目 | A | B | C |
| --- | --- | --- | --- |
| 基準時刻 / event source | `<value>` | `<value>` | `<value>` |
| 最初に選ばれる処理 | `<value>` | `<value>` | `<value>` |
| 遅延 / unhandled 時 | `<value>` | `<value>` | `<value>` |
| 次回 / fallback | `<value>` | `<value>` | `<value>` |
| lifecycle / cancel | `<value>` | `<value>` | `<value>` |
| 主なリスク | `<value>` | `<value>` | `<value>` |

<a id="用語terminology"></a>

## 用語

- Planned / selected: `<definition>`
- Actual start / invoked: `<definition>`
- Actual end / consumed: `<definition>`
- Next / fallback: `<definition>`
- Missed / unhandled: `<definition>`

<a id="共通の観測コードcommon-instrumentation"></a>

## 共通の観測コード

目的:
- 比較対象ごとに同じ event format を記録する。

```kotlin
data class RuntimeEvent(
    val implementation: String,
    val invocation: Int,
    val event: String,
    val elapsedMillis: Long,
    val state: String,
)
```

記録する event:
- `input`
- `selected` / `scheduled`
- `start` / `invoked`
- `end` / `consumed`
- `next` / `fallback`
- `cancelled` / `exception`

注意点:
- 実時間を使う manual test と fake clock を使う unit test を分ける。
- `Thread.sleep` を使う場合は挙動確認専用であることを明記する。

<a id="scenario-1-通常状態normal-path"></a>

## Scenario 1: 通常状態

### 条件

- `<condition>`

<a id="expected-timeline--flow"></a>

### 期待される時系列・処理の流れ

```text
<timeline or event flow>
```

### 実行記録


#### 1

- Invocation: 1
- Planned / input: `<value>`
- Actual start / invoked: `<value>`
- Actual end / consumed: `<value>`
- Next / fallback: `<value>`


### 解釈

- `<what is equal>`
- `<what differs>`

<a id="scenario-2-遅延--callback-競合delayed-or-competing-path"></a>

## Scenario 2: 遅延 / callback 競合

### 条件

- `<condition>`

<a id="expected-timeline--flow-1"></a>

### 期待される時系列・処理の流れ

```text
<timeline or event flow>
```

### 比較


#### A

- Implementation: A
- 実行 / callback 順: `<order>`
- 回数: `<count>`
- Next / fallback: `<value>`
- 結果: `<result>`


#### B

- Implementation: B
- 実行 / callback 順: `<order>`
- 回数: `<count>`
- Next / fallback: `<value>`
- 結果: `<result>`


## Scenario 3: 長時間処理 / handler が処理しない場合

### 条件

- `<condition>`

<a id="expected-timeline--flow-2"></a>

### 期待される時系列・処理の流れ

```text
<timeline or event flow>
```

確認すること:
- 重複または再帰が発生するか。
- 後続処理 / fallback に到達するか。
- 終了後の next state が一致するか。

## Scenario 4: 例外 / cancel / lifecycle 終了

確認すること:
- 例外後も次回処理が継続するか。
- cancel / owner destruction 後に callback や task が残らないか。
- fallback や process recreation で処理が重複しないか。

## Android バージョン / 設定比較

| OS | targetSdkVersion | Compat / manifest | 期待挙動 | 補足 |
| --- | ---: | --- | --- | --- |
| `<OS>` | `<target>` | `<state>` | `<behavior>` | `<notes>` |

<a id="expected--observed"></a>

## 期待結果と観測結果


### Normal

- 条件: Normal
- 期待結果: `<expected>`
- 観測結果: `<observed / 未実施>`
- 結果: Pass / Fail / 未実施
- 根拠: `<log / test>`


### Delayed / competing

- 条件: Delayed / competing
- 期待結果: `<expected>`
- 観測結果: `<observed / 未実施>`
- 結果: Pass / Fail / 未実施
- 根拠: `<log / test>`


### Long / unhandled

- 条件: Long / unhandled
- 期待結果: `<expected>`
- 観測結果: `<observed / 未実施>`
- 結果: Pass / Fail / 未実施
- 根拠: `<log / test>`


<a id="実装選択マップimplementation-decision-input"></a>

## 実装選択マップ

| 要件 | 実装候補 | 理由 | 追加確認 |
| --- | --- | --- | --- |
| `<requirement>` | `<implementation>` | `<reason>` | `<verification>` |

この表は最終優先度や採用 API を決定しない。最終判断は Human Decision とする。

<a id="テスト仕様verification-specification"></a>

## テスト仕様

- Given: `<initial state>`
- When: `<input / event>`
- Then: `<expected order / count / state>`
- And: `<fallback / next state>`

必要なテスト層:
- Unit / fake clock:
- JVM / Robolectric:
- Instrumentation:
- Manual / device:

<a id="fact--evidence--confidence"></a>

## 事実・根拠・信頼度

| 事実 | 根拠 | 信頼度 |
| --- | --- | --- |
| `<fact>` | `<official doc / source / test>` | High / Medium / Low |

<a id="references"></a>

## 参照資料

<a id="entry-point"></a>

### 調査の起点

- `<Behavior Change URL>`

<a id="official-documentation"></a>

### 公式文書

- `<API / migration guide URL>`

<a id="source-code"></a>

### ソースコード

- `<AOSP / library source URL>`

<a id="validation"></a>

### 検証資料

- `<test / log / sample project>`
