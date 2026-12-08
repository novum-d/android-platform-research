# テーマに合わせたアプリアイコンの自動生成：要約

## 結論

Android 16 QPR2以降・対応launcherでの変更。monochrome layerのないアプリにもシステムがテーマ付きアイコンを自動生成する。 生成controller連携の追加。r36→r4にMonoIconThemeFactory新規追加があり、systemui-libsの生成経路と接続する。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- 全 launcher icon resource を棚卸しし、`<adaptive-icon>` に `<monochrome>` layer があるか確認する。
- 複数 activity / activity-alias / dynamic icon を使う場合は、表示されるすべての icon resource を対象にする。
- Android Studio の themed app icon preview で基本形を確認する。

## 対象条件

- 公式開始条件はAndroid16 QPR2以降。対象launcherでテーマ付きアイコンを利用。 公式開始条件Android16 QPR2以降、launcherのtheme選択、forceMonochromeAppIconsとcontroller要求。target36 gateなし。

公式開始条件Android16 QPR2以降、launcherのtheme選択、forceMonochromeAppIconsとcontroller要求。target36 gateなし。

## 検証と未確認

- 比較先のAndroid 16 r4タグと公式説明の開始点であるQPR2は同一ではない。原調査ではQPR2製品版・Pixel Launcher・OEMランチャーの有効化状態と最終表示の追加確認が必要としている。
- 通常r4タグにコードが存在してもQPR2製品の既定配信状態/launcher見た目は確定しない。全OEM保証はしない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/user-experience-and-system-ui/automatic-themed-app-icons.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Automatic themed app icons](https://developer.android.com/about/versions/16/behavior-changes-all#themed-app-icons)
- 主レポート: [テーマに合わせたアプリアイコンの自動生成](../../../behavior-changes/all/user-experience-and-system-ui/automatic-themed-app-icons.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。生成controller連携の追加。r36→r4にMonoIconThemeFactory新規追加があり、systemui-libsの生成経路と接続する。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
