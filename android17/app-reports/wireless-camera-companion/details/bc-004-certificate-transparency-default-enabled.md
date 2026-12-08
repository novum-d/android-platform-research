<a id="bc-004-enable-ct-by-default"></a>

# BC-004: CTのデフォルト有効化

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。 主レポートは`android-16.0.0_r4` → `android-17.0.0_r2`で再検証した。以下に記載した当初のアプリ調査タグ・調査日は保持し、今回はその条件訂正を反映した。

## 結論と対応

- 実効NSCがCTを要求し、証明書チェーンが要件を満たさない場合のHTTPS接続失敗。user/@raw trust-anchorの既定CT無効化と明示CT設定を分ける。

### 最初に確認する対応候補

- 証明書チェーン、pinning、Network Security Config、staging endpoint の見直し。

- 全 endpoint の証明書チェーンを確認する。

- Android 17 / targetSdkVersion 37 で接続テストする。

この影響は既存調査の条件に基づく候補である。対象アプリの確認範囲と信頼度を以下で確認する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

<a id="アプリ影響app-impact"></a>

## アプリ影響

想定される影響:
- 実効NSCがCTを要求し、証明書チェーンが要件を満たさない場合のHTTPS接続失敗。user/@raw trust-anchorの既定CT無効化と明示CT設定を分ける。
- ログイン、クラウド同期、サポート表示、ファームウェア情報取得の失敗。

ユーザー影響:
- 一部ネットワーク機能が利用できない可能性。

開発者影響:
- 証明書チェーン、pinning、Network Security Config、staging endpoint の見直し。

対応候補:
- 全 endpoint の証明書チェーンを確認する。
- Android 17 / targetSdkVersion 37 で接続テストする。

<a id="対象アプリとの関係relevance-to-target-app"></a>

## 対象アプリとの関係

関連するアプリ機能:
- HTTPS API。
- アカウント連携。
- ファームウェア情報取得。
- クラウド同期。
- 利用規約 / お知らせ / ヘルプ表示。
- staging / test endpoint。

関連する API / permission / component:
- platform TLS / HTTPS。
- Network Security Config。
- certificate pinning。

アプリが該当する可能性:
- Conditional。platform TLS/HTTPSの実効NSCがCTを要求する場合に、証明書チェーンの適合を確認する。

判断理由:
- カメラ連携アプリでもクラウド API、サポート情報、利用規約、ファームウェア情報など HTTPS 通信を行う可能性が高い。

<a id="適用条件分類applicability-classification"></a>

## 適用条件分類

主分類:
- TARGET_SDK_37_CONDITIONAL

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | No | Change ID は targetSdkVersion 37 以上で default enabled。 |
| targetSdkVersion 37 以上が必要か | Yes | `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY`。 |
| 追加の実行時条件があるか | Yes | TLS / HTTPS、CT policy、証明書チェーン、Network Security Config。 |
| Compat Change ID が関係するか | Yes | `407952621`。 |

必要な実行時条件:
- Androidバージョン: Android 17。
- targetSdkVersion: 37 以上。
- 権限・API・コンポーネント条件: platform TLS / HTTPS certificate validation。
- Manifest/property condition: Network Security Config の CT 設定。

Compat framework:
- Change ID: `407952621`
- 変更名: `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY`
- 既定状態: targetSdkVersion 37 以上で default enabled。
- テスト時の切替可否: compat change として確認候補。

<a id="confidence"></a>

## 信頼度

信頼度:
- High

Confidence の根拠:
- AOSP Change ID と Network Security Config path を確認済み。

不足している根拠:
- 対象アプリの endpoint / certificate policy。

<a id="aosp-調査aosp-investigation"></a>

## AOSP 調査

関連ファイル:
- 現行r2: `platform/external/conscrypt` の `nsc/src/android/security/net/config/NetworkSecurityConfig.java`。旧r1はframeworks-baseの`packages/NetworkSecurityConfig/platform/src/`配下。移管を挙動の削除と扱わない。
- `NetworkSecurityTrustManager.java`
- `RootTrustManager.java`
- `XmlConfigSource.java`

確認したソース文脈:

| ファイル / シンボル | Android 16 の基準挙動（baseline） | Android 17 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `NetworkSecurityConfig` / CT default policy | CT は app opt-in が必要 | targetSdkVersion 37 以上で default enabled | platform TLS validation の default policy に直接関係する。 |

差分解釈:
- Changed default: CT default policy が targetSdkVersion 37 以上で有効。
- Changed condition / gate: Change ID `407952621`。

適用ゲート根拠:
- targetSdkVersionによる適用条件: targetSdkVersion 37 以上。
- CompatChanges.isChangeEnabled / ChangeId: `407952621`。
- Gate conclusion: Android 17 / targetSdkVersion 37 / platform TLS / HTTPS 接続に適用。

<a id="事実観察仮説結論facts--observations--hypotheses--conclusion"></a>

## 事実・観察・仮説・結論

事実:
- Android 17 / targetSdkVersion 37 では CT default enabled。

観察:
- production endpoint は問題ない可能性が高いが、staging、private PKI、device-local HTTPS、pinning では要確認。

仮説:
- private CA・自己署名・local HTTPSは設定別に確認する。user/@raw trust-anchorの既定CT無効化があり、独自CAという理由だけで接続失敗とは判断しない。明示CT有効化の優先順も確認する。

結論:
- 通信先棚卸しと Android 17 / targetSdkVersion 37 接続テストが必要。

<a id="基本情報basic-information"></a>

## 基本情報

Behavior Change 文書:
- URL: https://developer.android.com/about/versions/17/behavior-changes-17
- セクション: Enable CT by default

Original statement:
> targetSdkVersion 37 以上のアプリでは certificate transparency が default enabled になる、という趣旨の公式説明。

調査対象 Android バージョン:
- 比較元: android-16.0.0_r4
- 比較先: android-17.0.0_r1
