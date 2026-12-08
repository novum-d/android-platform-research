# 16 KBページサイズの互換モード 調査レポート：要約

## 結論

Android 16の16KB端末では、4KB向けnative libraryを持つ一部アプリに互換モードが用意され、targetSdkVersion 36化だけが適用条件ではない。manifestでのモード制御は確認したが、公式が説明するmanifestだけでの起動警告抑止はr4の実制御経路から直接裏付けられず、実機検証を要する。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- 必須対応: APK / AAB 内 native library の 16 KB alignment を確認する。
- 対応候補: third-party native SDK を 16 KB 対応版へ更新する。
- 対応候補: Android 16 SDK で compile し、必要に応じて `android:pageSizeCompat="enabled"` を一時 mitigation として使う。

## 対象条件

- Android16以降、16KBページ構成と4KB整列アプリの組合せ。 16KBページ構成・native alignment・appCompatOption16kb flag・package設定。確認経路にtarget36 gateはない。

16KBページ構成・native alignment・appCompatOption16kb flag・package設定。確認経路にtarget36 gateはない。

## 検証と未確認

- 公式文書のmanifest指定による警告抑止と、16r4のPackageSetting/getPageSizeCompatWarningMessage経路の対応を確定できていない。互換実行機構と警告抑止例外の信頼度を分ける。
- 公式とPageSizeMismatchDialogコメントはmanifest指定による警告抑止を説明するが、r4のScanPackageUtilsはmanifestとalignment flagsをORし、PackageSetting.getPageSizeCompatWarningMessageの明示抑止はsettings overrideのみ。PMS/AppWarningsにもmanifest専用抑止は見当たらず、コードの実条件と文書説明の整合は未確認。
- 当初調査はbionicへの呼出し元までの確認で、platform/bionic内部の詳細は公式説明と呼出し箇所を根拠としている。端末ごとの16 KB採用状況とSettings画面は個別確認が必要と記録されている。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/core-functionality/16-kb-page-size-compatibility-mode.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [16 KB page size compatibility mode](https://developer.android.com/about/versions/16/behavior-changes-all#16-kb-compatibility-mode)
- 主レポート: [16 KBページサイズの互換モード 調査レポート](../../../behavior-changes/all/core-functionality/16-kb-page-size-compatibility-mode.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件変更・診断情報追加。baselineにも準備実装があり、r4ではupdate時再評価、alignment結果、manifest disable時の抽出禁止が拡張される。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
