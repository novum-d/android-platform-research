<a id="ignore-orientation-resizability-and-aspect-ratio-restrictions---1ページ要約one-page-summary"></a>

# Ignore orientation, resizability, and aspect ratio restrictions - 1ページ要約

## 結論

Android 16 では、targetSdkVersion 36 以上のアプリが large screen（`sw >= 600dp`）で実行される場合、orientation、resizability、aspect ratio の制約が既定で無視される。アプリは user preferred orientation や manifest aspect ratio に関係なく display window 全体を使う。

ここで公式文書の「full-screen and multi-window modes」は、両方を同時に満たすという意味ではなく、full-screen と multi-window のどちらでも制約が無視されるという意味である。desktop windowing は multi-window の一形態として対象に含まれる。`sw >= 600dp` は表示先ディスプレイの条件であり、現在のアプリウィンドウ幅や端末の向きだけでは変わらない。

Pixel Tablet を単純化して、portrait を `800dp x 1280dp`、landscape を `1280dp x 800dp` とする概念例では、どちらも短い側は 800dp のため表示先ディスプレイは `sw800dp` となる。split screen で現在のアプリウィンドウ幅が 500dp になっても、Android 16 の platform 判定は表示先ディスプレイの 800dp を基準とするため、本 Behavior Change の `sw600dp` 条件を満たしたままである。一方、アプリの layout は現在利用できる 500dp 幅を基準に狭い幅向け UI へ適応する。foldable の外側 / 内側 display 切り替えや外部 display への移動など、表示先ディスプレイ自体が変わる場合は `sw` を再評価する。

この変更は Android 16 への OS アップデートだけの影響ではなく、Android 16 端末上で targetSdkVersion 36 化した場合の large screen behavior change として扱う。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

## 必要な対応

- 必須対応: targetSdkVersion 36化するアプリで、large screen上の固定方向 / サイズ変更不可 / aspect ratio / pillarboxingの前提がある場合。
- 対応候補: adaptive layout、state preservation、split screen、desktop windowing、foldable posture、visual regression の確認。
- 一時対応: Android 16 target では `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を activity または application に指定できるが、恒久対応として扱わない。
- 不要に近い: large screen でも既に responsive に動作し、orientation / aspect ratio / non-resizable 制約に依存していないアプリ。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- OS アップデート / 全アプリ（OS update / all apps）: No。Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下の全アプリに既定適用されるとは判断しない。
- targetSdkVersion 36 以上: Yes。`UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 が targetSdkVersion 36 以上で default enabled。
- その他の必須条件（Other required conditions）: Android 16 以上、display `sw >= 600dp`、game ではない、temporary opt-out なし、user aspect ratio setting exception なし。
- 表示状態: full-screen または multi-window のどちらでも対象。multi-window には split screen と desktop windowing が含まれる。
- `sw` の意味: `smallest width` の略。現在のアプリウィンドウ幅ではなく表示先ディスプレイの短い側に相当する `smallestScreenWidthDp`。通常の画面回転では長辺と短辺が入れ替わるだけなので基本的に変わらず、ウィンドウ幅が 600dp 未満になったことだけでも対象外にならない。
- Compat Change ID: `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415
- Compat既定状態: Android 16 / API level 36 以上を target するアプリで enabled。AOSP annotation は `@EnabledAfter(VANILLA_ICE_CREAM)`。
- 一時回避設定: `android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を application または activity property として指定。ただし公式文書と AOSP TODO は API 37 以降で使えなくなる予定を示す。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 要確認

理由:
- 影響は targetSdkVersion 36 化、Android 16、`sw >= 600dp`、非 game、opt-out なし、user exception なしが重なった場合に発生する。
- 固定方向、サイズ変更不可、min/max aspect ratio、pillarboxingを前提とするUIではvisual regressionが起きやすい。
- opt-out は一時的で、API 37 以降を見据えた adaptive layout 対応が必要。

<a id="影響対象who-is-affected"></a>

### 影響対象

- portrait / landscape 固定に依存するアプリ。
- `resizeableActivity=false` に依存するアプリ。
- `minAspectRatio` / `maxAspectRatio` に依存するアプリ。
- pillarboxing / compatibility mode に依存するアプリ。
- `setRequestedOrientation()` を runtime に呼ぶアプリ。
- `getRequestedOrientation()`の戻り値と、システムが実際に採用した画面の向きを混同しているアプリ。
- preferred orientation / user orientation 前提の UI を持つアプリ。
- fixed aspect ratio 前提の UI を持つアプリ。
- large screen / tablet / foldable / desktop windowing 対応が不十分なアプリ。
- Compose UI / View UI のどちらも対象。window bounds の問題なので UI toolkit だけでは回避できない。

## 検証と未確認

- 当初調査ではAndroid 15・targetSdkVersion 36の実機挙動をAndroid 16と同等とは確認していない。OEM設定・ユーザー設定と、API 37以降の適用除外無効化は別の確認範囲としている。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/device-form-factors/ignore-orientation-resizability-and-aspect-ratio-restrictions.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/device-form-factors/ignore-orientation-resizability-and-aspect-ratio-restrictions.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/device-form-factors/ignore-orientation-resizability-and-aspect-ratio-restrictions.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 未判断

判断（Decision）:
- 未判断

所有者のメモ:
- 最終優先度、severity、release readiness、顧客 communication priority は repository owner が判断する。
