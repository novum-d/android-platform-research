# アプリのメモリ制限：要約

## 結論

Android 17では一部の対応端末で、targetSdkVersionに関係なくアプリのメモリ使用量が制限される。17.0/QPR1の終了診断はREASON_OTHERとMemoryLimiter:AnonSwapを用い、公式のQPR2/API37.2向けREASON_MEMORY_LIMITERと分ける。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High

## 必要な対応

- 終了診断では公式の17.0/QPR1とQPR2/API37.2の説明を区別する。r2にもflagで理由を選ぶ分岐があるため、実際のreason値とdescriptionを両方保存して判定する。
- 端末別の適用有無・メモリ上限と復帰挙動を測定する。
- manual limitの例は30MB/1GBなど単位を明示し、無suffix値やRAM比%の説明を使わない。端末側helpで受理形式を確認する。

## 対象条件

- 端末RAM、構成ファイル、MemoryLimiter feature設定・除外対象・プロセス状態で決まる。
- r2のCONFIG_PATHは/system/etc/memory-limiter-config.xml。memoryLimiterLimitStack()によるsupport overrideもある。

MemoryLimiter.isMemoryLimiterSupported()/Injector.killProcess()。OS・構成・flag条件で、target37専用gateなし。

## 検証と未確認

- OEM構成・flagの出荷状態、実機でのlimit/終了理由/再起動は未検証。
- 公式の無suffix30=30MBとr2 sourceの30bytesは不一致。端末module/OEM実装との差を実機未確認のまま統一しない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/core-functionality/app-memory-limits.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [App memory limits](https://developer.android.com/about/versions/17/behavior-changes-all#app-memory-limits)
- 主レポート: [アプリのメモリ制限](../../../behavior-changes/all/core-functionality/app-memory-limits.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。CONFIG_PATHが/vendor/etcから/system/etcへ移動。PID/UID管理、manual test command、bucket割当等が変更。Injector.killProcessはmemoryLimiterAppExitinfo flagによりREASON_MEMORY_LIMITER/REASON_OTHERを選択する。r2に将来向け分岐は存在するが、タグ存在だけで端末の既定有効化や公開API37.2を主張しない。 manual commandはPID/UID指定とSIZE bytes/MB/GB形式、none解除、<20のMB互換へ変更。公式無suffixMB説明と相違。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
