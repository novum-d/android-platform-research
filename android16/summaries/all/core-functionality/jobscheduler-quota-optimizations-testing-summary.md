<a id="jobscheduler-quota-optimizations---testing-1ページ要約"></a>

<a id="jobschedulerの割当量の最適化---testing-1ページ要約"></a>

# JobSchedulerの割当量の最適化 - テスト 1ページ要約

## 結論

Android 16 では、top state 中に開始して invisible 後も続く job と、foreground service と同時実行される job が default で runtime quota に従う。Testing セクションは、この default Android 16 挙動を testing override で無効化し、旧挙動に近い状態と比較するための手順を説明している。

`adb shell am set-standby-bucket` / `adb shell am get-standby-bucket` は standby bucket による quota 差を作って確認するための diagnostic / setup command。stop reason と pending reason history と組み合わせて、job が停止したのか、開始待ちなのかを切り分ける。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: High

## 必要な対応

- top状態で開始して非表示後も続くジョブと、フォアグラウンドサービス併用ジョブを抽出し、割当量・停止理由・実行待ち理由を比較する。

個別の対応候補は[主レポート](../../../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations-testing.md#対応と検証)を参照する。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- OS アップデート / 全アプリ: Yes。Android 16 上で JobScheduler quota 管理対象 work を使うアプリに targetSdkVersion と無関係に影響し得る。
- targetSdkVersion 36 以上: No。AOSP `QuotaController` に targetSdkVersion 36 gate は見つからない。
- Testing override: あり。`am compat enable` で package 単位の override を設定できる。
- Compat Change ID:
  - `OVERRIDE_QUOTA_ENFORCEMENT_TO_TOP_STARTED_JOBS` = `374323858`
  - `OVERRIDE_QUOTA_ENFORCEMENT_TO_FGS_JOBS` = `341201311`
- Compat既定状態: どちらも `@Disabled` / `@Overridable`。
- 重要: `am compat enable` はこの 2 項目では enforcement を有効化するのではなく、Android 16 default enforcement を無効化して比較するために使う。

<a id="影響対象who-is-affected"></a>

### 影響対象

- JobScheduler を直接使うアプリ。
- WorkManager を使うアプリ。
- DownloadManager を使うアプリ。
- expedited jobs を使うアプリ。
- foreground service と job を併用するアプリ。
- app visible 中に job を開始し、invisible 後も継続するアプリ。
- active standby bucket なら quota 制限を受けない前提のアプリ。
- long-running upload / download / sync を ordinary job で実装しているアプリ。
- user-visible data transfer を user-initiated data transfer job へ移行すべきアプリ。
- stop reason / pending reason をログ化していないアプリ。
- Android 16 quota behavior を compat override で比較検証する必要があるアプリ。

## 検証と未確認

- WorkManagerの停止理由APIとDownloadManagerの詳細動作は、ライブラリの版やJobSchedulerの利用経路に依存する。Android 15製品ビルドの既定フラグ状態は、タグ上の準備コードだけでは確定できない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations-testing.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations-testing.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations-testing.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。
