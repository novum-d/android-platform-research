<a id="16-kb-page-size-compatibility-mode---1ページ要約one-page-summary"></a>

# 16 KBページサイズの互換モード - 1ページ要約

## 結論

Android 16 は、16 KB page-size device 上で 4 KB page-size 前提の一部アプリを動かす compatibility mode を提供する。対象は主に native library / JNI / third-party `.so` を含むアプリで、targetSdkVersion 36 化ではなく OS / device / native alignment 条件で発生する。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: High

## 必要な対応

- 必須対応: APK / AAB 内 native library の 16 KB alignment を確認する。
- 対応候補: third-party native SDK を 16 KB 対応版へ更新する。
- 対応候補: Android 16 SDK で compile し、必要に応じて `android:pageSizeCompat="enabled"` を一時 mitigation として使う。
- 対応候補: compatibility mode と full 16 KB aligned build の startup / performance / crash 差を比較する。
- 不要: native code を含まないアプリは通常の regression test で十分。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- Android 16 OS update: Conditional Yes。16 KB page-size device かつ 4 KB-aligned native library / ELF 条件を満たす場合に影響し得る。
- targetSdkVersion 36 以上: No。本件の主要 gate ではない。
- その他の必須条件（Other required conditions）: native `.so` / JNI / third-party native SDK を含み、16 KB alignment に対応していないこと。4 KB page-size device では app launch compat mode は不要。
- Compat Change ID: 確認できない。
- Compat既定状態: N/A。AOSP aconfig flag `app_compat_option_16kb` / system properties / manifest / settings override が関係する。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 影響あり / 要確認。
- Java / Kotlin only で native code がないアプリは低リスク。
- native dependencies を持つアプリは、16 KB device で warning dialog、compat mode、startup / linker / native crash を確認する必要がある。
- `android:pageSizeCompat` は一時 mitigation として使えるが、長期的には 16 KB aligned build が必要。

<a id="影響対象who-is-affected"></a>

### 影響対象

- native code / JNI を含むアプリ。
- NDK / `.so` / third-party native SDK を含むアプリ。
- game engine、rendering engine、media engine、ML runtime、database、crypto、compression、custom native loader を使うアプリ。
- 16 KB page-size device に配布されるアプリ。
- `android:pageSizeCompat` で warning dialog 抑止を検討するアプリ。
- 16 KB alignment 済みか未確認の native dependency を持つアプリ。

## 検証と未確認

- 当初調査はbionicへの呼出し元までの確認で、platform/bionic内部の詳細は公式説明と呼出し箇所を根拠としている。端末ごとの16 KB採用状況とSettings画面は個別確認が必要と記録されている。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/core-functionality/16-kb-page-size-compatibility-mode.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/core-functionality/16-kb-page-size-compatibility-mode.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/core-functionality/16-kb-page-size-compatibility-mode.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。
