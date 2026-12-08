<a id="art-internal-changes---1ページ要約one-page-summary"></a>

# ART内部の変更 - 1ページ要約

## 結論

Android 16 には ART の最新更新が含まれる。ART は Mainline / Google Play System Update でも配信されるため、この変更は Android 16 platform image だけに閉じない。ART internals に依存する app / library は Android 16 または Android 12+ の updated ART module で動作不良になる可能性がある。

- 主分類: `MAINLINE_OR_PLAY_SYSTEM_UPDATE`
- 信頼度: High

## 必要な対応

- 必須対応: ART internals / hidden API / non-SDK / runtime assumptions を使う code / dependency を棚卸しする。
- 対応候補: Android 16 と Android 12+ updated ART module device の両方で regression test を行う。
- 対応候補: hidden API warning、StrictMode signal、`NoSuchMethodError`、`IllegalAccessError`、`ClassNotFoundException`、JNI failure、native crash をログ化する。
- 対応候補: public API alternative へ移行し、不足 API は feature request として報告する。
- 不要: public API のみで ART internals に依存しないアプリは通常 regression test で十分。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `MAINLINE_OR_PLAY_SYSTEM_UPDATE`
- Android 16 OS update: Yes。Android 16 platform image は updated ART を含む。
- targetSdkVersion 36 以上: No。本項目全体に targetSdkVersion 36 gate は見つからない。
- Android 12+ / Google Play System Update: Yes。ART module update により Android 16 以外でも影響し得る。
- その他の必須条件（Other required conditions）: app code / library / SDK が ART internals、non-SDK interfaces、hidden API、unsupported reflection / JNI / runtime assumptions に依存すること。
- Compat Change ID: 本 Behavior Change 全体の toggleable compat Change ID は確認できない。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 影響あり / 要確認。
- public API のみを使うアプリは低リスク。
- hidden API、non-SDK、JNI runtime internals、bytecode instrumentation、hooking、hotfix、anti-tamper、profiling / monitoring SDK を含む場合は重点確認が必要。
- targetSdkVersion 36 化の影響ではなく、Android 16 OS update と ART Mainline update の影響として説明する。

<a id="影響対象who-is-affected"></a>

### 影響対象

- ART internals に依存するアプリ。
- non-SDK interfaces / hidden API reflection を使うアプリ。
- JNI / native code で runtime internals を前提にするアプリ。
- bytecode weaving / instrumentation / hooking / hotfix framework を使うアプリ。
- plugin / dynamic loading framework を使うアプリ。
- obfuscation / anti-tamper / anti-cheat SDK を使うアプリ。
- crash reporting / profiling / tracing / monitoring SDK を使うアプリ。
- known issues に掲載された HiddenApiBypass / FlyCore before `v2025.0224.1629` を含むアプリ。
- Android 12+ の ART Mainline update 影響を受け得るアプリ。

## 検証と未確認

- ARTの実配信バージョンは端末・配信経路・Google Playシステム更新の状態に依存し、AOSPタグだけでは確定できない。個別ライブラリの影響もバージョンと利用経路ごとの確認が必要である。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/core-functionality/art-internal-changes.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/core-functionality/art-internal-changes.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/core-functionality/art-internal-changes.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。
