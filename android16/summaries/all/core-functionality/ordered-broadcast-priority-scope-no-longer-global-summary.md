<a id="ordered-broadcast-priority-scope-no-longer-global---1ページ要約one-page-summary"></a>

<a id="順序付きブロードキャストの優先度範囲-no-longer-global---1ページ要約"></a>

# 順序付きブロードキャストの優先度をプロセス内に限定 - 1ページ要約

## 結論

Android 16 では、broadcast receiver priority は global な順序制御ではなくなる。`android:priority` と `IntentFilter#setPriority()` は残るが、異なる process 間で delivery order を保証する用途には使えない。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium-High

## 必要な対応

- 必須対応: cross-process / cross-app の receiver priority ordering に依存する設計を棚卸しする。
- 対応候補: process 間協調は bound service、ContentProvider、明示的 IPC、WorkManager、app-internal queue などへ移行する。
- 対応候補: `SYSTEM_HIGH_PRIORITY` / `SYSTEM_LOW_PRIORITY` を app が使っていないか確認する。
- 不要: ordered broadcast を使わない、または同一 process 内の priority order だけに依存するアプリ。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- OS アップデート / 全アプリ（OS update / all apps）: Yes。Android 16 上で ordered broadcast / priority receiver を使うアプリに targetSdkVersion と無関係に影響し得る。
- targetSdkVersion 36 以上: No。AOSP `BroadcastRecord` / `BroadcastFilter` に targetSdkVersion 36 gate は見つからない。
- その他の必須条件（Other required conditions）: `android:priority`、`IntentFilter#setPriority()`、ordered broadcast、または broadcast receiver priority による process 間順序制御に依存すること。
- Compat Change ID:
  - `LIMIT_PRIORITY_SCOPE` = `371307720`
  - `RESTRICT_PRIORITY_VALUES` = `371309185`
- Compat既定状態: AOSP test では enabled として扱われる。公式 compat framework 一覧では確認できず、developer 向け toggle command も確認できない。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 影響あり / 要確認。
- 複数 process や複数 app 間で ordered broadcast priority により初期化順序、依存順序、result extras、abort を制御している場合に影響し得る。
- targetSdkVersion 36 化の影響ではなく、Android 16 へ OS アップデートした時の影響として説明する。

<a id="影響対象who-is-affected"></a>

### 影響対象

- ordered broadcast を送受信するアプリ。
- manifest receiver で `android:priority` を指定するアプリ。
- context-registered receiver で `IntentFilter#setPriority()` を使うアプリ。
- 複数 process に receiver を分けているアプリ。
- receiver priority で初期化順序 / 依存順序を制御しているアプリ。
- `abortBroadcast()` や ordered broadcast result extras の順序に依存するアプリ。
- SDK / library / plugin が receiver priority を設定するアプリ。

## 検証と未確認

- 当初調査では、Manifestに宣言したreceiverの優先度補正を、動的登録receiverと同じ処理として直接確認できていない。Change IDはAOSPで確認したが、公式一覧への掲載と一般的な切替手段は未確認としている。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/core-functionality/ordered-broadcast-priority-scope-no-longer-global.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/core-functionality/ordered-broadcast-priority-scope-no-longer-global.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/core-functionality/ordered-broadcast-priority-scope-no-longer-global.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。
