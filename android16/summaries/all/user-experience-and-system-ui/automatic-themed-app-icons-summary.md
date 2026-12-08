<a id="automatic-themed-app-icons-summary"></a>

<a id="テーマに合わせたアプリアイコンの自動生成-summary"></a>

# テーマに合わせたアプリアイコンの自動生成 - 1ページ要約

## 結論

Android 16 QPR2 以降では、themed icons が有効な launcher / system UI 上で、アプリが自前の themed app icon、つまり adaptive icon の `monochrome` layer を提供していない場合でも、Android が app icon に自動で theme を適用する可能性がある。これは targetSdkVersion 36 化そのものの影響ではなく、Android 16 QPR2 以降の OS / launcher 表示挙動である。

主分類: `OS_UPDATE_ALL_APPS`

追加条件:

- Android 16 QPR2 以降。
- themed icons setting が有効。
- launcher が automatic themed icon generation を実装している。
- アプリが monochrome adaptive icon layer を提供していない。
- targetSdkVersion 35 / 36 で挙動差は確認できない。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

## 必要な対応

- monochromeレイヤーの有無を確認し、テーマアイコンを有効にしたAndroid 16 QPR2以降のランチャーで表示を確認する。

個別の対応候補は[主レポート](../../../behavior-changes/all/user-experience-and-system-ui/automatic-themed-app-icons.md#対応と検証)を参照する。

## 対象条件

対象条件は冒頭の結論と[主レポートの適用条件](../../../behavior-changes/all/user-experience-and-system-ui/automatic-themed-app-icons.md#対象条件と影響)を参照する。

## 検証と未確認

- 比較先のAndroid 16 r4タグと公式説明の開始点であるQPR2は同一ではない。原調査ではQPR2製品版・Pixel Launcher・OEMランチャーの有効化状態と最終表示の追加確認が必要としている。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/user-experience-and-system-ui/automatic-themed-app-icons.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/user-experience-and-system-ui/automatic-themed-app-icons.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/user-experience-and-system-ui/automatic-themed-app-icons.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 所有者の判断: 未判断
- 優先度: 未判断
- 深刻度: 未判断
- Release readiness impact: 未判断
- 顧客説明の優先度: 未判断
