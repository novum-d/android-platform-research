<a id="fully-deprecating-jobinfosetimportantwhileforeground-1ページ要約"></a>

# JobInfo#setImportantWhileForegroundの全面的な非推奨化 1ページ要約

## 結論

Android 16 では、`JobInfo.Builder#setImportantWhileForeground(true)` を呼んでも job は important-while-foreground として扱われない。builder は warning log を出して `return this` するだけで、`FLAG_IMPORTANT_WHILE_FOREGROUND` や priority を変更しない。

`JobInfo#isImportantWhileForeground()` も Android 16 では常に `false` を返す。

これはtargetSdkVersion 36化の影響ではなく、Android 16 all appsのOS behavior change。Android 12からのdeprecationと、Android 16で呼び出しても動作が変わらなくなるruntime behavior changeを分けて説明する。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: High

## 必要な対応

- setImportantWhileForeground()・isImportantWhileForeground()の利用を検索し、この指定による優先扱いに依存する処理を確認する。

個別の対応候補は[主レポート](../../../behavior-changes/all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground.md#対応と検証)を参照する。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- OS アップデート / 全アプリ: Yes。Android 16 上で `JobInfo.Builder#setImportantWhileForeground()` / `JobInfo#isImportantWhileForeground()` を使うアプリに targetSdkVersion と無関係に影響し得る。
- targetSdkVersion 36 以上: No。AOSP の該当実装に targetSdkVersion 36 gate は見つからない。
- 必須条件: deprecated API を使い、important-while-foreground による priority / quota / doze relaxation / thermal restriction 例外を期待していること。
- Public compat Change ID: 見つからない。
- AOSP aconfig flag:
  - `android.app.job.ignore_important_while_foreground`
  - bug: `374175032`
  - Android 15 では条件分岐に使われていたが、Android 16 の public API 実装は unconditional no-op / false。

<a id="影響対象who-is-affected"></a>

### 影響対象

- `JobScheduler` を直接使うアプリ。
- `JobInfo.Builder#setImportantWhileForeground(true)` を呼ぶアプリ。
- `JobInfo#isImportantWhileForeground()` の戻り値に依存するアプリ。
- foreground 中の job を重要扱いにする前提のアプリ。
- temporary background restriction exemption 中の job behavior に依存するアプリ。
- priority / quota / timing を important-while-foreground に依存しているアプリ。
- legacy JobScheduler code を持つアプリ。
- SDK / library が `setImportantWhileForeground(true)` を内部で呼ぶアプリ。
- expedited jobs / user-initiated data transfer jobs / foreground services へ移行すべきアプリ。

## 検証と未確認

- 当初調査では、WorkManager内部の呼出し有無は依存バージョン別の追加確認、Android 15製品ビルドのフラグ状態は端末依存としている。保存済みジョブに旧フラグが残る場合の挙動も、実機確認候補として記録されている。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。
