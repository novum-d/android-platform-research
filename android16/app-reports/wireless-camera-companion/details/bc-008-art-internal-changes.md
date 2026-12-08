<a id="bc-008-art-internal-changes"></a>

# BC-008: ART内部の変更

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。

## 結論と対応

- hidden API / ART internals 依存 SDK の crash。

この影響は既存調査の条件に基づく候補である。対象アプリの確認範囲と信頼度を以下で確認する。

- 主分類: `MAINLINE_OR_PLAY_SYSTEM_UPDATE`
- 信頼度: High。

## アプリ影響

想定される影響:
- hidden API / ART internals 依存 SDK の crash。
- JNI method / field lookup failure。
- instrumentation / hotfix / hooking SDK 初期化失敗。
- Android 16 以外の ART module update device でも再現する可能性。

対応候補:
- SDK / library の ART internal usage を棚卸しする。
- known issue library version を確認する。
- public API alternative へ移行する。
- ART APEX / module version を test record に残す。

## 対象アプリとの関係

関連するアプリ機能:
- third-party SDK。
- crash reporting / profiling / monitoring。
- obfuscation / anti-tamper / hotfix。
- plugin / dynamic loading。
- JNI runtime assumptions。

アプリが該当する可能性:
- Conditional。public API のみなら低リスク。runtime internals 依存 SDK がある場合は高リスク。

## 適用条件分類

主分類:
- `MAINLINE_OR_PLAY_SYSTEM_UPDATE`

OS update と targetSdkVersion:
- Android 16 OS update で updated ART が入る。
- Android 12+ の ART Mainline update でも影響し得る。
- targetSdkVersion 36 は主要 gate ではない。

信頼度:
- High。

<a id="テスト観点"></a>

## 検証観点

- Android 16 / targetSdkVersion 35。
- Android 16 / targetSdkVersion 36。
- Android 12+ / updated ART module。
- app startup / class loading。
- reflection / hidden API warning。
- JNI failure / native crash。
- SDK initialization。

## AOSP / 公式根拠

既存 Android16 調査で確認済み:
- ART module / APEX boundary。
- hidden API / non-SDK interface risk。
- known issues: HiddenApiBypass / FlyCore before specific version。
- targetSdkVersion 36 gate なし。

## 基本情報

Behavior Change 文書:
- URL: https://developer.android.com/about/versions/16/behavior-changes-all#art-changes
- セクション: ART internal changes

既存調査:
- [android16/behavior-changes/all/core-functionality/art-internal-changes.md](../../../behavior-changes/all/core-functionality/art-internal-changes.md)
- [android16/summaries/all/core-functionality/art-internal-changes-summary.md](../../../summaries/all/core-functionality/art-internal-changes-summary.md)

<a id="human-decision"></a>

## 所有者の判断

- 最終優先度: TBD by human
- Release readiness impact: TBD by human
