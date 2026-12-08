<a id="rotation-後の-default-ime-visibility-復元---1ページ要約"></a>

# 回転後の既定IME表示状態の復元 - 1ページ要約

## 結論

Android 17 では、rotation などの configuration change が発生し、その変更を app 自身が処理しない場合、以前表示されていた IME / soft keyboard は自動復元されない。rotation 後も keyboard を表示したい screen では、app が明示的に request する必要がある。

AOSP では `WindowManagerService.shouldRestoreImeVisibility()` が `disable_ime_restore_on_activity_create` flag を参照する。flag 有効時は `ActivityRecord.mLastImeShown` ではなく、対象 window が `WindowInsets.Type.ime()` の visibility を明示 request しているかを restore 根拠にする。確認済み path に targetSdkVersion ゲートはない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- 必須対応: rotation / configuration change 後も keyboard が必要な screen を棚卸しする。
- 対応候補: `android:windowSoftInputMode="stateAlwaysVisible"`、`Activity.onCreate()`、または `onConfigurationChanged()` で明示的に IME 表示を request する。
- 不要: rotation 後に keyboard 表示が不要な screen、入力欄がない screen、すでに focus / IME visibility を明示制御している screen では直接影響は限定的。

## 対象条件

### 適用条件

- 主分類: OS_UPDATE_ALL_APPS
- OS アップデート / 全アプリ（OS update / all apps）: 該当。Android 17 の all apps ページに掲載され、AOSP の確認済み path に targetSdkVersion ゲートは見つからない。
- targetSdkVersion 37 以上: 不要。Android 17 / targetSdkVersion 36 と 37 で同じ扱いになる想定。
- その他の必須条件（Other required conditions）: rotation など configuration change が発生し、app がそれを自身で処理せず、previous IME visibility の自動復元を期待していること。
- Compat Change ID: 確認できず
- Compat既定状態: compat framework では確認できず。実装は aconfig flag `disable_ime_restore_on_activity_create` を参照する。
- 信頼度: Medium

### 顧客影響

- rotation 後に keyboard が閉じたままになり、ユーザーが再度 text field を tap する必要が出る可能性がある。
- 検索、ログイン、チャット、メモ入力、業務入力フォームなど、入力継続が重要な画面で影響が見える可能性がある。
- UI / E2E テストが「rotation 後も keyboard が表示されている」前提の場合、Android 17 で失敗する可能性がある。

<a id="影響対象who-is-affected"></a>

### 影響対象

- 対象アプリ: 入力画面で rotation 後も keyboard 表示を継続したいアプリ。
- 対象機能: 検索、ログイン、チャット、メモ入力、業務入力フォーム。
- 対象条件: keyboard 表示中に configuration change が発生し、Activity recreation 後の IME 自動復元を期待している場合。

## 検証と未確認

- 同じflagと分岐がAndroid 16にも存在するため、`frameworks-base`のタグ差分だけではAndroid 17リリースでのflag既定有効化を確認できない。
- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/user-experience-and-system-ui/restoring-default-ime-visibility-after-rotation.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/user-experience-and-system-ui/restoring-default-ime-visibility-after-rotation.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/user-experience-and-system-ui/restoring-default-ime-visibility-after-rotation.md#要約の補足記録)を参照する。

<a id="人間の判断欄"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
