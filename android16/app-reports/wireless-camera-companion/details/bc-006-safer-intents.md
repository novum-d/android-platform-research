<a id="bc-006-safer-intents"></a>

# BC-006: Intentの安全性強化

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。

## 結論と対応

- opt-in した component に、intent filter と合わない explicit Intent が届かなくなる。

この影響は既存調査の条件に基づく候補である。対象アプリの確認範囲と信頼度を以下で確認する。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: Medium。

## アプリ影響

想定される影響:
- opt-in した component に、intent filter と合わない explicit Intent が届かなくなる。
- action なし Intent は `allowNullAction` がなければ match しない。
- 外部 SDK / 古いアプリからの explicit launch が filter mismatch になる可能性。

対応候補:
- opt-in 前に external entry point の action / data / categories を棚卸しする。
- intent filter を正確に定義する。
- old app / SDK / partner app との連携テストを行う。

## 対象アプリとの関係

関連するアプリ機能:
- external app / SDK から起動される Activity。
- share / file open / image import。
- receiver / service 連携。
- old app から new app への explicit Intent。

アプリが該当する可能性:
- Conditional。`android:intentMatchingFlags` で strict intent filter matching に opt-in する場合に該当。

## 適用条件分類

主分類:
- `TARGET_SDK_36_CONDITIONAL`

補足:
- 既存調査では AOSP enforcement path に明確な targetSdkVersion 36 gate は確認できず、実装上の直接条件は manifest opt-in / feature flag / cross-app intent。
- 実務上は Android 16 SDK で public attr として使うため targetSdkVersion 36 移行時に確認する。

信頼度:
- Medium。

<a id="テスト観点"></a>

## 検証観点

- same-app explicit Intent。
- cross-app explicit Intent。
- action null Intent。
- `enforceIntentFilter` / `allowNullAction` / `none`。
- activity / receiver / service。

## AOSP / 公式根拠

既存 Android16 調査で確認済み:
- `android:intentMatchingFlags`
- `enforceIntentFilter`
- `allowNullAction`
- same-app skip。
- system/root caller skip。
- target component の intent filter mismatch で block。

## 基本情報

Behavior Change 文書:
- URL: https://developer.android.com/about/versions/16/behavior-changes-16#safer-intents
- セクション: Safer Intents

既存調査:
- [android16/behavior-changes/target/security/safer-intents.md](../../../behavior-changes/target/security/safer-intents.md)
- [android16/summaries/target/security/safer-intents-summary.md](../../../summaries/target/security/safer-intents-summary.md)

<a id="human-decision"></a>

## 所有者の判断

- 最終優先度: TBD by human
- Release readiness impact: TBD by human
