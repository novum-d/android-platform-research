<a id="bc-005-ech-enabled"></a>

# BC-005: ECHの有効化

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。 主レポートは`android-16.0.0_r4` → `android-17.0.0_r2`で再検証した。以下に記載した当初のアプリ調査タグ・調査日は保持し、今回はその条件訂正を反映した。

- r2のECH既定モードはENABLED。非対応サーバーへのGREASEと、明示requiredモードを区別する。NSC実装はConscryptへ移管された。

## 結論と対応

- 一部ネットワーク環境で通信観測・制御・トラブルシュートが変わる可能性。

### 最初に確認する対応候補

- `<domainEncryption>` の global / per-domain 方針を検討する。

- ECH 対応 library / server / CDN を確認する。

- Android 17 / targetSdkVersion 37 で主要 endpoint へ接続する。

この影響は既存調査の条件に基づく候補である。対象アプリの確認範囲と信頼度を以下で確認する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

<a id="アプリ影響app-impact"></a>

## アプリ影響

想定される影響:
- 一部ネットワーク環境で通信観測・制御・トラブルシュートが変わる可能性。

ユーザー影響:
- 通常は軽微。ただし企業ネットワーク等で接続問題が出る可能性。

開発者影響:
- `<domainEncryption>` の global / per-domain 方針を検討する。

対応候補:
- ECH 対応 library / server / CDN を確認する。
- Android 17 / targetSdkVersion 37 で主要 endpoint へ接続する。

<a id="対象アプリとの関係relevance-to-target-app"></a>

## 対象アプリとの関係

関連するアプリ機能:
- HTTPS / TLS 通信。
- CDN / API / WebView。
- 企業ネットワークや TLS inspection 環境での利用。

関連する API / permission / component:
- Network Security Config `<domainEncryption>`。
- platform networking library。
- ECH 対応 server / CDN。

アプリが該当する可能性:
- Conditional。HTTPS 通信と ECH 対応 library / server 条件がある。

<a id="適用条件分類applicability-classification"></a>

## 適用条件分類

主分類:
- TARGET_SDK_37_CONDITIONAL

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | No | compat change は targetSdkVersion 37 以上で default enabled。 |
| targetSdkVersion 37 以上が必要か | Yes | `ENABLE_DEFAULT_ENCRYPTED_CLIENT_HELLO`。 |
| 追加の実行時条件があるか | Yes | TLS、ECH 対応 library / server、domain encryption mode。 |
| Compat Change ID が関係するか | Yes | `419020719`。 |

必要な実行時条件:
- Androidバージョン: Android 17。
- targetSdkVersion: 37 以上。
- 権限・API・コンポーネント条件: TLS connection。
- Manifest/property condition: `<domainEncryption>` が disabled でないこと。
- Mainline/module condition: platform ECH configuration。

Compat framework:
- Change ID: `419020719`
- 変更名: `ENABLE_DEFAULT_ENCRYPTED_CLIENT_HELLO`
- 既定状態: targetSdkVersion 37 以上で default enabled。
- テスト時の切替可否: compat change として確認候補。

<a id="confidence"></a>

## 信頼度

信頼度:
- High

Confidence の根拠:
- AOSP Change ID、Network Security Config API、domain encryption path を確認済み。

不足している根拠:
- 対象アプリの networking library / endpoint。

<a id="aosp-調査aosp-investigation"></a>

## AOSP 調査

関連ファイル:
- `platform/external/conscrypt/nsc/src/android/security/net/config/NetworkSecurityConfig.java`（r2）。旧r1のframeworks-base側の記録と区別し、再検証済み主レポートを参照する。
- `XmlConfigSource.java`
- `ApplicationConfig.java`
- `ConfigNetworkSecurityPolicy.java`
- `NetworkSecurityPolicy.java`

確認したソース文脈:

| ファイル / シンボル | Android 16 の基準挙動（baseline） | Android 17 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `NetworkSecurityConfig.defaultDomainEncryptionMode()` | default ECH gate なし | 条件を満たす場合にENABLED mode（ECH/GREASE） | TLS 接続の domain encryption policy に直接関係する。 |
| `XmlConfigSource` / `<domainEncryption>` | 設定なし | domain encryption parser 追加 | app 側で ECH 方針を制御できる。 |

差分解釈:
- Added behavior: `<domainEncryption>` parser / API surface。
- Changed default: targetSdkVersion 37 以上でENABLED mode。
- Changed condition / gate: Change ID `419020719`。

適用ゲート根拠:
- targetSdkVersionによる適用条件: targetSdkVersion 37 以上。
- CompatChanges.isChangeEnabled / ChangeId: `419020719`。
- Gate conclusion: Android 17 / targetSdkVersion 37 / TLS / ECH 対応条件で適用。

<a id="事実観察仮説結論facts--observations--hypotheses--conclusion"></a>

## 事実・観察・仮説・結論

事実:
- Android 17 / targetSdkVersion 37 で default domain encryption mode がENABLEDになる条件を確認した。

観察:
- ECH は privacy improvement であり、一般ユーザー環境では問題になりにくい可能性がある。

仮説:
- 企業ネットワーク、SNI-based filtering、TLS inspection を前提にした環境では接続観測・制御の前提が変わる可能性。

結論:
- 通信先と利用 library を確認し、必要なら Network Security Config の domain encryption 方針を決める。

<a id="基本情報basic-information"></a>

## 基本情報

Behavior Change 文書:
- URL: https://developer.android.com/about/versions/17/behavior-changes-17
- セクション: ECH enabled

Original statement:
> targetSdkVersion 37 以上のアプリでは TLS connection に ECH が使われる可能性がある、という趣旨の公式説明。

調査対象 Android バージョン:
- 比較元: android-16.0.0_r4
- 比較先: android-17.0.0_r1
