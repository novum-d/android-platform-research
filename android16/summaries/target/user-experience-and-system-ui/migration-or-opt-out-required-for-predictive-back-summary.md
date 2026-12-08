<a id="predictive-back-への移行または-opt-out-が必要---1ページ要約"></a>

<a id="予測型戻る-への移行または-opt-out-が必要---1ページ要約"></a>

# 予測型「戻る」への移行または適用除外が必要 - 1ページ要約

## 結論

Android 16 では、targetSdkVersion 36 以上のアプリで Predictive Back のシステムアニメーションが既定で有効になる。
この状態では、従来の `onBackPressed()` と `KEYCODE_BACK` の通知に依存せず、正式に対応している Back navigation API へ移行する必要がある。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: Medium

## 必要な対応

- 必須対応: Back 処理の実装箇所を棚卸しし、Android 16 / targetSdkVersion 36 で Back navigation を検証する。
- 対応候補: `OnBackInvokedCallback` または対応する AndroidX の Back navigation API へ移行する。
- 一時対応: 必要な Activity / application に限定して `android:enableOnBackInvokedCallback="false"` を指定する。
- 実装例: [Predictive Back の実装例](../../../behavior-changes/implementation-examples/migration-or-opt-out-required-for-predictive-back-implementation-examples.md)
- 実行挙動比較: [Dispatcher 経由あり・なし](../../../behavior-changes/target/user-experience-and-system-ui/migration-or-opt-out-required-for-predictive-back-runtime-behavior-comparison.md)

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- OS アップデート / 全アプリ: いいえ。targetSdkVersion 35 以下のアプリに、OS アップデートだけで適用される根拠は確認していない。
- targetSdkVersion 36 以上: はい。Android 16 の `ParsingPackageUtils` は、`targetSdk > VANILLA_ICE_CREAM` の場合に `enableOnBackInvokedCallback` を既定で `true` にする。
- その他の必須条件: Android 16 以上の端末上で動作し、従来の `onBackPressed` / `KEYCODE_BACK` の通知、または Back イベントの独自処理に依存している場合に、実質的な影響が出る。
- Compat Change ID: 見つからない
- Compat の既定状態: 公開されている compat framework changes ページに該当項目はない。manifest による opt-out と aconfig flag を確認した。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 影響あり

<a id="影響対象who-is-affected"></a>

### 影響対象

- `Activity.onBackPressed()` / `Dialog.onBackPressed()` に依存しているアプリ。
- `KEYCODE_BACK` を直接処理しているアプリ。
- 独自の Back 処理があり、`OnBackInvokedCallback` または対応する AndroidX API へ移行していないアプリ。
- `android:enableOnBackInvokedCallback="false"` を使わず、従来方式の Back 処理に依存している Activity。

## 検証と未確認

- 当初調査ではpredictive_back_stop_keycode_back_forwardingの製品版での既定状態を、ソース検索だけでは完全に追跡できていない。公式説明と確認済みのManifest既定値の根拠を、全製品ビルドの実測保証と区別する。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/user-experience-and-system-ui/migration-or-opt-out-required-for-predictive-back.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/user-experience-and-system-ui/migration-or-opt-out-required-for-predictive-back.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/user-experience-and-system-ui/migration-or-opt-out-required-for-predictive-back.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required
