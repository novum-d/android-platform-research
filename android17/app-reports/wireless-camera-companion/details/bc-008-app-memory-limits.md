<a id="bc-008-app-memory-limits"></a>

# BC-008: アプリのメモリ制限

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。 主レポートは`android-16.0.0_r4` → `android-17.0.0_r2`で再検証した。以下に記載した当初のアプリ調査タグ・調査日は保持し、今回はその条件訂正を反映した。

- メモリ制限の現行設定はsystem配置。終了理由のQPR別条件と手動サイズの単位差は主レポートを参照する。

## 結論と対応

- memory limit 到達時の process kill。

### 最初に確認する対応候補

- memory baseline、cache limit、bitmap lifecycle、transfer pipeline の見直し。

- 終了履歴は `REASON_MEMORY_LIMITER`（17）と、`REASON_OTHER` かつ `MemoryLimiter:AnonSwap` の従来記録を両方収集する。公式のQPR区分とr2のflag条件は主レポートを参照する。

- `am memory-limiter status` と manual limit で再現性を確認する。

この影響は既存調査の条件に基づく候補である。対象アプリの確認範囲と信頼度を以下で確認する。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High

<a id="アプリ影響app-impact"></a>

## アプリ影響

想定される影響:
- memory limit 到達時の process kill。

ユーザー影響:
- 転送中断、アプリ再起動、画像一覧のリロード。

開発者影響:
- memory baseline、cache limit、bitmap lifecycle、transfer pipeline の見直し。

対応候補:
- 終了履歴は `REASON_MEMORY_LIMITER`（17）と、`REASON_OTHER` かつ `MemoryLimiter:AnonSwap` の従来記録を両方収集する。公式のQPR区分とr2のflag条件は主レポートを参照する。
- `am memory-limiter status` と manual limit で再現性を確認する。
- 画像 / 動画転送の長時間テストを行う。

<a id="対象アプリとの関係relevance-to-target-app"></a>

## 対象アプリとの関係

関連するアプリ機能:
- 画像 / 動画一覧。
- サムネイル生成。
- RAW / high-resolution image transfer。
- 動画転送。
- キャッシュ。
- WebView。

関連する API / permission / component:
- `ApplicationExitInfo`
- `am memory-limiter`
- trigger-based profiling

アプリが該当する可能性:
- Conditional。対象 device で memory outlier がある場合に該当。

<a id="適用条件分類applicability-classification"></a>

## 適用条件分類

主分類:
- OS_UPDATE_ALL_APPS

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | Yes / Conditional | AOSP に targetSdkVersion gate は確認されず、device / system configuration 条件で有効。 |
| targetSdkVersion 37 以上が必要か | No | targetSdkVersion gate は確認されない。 |
| 追加の実行時条件があるか | Yes | 対象 device、system configuration、RAM、process state、memory usage。 |
| Compat Change ID が関係するか | No | compat framework ではなく feature flag / system configuration / DeviceConfig 依存。 |

必要な実行時条件:
- Androidバージョン: Android 17。
- targetSdkVersion: 条件なし。
- 端末・形態: memory limiter 対象 device。
- アプリ・プロセス状態の条件: memory usage が configured limit に到達。
- Mainline/module condition: system configuration / DeviceConfig / feature enabled。

Compat framework:
- Change ID: 確認されず。
- 変更名: N/A
- 既定状態: system configuration / feature flag / DeviceConfig に依存。
- テスト時の切替可否: `am memory-limiter` commands。

<a id="confidence"></a>

## 信頼度

信頼度:
- High

Confidence の根拠:
- AOSP MemoryLimiter 本体と shell command を確認済み。

不足している根拠:
- 対象 device での system configuration。
- 対象アプリ memory profile。

<a id="aosp-調査aosp-investigation"></a>

## AOSP 調査

関連ファイル:
- `MemoryLimiter.java`
- `com_android_server_am_MemoryLimiter.cpp`
- `ActivityManagerService.java`
- `ActivityManagerShellCommand.java`
- `ProcessRecord.java`
- `memory-limiter-config.xsd`
- `MemoryLimiter.md`

確認したソース文脈:

| ファイル / シンボル | Android 16 の基準挙動（baseline） | Android 17 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `MemoryLimiter` | app memory limits なし | process state に応じた memory / swap limits を native cgroup layer に渡す | app process kill / memory anomaly に直接関係する。 |
| `ActivityManagerShellCommand` / `am memory-limiter` | command なし | ignore / manual / status command 追加 | 公式検証手段。 |

差分解釈:
- Added behavior: MemoryLimiter 本体、JNI、memory-limiter configuration schema、shell command。
- Changed condition: system configuration と RAM 条件で対象 device が決まる。

適用ゲート根拠:
- targetSdkVersionによる適用条件: 見つからない。
- CompatChanges.isChangeEnabled / ChangeId: 見つからない。
- DeviceConfig / resources config: system configuration / DeviceConfig に依存。
- Gate conclusion: Android 17 上の対象 device で、対象 app process が configured limit に達した場合に適用。

<a id="事実観察仮説結論facts--observations--hypotheses--conclusion"></a>

## 事実・観察・仮説・結論

事実:
- Android 17 で app memory limits が追加され、targetSdkVersion gate は確認されない。

観察:
- 画像 / 動画処理は memory usage が大きくなりやすい。

仮説:
- 大量画像一覧、動画転送、サムネイルキャッシュ、長時間接続で memory outlier がある場合、対象 device で process exit が起きる可能性。

結論:
- OS update impact として memory baseline と exit reason 収集を推奨。

<a id="基本情報basic-information"></a>

## 基本情報

Behavior Change 文書:
- URL: https://developer.android.com/about/versions/17/behavior-changes-all
- セクション: App memory limits

Original statement:
> Android 17 では device total RAM に基づく app memory limits が導入され、一部の Android devices で適用される、という趣旨の公式説明。

調査対象 Android バージョン:
- 比較元: android-16.0.0_r4
- 比較先: android-17.0.0_r1
