<a id="behavior-change-title---faq"></a>

# [動作変更の名称] - FAQ

<a id="位置づけscope"></a>

## 位置づけ

このファイルは、Behavior Change の primary report を読む際に生じる用語・前提・処理経路・影響判定の疑問を補足する FAQ companion である。

根拠、適用条件、classification、confidence、Human Decision は primary report / one-page summary を正とする。この FAQ 自体で新しい Behavior Change や独立した適用分類を定義しない。

Primary report:
- `<relative path>`

One-page summary:
- `<relative path>`

Related app report / PM overview, if applicable:
- `<relative path>`

<a id="調査メタデータmetadata"></a>

## 調査メタデータ

- Androidバージョン: Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- Parent section: `<Behavior Change section>`
- FAQ scope: `<terms / architecture / runtime flow / testing / common misunderstanding>`
- Inherited applicability classification: `<label from primary report>`
- Inherited confidence: `<confidence from primary report>`

<a id="faq作成ルールauthoring-rules"></a>

## FAQ作成ルール

- FAQはprimary reportと別ファイルにする。
- primary reportには、FAQの要点を重複掲載せず、短い位置づけとFAQへのリンクを置く。
- 一つの質問を一つの見出しにする。
- 質問は読者が実際に迷う表現で書く。
- 回答は「短い回答」「説明」「本件との関係」「確認方法」の順を基本とする。
- Facts、Observations、Hypothesesを混ぜない。
- OS update impact と targetSdkVersion impact を混ぜない。
- FAQだけを読んで独立したBehavior Changeや別classificationがあるように見せない。
- app固有の影響予測を書く場合は、事実と未確認の予測を分け、該当app reportにも反映する。

## FAQ

<a id="q1-reader-question"></a>

### Q1. [読者の疑問]

短い回答:

`<one or two sentences>`

説明:

`<background and mechanics>`

本件との関係:

`<why the answer matters for this Behavior Change>`

確認方法:

`<source review / code search / device test / log signal>`

<a id="q2-reader-question"></a>

### Q2. [読者の疑問]

短い回答:

`<one or two sentences>`

説明:

`<background and mechanics>`

本件との関係:

`<why the answer matters for this Behavior Change>`

確認方法:

`<source review / code search / device test / log signal>`

<a id="用語早見表glossary"></a>

## 用語早見表

| 用語 | 説明 | Behavior Changeとの関係 |
| --- | --- | --- |
| `<term>` | `<plain-language definition>` | `<relevance>` |

<a id="適用条件の再確認applicability-reminder"></a>

## 適用条件の再確認

- OS update impact: `<inherits from primary report>`
- targetSdkVersion impact: `<inherits from primary report>`
- Additional conditions: `<device / API / permission / state>`
- FAQで未解決の条件: `<unknowns>`

この節ではprimary reportのclassificationを再判定せず、FAQ回答に必要な条件だけを短く再掲する。

<a id="facts--observations--hypotheses"></a>

## 事実・観察・仮説

<a id="facts"></a>

### 事実

- `<official documentation or source-backed fact>`

<a id="observations"></a>

### 観察

- `<project or device observation>`

<a id="hypotheses"></a>

### 仮説

- `<unverified interpretation and how to verify it>`

<a id="verification"></a>

## 検証

- Source review: `<files / symbols / official references>`
- Code search: `<commands / patterns>`
- Device matrix: `<OS / targetSdkVersion / device / app state>`
- Expected log / signal: `<log or observable behavior>`
- Pass / fail criteria: `<what counts as confirmed>`

<a id="references"></a>

## 参照資料

- `<Official Behavior Change URL>`
- `<API / kernel / AOSP reference>`
- `<Primary report>`
- `<One-page summary>`
