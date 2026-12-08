<a id="gpu-syscall-filtering"></a>

# GPUシステムコールの制限

## 結論と対応

公式の対象はMali搭載Pixelの製品ビルドと、保護を採用するOEM端末であり、targetSdkVersion 36専用の一般API変更として扱わない。AOSPではIOCTL制限を構成するmacroを確認したが、公開ソースだけで個別Mali製品の実効policyや全例外を確定していない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- `/dev/mali0` を直接 open / ioctl している native code がないか確認する。
- app / SDK / middleware / anti-cheat / benchmark library が non-public Mali IOCTL に依存していないか確認する。
- Pixel 6-9 / Android 16 production build で logcat / dmesg の SELinux denial を確認する。

### 主な未確認・制約

- 具体的なMaliベンダーポリシー、ArmのIOCTL分類資料、実機の拒否結果による照合が原調査の追加確認事項である。拒否ログだけで、対象アプリの機能障害が発生したとは判断しない。
- Mali IOCTL分類値/実製品vendor policy invocation、SELinux denial、性能/driver影響は引き続き未確認。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Pixel6-9のMali搭載機、OEM/SoCのpolicy採用とビルド条件。 公式はPixel Mali製品buildとOEM採用条件。macroのallowed_target引数ではSDK別例外も組めるため、呼出し未確認のままtarget gate不存在を断定しない。

### OS更新・targetSdkVersion・Compat条件

公式はPixel Mali製品buildとOEM採用条件。macroのallowed_target引数ではSDK別例外も組めるため、呼出し未確認のままtarget gate不存在を断定しない。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- `/dev/mali0` を直接 open / ioctl している native code がないか確認する。
- app / SDK / middleware / anti-cheat / benchmark library が non-public Mali IOCTL に依存していないか確認する。
- Pixel 6-9 / Android 16 production build で logcat / dmesg の SELinux denial を確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36の確認したsepolicyにはset_xperm_filter macroがなく、appdomainには従来のIOCTL policyがある。Mali製品vendor policyの実際の許可・拒否一覧は確認できていないため、比較元で全Mali IOCTLが許可されていたとは断定できない。
- 比較先・旧target（35）の期待挙動: Android16／targetSdkVersion 35でも、公式の対象となるMali搭載Pixelの製品buildや保護を採用するOEMではIOCTL制限が適用され得る。r4にはrestricted／instrumentation IOCTLを制限するmacroがあるが、製品呼出し・実効例外・個々のdenialは未確認。
- 比較先・新target（36）の期待挙動: Android16／targetSdkVersion 36でも基本的な端末・vendor policy・build条件は35と同じ。ただしmacroのallowed_target引数でSDK別例外を構成できるため、未確認の製品呼出しから両targetの全IOCTL結果が完全に同じとまでは保証しない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 具体的なMaliベンダーポリシー、ArmのIOCTL分類資料、実機の拒否結果による照合が原調査の追加確認事項である。拒否ログだけで、対象アプリの機能障害が発生したとは判断しない。
- Mali IOCTL分類値/実製品vendor policy invocation、SELinux denial、性能/driver影響は引き続き未確認。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [GPU syscall filtering](https://developer.android.com/about/versions/16/behavior-changes-16#gpu-syscall-filtering)
- 検証対象の説明: 非推奨/開発専用Mali IOCTLをproductionで遮断し、profiling IOCTLをshell/debuggableへ制限する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/system/sepolicy` / `public/te_macros` — `set_xperm_filter|neverallowxperm|runas_app|instrumentation_ioctls`。restricted/instrumentation IOCTLのpolicy macro。allowed_target引数は対象SDK別例外を構成し得る。
- `platform/system/sepolicy` / `private/app.te` — `ioctl|gpu_device|xperm`。appdomainのIOCTL policy基礎。Mali製品呼出しそのものは未確認。
- `platform/system/sepolicy` / `public/device.te` — `gpu_device`。GPU device nodeのtype定義。

### 差分解釈

policy macro追加。set_xperm_filterがrestrictedとinstrumentation IOCTLをappdomain向けに制限する。macro存在のみでMali製品policy適用を証明しない。

比較元で確認した挙動: Android15 r36の確認したsepolicyにはset_xperm_filter macroがなく、appdomainには従来のIOCTL policyがある。Mali製品vendor policyの実際の許可・拒否一覧は確認できていないため、比較元で全Mali IOCTLが許可されていたとは断定できない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「公式はPixel Mali製品buildとOEM採用条件。macroのallowed_target引数ではSDK別例外も組めるため、呼出し未確認のままtarget gate不存在を断定しない。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

具体的なMaliベンダーポリシー、ArmのIOCTL分類資料、実機の拒否結果による照合が原調査の追加確認事項である。拒否ログだけで、対象アプリの機能障害が発生したとは判断しない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

公式の対象はMali搭載Pixelの製品ビルドと、保護を採用するOEM端末であり、targetSdkVersion 36専用の一般API変更として扱わない。AOSPではIOCTL制限を構成するmacroを確認したが、公開ソースだけで個別Mali製品の実効policyや全例外を確定していない。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [GPUシステムコールの制限の要約](../../../summaries/target/security/gpu-syscall-filtering-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/system/sepolicy`

- 公式リモートURL: https://android.googlesource.com/platform/system/sepolicy
- チェックアウト先: `tmp/aosp-checkouts/sepolicy`
- 比較元タグ・解決済みコミット: `android-15.0.0_r36` → `e4a36f4174b17bbab9dc043f4a65dc8d87377290`
- 比較先タグ・解決済みコミット: `android-16.0.0_r4` → `43e4494a5a78317819dcc2766a11927c12ef3dfd`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/sepolicy diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- public/te_macros
git -C tmp/aosp-checkouts/sepolicy diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- private/app.te
git -C tmp/aosp-checkouts/sepolicy diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- public/device.te
```

## 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: Medium → Medium。
- 今回の差分解釈: policy macro追加。set_xperm_filterがrestrictedとinstrumentation IOCTLをappdomain向けに制限する。macro存在のみでMali製品policy適用を証明しない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

- GPU syscall filtering は targetSdkVersion 36 固有の API 挙動変更ではなく、Mali GPU を搭載した Pixel の製品版ビルドに対する、プラットフォーム単位の SELinux / IOCTL policy 強化として説明するのが適切である。
- Android 16 の `system/sepolicy` には `set_xperm_filter` macro が追加され、制限対象の IOCTL と instrumentation 用 IOCTL を、appdomain に対して command 単位で制限できる仕組みを確認できる。
- Pixel の device repository は Mali EGL/Vulkan stack と `/dev/mali0` を示しており、公式に示された Pixel Mali の対象範囲と整合する。
- 具体的な Mali IOCTL の分類一覧と、Pixel の製品版 policy から呼び出す箇所は、公開されている AOSP checkout では確認できなかった。そのため、非推奨、開発専用、profiling 用 IOCTL の個別判定には、実機の拒否ログ、vendor policy、Arm r54p2 の文書による追加確認が必要である。
- 正式に対応している Vulkan / OpenGL の利用には、公式文書上は影響しない。影響が疑われるのは、Mali IOCTL の直接使用、特に non-debuggable の製品版アプリから制限対象または instrumentation 用 IOCTL を使用する場合である。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

#### 最初に確認する対応候補

- `/dev/mali0` を直接 open / ioctl している native code がないか確認する。

- app / SDK / middleware / anti-cheat / benchmark library が non-public Mali IOCTL に依存していないか確認する。

- Pixel 6-9 / Android 16 production build で logcat / dmesg の SELinux denial を確認する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 具体的なMaliベンダーポリシー、ArmのIOCTL分類資料、実機の拒否結果による照合が原調査の追加確認事項である。拒否ログだけで、対象アプリの機能障害が発生したとは判断しない。

### 対象条件と影響

#### 補足: Mali GPU と GPU syscall filtering の位置づけ

##### Mali GPU とは

GPU は、画面描画、3D rendering、画像処理などを並列実行するプロセッサである。Mali は [Arm の GPU 製品](https://www.arm.com/products)であり、SoC ベンダーや端末メーカーがチップへ組み込む GPU IP の名称である。Android 固有の API 名ではなく、すべての Android 端末が Mali GPU を使うわけではない。

今回公式に示された対象は、Mali GPU を搭載する Pixel 6〜9 である。Pixel 以外の Mali 搭載端末では、OEM / SoC ベンダーが同等の policy に opt-in しているかによって適用が変わる。Mali 以外の GPU は、今回確認した公式な対象外である。

通常、アプリは Mali GPU や device node を直接操作せず、次の正式に対応している graphics API の経路を使う。

```text
app / game / graphics framework
  -> Vulkan / OpenGL ES / EGL
  -> Mali userspace driver
  -> ioctl system call
  -> /dev/mali0 kernel driver
  -> Mali GPU
```

Vulkan / OpenGL ES / EGL を使用していても、driver 内部では IOCTL が使われる場合がある。ただし、今回の変更は GPU device へのアクセス全体や `ioctl` system call 全体を禁止するものではない。通常描画に必要な IOCTL を許可し、非推奨、開発専用、profiling 用などの分類を command 単位で制限する仕組みである。そのため、正式に対応している graphics API だけを使う通常のアプリには影響しない、という公式説明と整合する。

##### syscall と IOCTL

system call は、userspace の app / library が Linux kernel に処理を依頼する interface である。`ioctl` はその一種で、file descriptor に対して device 固有の control command を送る。Mali の場合は `/dev/mali0` を open した後、`ioctlcmd` で GPU driver の操作を指定する。

「GPU syscall filtering」という名称だが、実際の policy は GPU 関連 system call を一律拒否するのではなく、SELinux extended permission により `ioctlcmd` ごとに許可・拒否を分ける。

| IOCTL category | Android 16 での想定 |
|---|---|
| 通常 graphics API に必要な unprivileged / allowed IOCTL | 許可 |
| deprecated IOCTL | production build で block |
| GPU development-only / restricted IOCTL | production build で block |
| profiling / instrumentation IOCTL | shell process または debuggable app に限定 |

通常の retail device で配布用 release app を動かす条件では、shell / debuggable app 向け例外を前提にしない。debug build だけで profiling 機能が動いても、non-debuggable release build では拒否される可能性があるため、両方を分けて確認する。

#### 理解補助資料

shell command、syscall、IOCTL の関係、`ioctl` を使う app、IOCTL が許可・拒否された後の挙動は、primary report と分けた [GPU syscall filtering - 基礎概念 FAQ](gpu-syscall-filtering-concepts-faq.md) を参照する。

<a id="applicability-classification"></a>

#### 適用条件分類

主分類: `OS_UPDATE_ALL_APPS`

理由:

- 公式文書は targetSdkVersion gate ではなく Pixel Mali / production build / platform-level policy を述べる。
- AOSP public evidence では targetSdkVersion 36 gate は確認できない。
- 影響は app の targetSdkVersion より、device build policy、SELinux domain、debuggable 状態、shell / app process、発行 IOCTL category に依存する。

追加条件:

- Android 16 以上
- GPU syscall filtering policy が有効な production build
- Pixel 6-9 など Mali GPU device
- app process から Mali GPU IOCTL を direct に発行
- deprecated / development-only / profiling IOCTL に該当

Compat framework:

- 該当 Change ID は確認できず。
- default state / force-enable / force-disable は compat framework evidence なし。

<a id="expected-behavior-matrix"></a>

#### 期待挙動の比較

| 条件 | 期待挙動 |
|---|---|
| Android 16 / targetSdkVersion 35 | Pixel Mali production + blocked IOCTL なら deny。target SDK 35 でも影響し得る |
| Android 16 / targetSdkVersion 36 | Pixel Mali production + blocked IOCTL なら deny。target SDK 36 固有ではない |
| Android 15 / targetSdkVersion 36 | `set_xperm_filter` は Android 15 tag に存在せず、同じ platform-level filtering は確認できない |

<a id="detailed-scenario-matrix"></a>

#### 詳細シナリオの比較

| 条件 | 期待挙動 |
|---|---|
| Android 16 / Pixel Mali / production build / targetSdkVersion 35 | direct blocked IOCTL は SELinux deny され得る |
| Android 16 / Pixel Mali / production build / targetSdkVersion 36 | target 35 と同様。target SDK 固有ではない |
| Android 16 / Pixel Mali / debuggable app | profiling / instrumentation IOCTL は許可される想定 |
| Android 16 / Pixel Mali / non-debuggable app | profiling / instrumentation IOCTL は deny される想定 |
| Android 16 / Pixel Mali / shell process | profiling / instrumentation IOCTL は許可される想定 |
| deprecated IOCTL | production build で block される想定 |
| development-only IOCTL | production build で block される想定 |
| profiling IOCTL | shell / debuggable app 以外では制限される想定 |
| ordinary allowed IOCTL | unprivileged IOCTL として allow される想定 |
| Vulkan API | 公式文書上、影響なし |
| OpenGL ES API | 公式文書上、影響なし |
| Android GPU Inspector | 公式文書上、影響なし |
| Streamline Performance Analyzer | 公式文書上、影響なし |
| Android 16 / non-Mali GPU | 今回の公式 scope 外 |
| Android 16 / non-Pixel Mali / OEM opt-in | OEM policy 次第で類似影響の可能性 |
| Android 16 / non-Pixel Mali / OEM opt-in なし | 今回の公式 scope では影響なし |
| Android 15 / Pixel Mali | Android 16 の `set_xperm_filter` mechanism は未確認 |
| SELinux denial appears | `/dev/mali0` / `gpu_device` / `ioctl` denial は影響 signal |
| SELinux denial absent because allowed API / shell / debuggable path | 通常 graphics API または profiling exception として問題なし |

<a id="developer-impact"></a>

#### 開発者への影響

影響対象:

- NDK で Mali GPU device node に直接アクセスするアプリ
- custom native rendering / GPU middleware を含むアプリ
- GPU profiling / tracing / diagnostics tool
- benchmarking / performance analysis tool
- anti-cheat / device diagnostics / vendor tooling
- non-debuggable production app で profiling IOCTL を使うアプリ
- Pixel 6-9 ユーザーに配布されるアプリ
- non-Pixel / OEM Mali device を対象にするアプリ

非影響と考えられる対象:

- Vulkan / OpenGL ES など supported graphics APIs だけを使う通常の game / graphics app
- Android GPU Inspector を通常の supported flow で使う開発者
- Streamline Performance Analyzer を supported profiling flow で使う開発者
- shell process または debuggable app として profiling IOCTL を使う開発用 flow

#### 確認方法

<a id="1-source-code--bundled-native-library-の静的確認"></a>

##### 1. ソースコード・同梱ネイティブライブラリの静的確認

まず、app 本体だけでなく、bundled SDK、graphics middleware、profiling、benchmark、anti-cheat などの native component を対象にする。

```bash
rg -n -i '/dev/mali0|ioctl\s*\(|mali|gpu_device' <native-source-or-sdk-directory>
rg -a -n -i '/dev/mali0|mali' <directory-containing-so-files>
```

`ioctl(` だけでは GPU 用か判断できないため、該当 call の file descriptor が `/dev/mali0` 由来か、Mali vendor library 経由かを call site まで追う。`.so` に文字列がない場合でも direct IOCTL を否定できないため、依存 SDK の仕様確認と実機検証を併用する。

<a id="2-device--build-条件の確認"></a>

##### 2. 端末・ビルド条件の確認

Pixel 6-9 の Android 16 production build を主対象とし、比較用に Android 15、debuggable app、可能なら non-Mali device を用意する。

```bash
adb shell getprop ro.product.model
adb shell getprop ro.build.version.release
adb shell getprop ro.build.version.sdk
adb shell getprop ro.build.type
adb shell getprop ro.hardware.egl
adb shell getprop ro.hardware.vulkan
```

`ro.build.type=user` は retail production build の確認材料になる。GPU property が空の場合は `adb shell dumpsys SurfaceFlinger` などの renderer 情報も確認し、端末型番と合わせて Mali device か判断する。

<a id="3-release-app-での-denial-log-確認"></a>

##### 3. 製品版アプリでの拒否ログ確認

debuggable app には profiling / instrumentation IOCTL の例外があるため、配布相当の non-debuggable release build を必ず含める。対象操作の直前に log を clear し、再現後の denial を取得する。

```bash
adb logcat -c
# GPU rendering / profiling / SDK feature などの対象操作を実行
adb logcat -d | rg 'avc: denied.*ioctl|/dev/mali0|gpu_device'
```

主な判定 signal:

- `{ ioctl }`
- `path="/dev/mali0"`
- `tcontext=u:object_r:gpu_device:s0`
- `tclass=chr_file`
- `ioctlcmd=...`
- `scontext=...` と package name

device 権限上取得できる場合は kernel / audit log も補助確認する。denial が見つかったら、時刻、package、操作手順、`ioctlcmd`、app の debuggable 状態、device / build を一組で記録する。

##### 4. 実影響と適用条件の切り分け

同じ操作を、少なくとも次の組み合わせで比較する。

| 比較 | 確認目的 |
|---|---|
| Android 15 vs Android 16 | OS update による差か |
| targetSdkVersion 35 vs 36 | target SDK 固有ではないことを確認できるか |
| debug build vs non-debuggable release build | profiling / instrumentation exception の差か |
| 通常 Vulkan / OpenGL rendering vs direct native feature | supported API path は正常で direct IOCTL path だけ失敗するか |
| Mali device vs non-Mali device | Mali policy に依存する差か |

denial の有無だけで customer impact を確定せず、対応する機能が crash、feature failure、graceful fallback、diagnostic-only failure のどれになるかまで確認する。denial がなく対象機能も正常なら、その device / build / app version / 操作範囲では影響を検出しなかった、と記録する。全 IOCTL や全 device で非影響と一般化はしない。

### 対応と検証

<a id="recommended-action-candidates"></a>

#### 対応候補

- `/dev/mali0` を直接 open / ioctl している native code がないか確認する。
- app / SDK / middleware / anti-cheat / benchmark library が non-public Mali IOCTL に依存していないか確認する。
- Pixel 6-9 / Android 16 production build で logcat / dmesg の SELinux denial を確認する。
- `avc: denied { ioctl }` の `ioctlcmd`, `scontext`, `tcontext`, `tclass`, package name を記録する。
- supported graphics API で代替できる場合は Vulkan / OpenGL / EGL 経由に移行する。
- blocked IOCTL が業務上必要な場合は、再現手順と denial log を添えて bug を file し、`android-partner-security@google.com` に assign する。

<a id="test-considerations"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 36
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較
- Pixel 6 / 7 / 8 / 9 の Mali GPU 端末
- production build
- userdebug / eng build
- debuggable app
- non-debuggable app
- shell process
- `/dev/mali0` への direct access
- deprecated IOCTL の発行
- development-only IOCTL の発行
- profiling IOCTL の発行
- ordinary allowed IOCTL の発行
- Vulkan rendering
- OpenGL ES rendering
- Android GPU Inspector attach / capture
- Streamline Performance Analyzer profiling
- SELinux denial log の有無
- `avc: denied { ioctl }` の `ioctlcmd` / `scontext` / `tcontext` / `tclass`
- fallback behavior when IOCTL is denied
- app crash / error handling / feature disable path
- non-Mali GPU 端末での比較
- OEM opt-in 端末 / non-opt-in 端末での比較

### 調査の根拠

#### 公式ドキュメントの確認

2026-07-03 の確認に加え、2026-07-17 に公式ドキュメントの GPU syscall filtering セクションを再確認した。対象ページは 2026-07-14 UTC 更新として表示されていた。

確認した公式記述:

- Mali GPU の攻撃対象領域を堅牢化するため、非推奨または GPU 開発専用の Mali GPU IOCTL が製品版ビルドで拒否される。
- GPU profiling 用 IOCTL は、shell process または debuggable application に制限される。
- 詳細は SAC update のプラットフォーム単位の policy を参照する。
- 対象は Mali GPU を使う Pixel 端末で、具体的には Pixel 6〜9 である。
- Arm r54p2 release の `Documentation/ioctl-categories.rst` に IOCTL categorization がある。
- 正式に対応している graphics API、Vulkan、OpenGL には影響しない想定である。
- Streamline Performance Analyzer と Android GPU Inspector は影響しない想定。
- `/dev/mali0` に対する SELinux `avc: denied { ioctl }` が出た場合、影響を受けている可能性がある。
- 制限対象の IOCTL が必要な場合は不具合を報告し、`android-partner-security@google.com` を担当に指定する。

依頼文に記載された原文と適用条件の詳細について、公式本文との実質的な差は見つからなかった。

<a id="aosp-evidence-scope"></a>

#### AOSP証拠の範囲

Primary evidence:

- `platform/system/sepolicy`
  - `android-15.0.0_r36`
  - `android-16.0.0_r4`

Supplemental device evidence:

- `device/google/gs101`
- `device/google/gs201`
- `device/google/zuma`

Pixel device repos は `android-16.0.0_r4` tag が確認できなかったため、Pixel Mali device scope の補助 evidence として current checkout を確認した。tag 比較 evidence としては扱わない。

Public repository limitation:

- `vendor/arm/mali/gs101` / `vendor/arm/mali/valhall` は device makefile から参照されるが、今回確認した公開 AOSP URL では repository を取得できなかった。
- そのため、Mali IOCTL の具体的 category list、deprecated / development-only / profiling IOCTL の個別 command list は public AOSP evidence では未確認。

<a id="facts"></a>

#### 事実

<a id="android-16-sepolicy-mechanism"></a>

##### Android 16のSELinuxポリシーの仕組み

Android 16 `system/sepolicy/public/te_macros` には `set_xperm_filter(target_context, allowed_target, unpriv_ioctls, restricted_ioctls, instrumentation_ioctls)` が追加されている。

この macro は次を行う。

- `allowxperm appdomain <target_context>:chr_file ioctl { unpriv_ioctls }`
- `neverallowxperm { appdomain -<allowed_target> } <target_context>:chr_file ioctl { restricted_ioctls }`
- `<allowed_target>` には restricted IOCTL を許可する
- instrumentation IOCTL は `<allowed_target>`, `runas_app`, `shell` に許可する
- `appdomain -<allowed_target> -runas_app -shell` には instrumentation IOCTL を `neverallowxperm` で禁止する

Macro comment は `instrumentation_ioctls` を development 用 IOCTL と説明し、shell または debuggable applications から許可されると説明している。

Reviewed source:

- `system/sepolicy/public/te_macros`
  - `set_xperm_filter(...)`

<a id="android-15-baseline"></a>

##### Android 15の基準動作

`android-15.0.0_r36` の `system/sepolicy/public/te_macros` には `set_xperm_filter` は存在しない。

Android 15 / Android 16 の `private/app.te` はどちらも appdomain に `gpu_device:chr_file rw_file_perms` を許可している。

解釈:

- GPU device への通常アクセス許可そのものを Android 16 で完全に取り除く変更ではない。
- Android 16 では xperm filter mechanism により、device/vendor policy が特定 IOCTL command を allow / deny できるようになっている。

<a id="pixel-mali-device-evidence"></a>

##### Mali GPU搭載Pixel端末に関する根拠

Pixel Tensor device repos の current checkout では、Mali stack の採用が確認できる。

`device/google/gs101/device.mk`:

- `TARGET_USES_VULKAN = true`
- `vendor/arm/mali/gs101`
- `libGLES_mali`
- `vulkan.mali`
- `ro.hardware.vulkan=mali`
- `ro.hardware.egl = mali`
- `graphics.gpu.profiler.support=true`

`device/google/gs201/device.mk`:

- `vendor/arm/mali/valhall`
- `libGLES_mali`
- `vulkan.mali`
- `ro.hardware.egl = mali`
- `ro.hardware.vulkan = mali`
- `graphics.gpu.profiler.support=true`

`device/google/zuma/device.mk`:

- `vendor/arm/mali/valhall`
- `libGLES_mali`
- `vulkan.mali`
- `ro.hardware.egl=mali`
- `ro.hardware.vulkan=mali`
- `graphics.gpu.profiler.support=true`

各 device repo の ueventd rc は `/dev/mali0` を定義している。

- `device/google/gs101/conf/ueventd.gs101.rc`: `/dev/mali0 0666 system system`
- `device/google/gs201/conf/ueventd.gs201.rc`: `/dev/mali0 0666 system system`
- `device/google/zuma/conf/ueventd.zuma.rc`: `/dev/mali0 0666 system system`

この evidence は公式文書の Pixel Mali device scope と `/dev/mali0` denial 例に整合する。

<a id="supported-graphics-apis"></a>

##### 対応するグラフィックスAPI

Pixel device makefiles は `libGLES_mali` と `vulkan.mali` を package に含め、Vulkan / OpenGL ES capability XML を copy している。公式文書は supported graphics APIs は影響しないと述べる。

Public AOSP evidence からは、Vulkan / OpenGL API call path が blocked IOCTL list とどのように切り分けられているかまでは確認できなかった。ただし `set_xperm_filter` の設計上、`unpriv_ioctls` を allow し、restricted / instrumentation IOCTL だけを制限する構造であるため、通常 graphics API に必要な IOCTL は unprivileged / allowed category に含める前提の policy と解釈できる。

<a id="selinux-denial-signal"></a>

##### SELinuxによる拒否を示す情報

公式文書の denial 例は次の形である。

- `{ ioctl }`
- `path="/dev/mali0"`
- `tcontext=u:object_r:gpu_device:s0`
- `tclass=chr_file`
- `scontext=u:r:untrusted_app_25:...`
- `ioctlcmd=...`

AOSP根拠:

- `gpu_device` は `system/sepolicy/public/device.te` で `dev_type` として定義される。
- appdomain は GPU device に file permission を持つが、Android 16 の xperm filter mechanism で IOCTL command 単位の allow / deny が可能。

<a id="compat-framework--targetsdkversion"></a>

##### 互換性フレームワークとtargetSdkVersion

公式 compat framework changes ページでは、GPU syscall filtering に対応する Change ID は確認できなかった。

AOSP public evidence でも、targetSdkVersion 36 を直接確認する app compat gate は見つからなかった。`set_xperm_filter` の comment には allowed_target について「allowlist of services, or gating by a target SDK」と書かれているが、今回確認できた public repos では Pixel Mali policy の具体的 invocation が未確認であり、実際に target SDK gate が使われている証拠はない。

<a id="observations"></a>

#### 観察

<a id="これは-targetsdkversion-gated-app-behavior-ではなく-platform-policy-hardening"></a>

##### targetSdkVersion条件によるアプリ動作変更ではなく、プラットフォームのポリシー強化

公式文書も AOSP evidence も、targetSdkVersion 36 以上に限定する直接 gate を示していない。実質条件は次の組み合わせである。

- Android 16 以上の production build
- Pixel 6-9 など Mali GPU device
- GPU syscall filtering policy が組み込まれている device build
- app process から `/dev/mali0` に direct IOCTL を発行する
- IOCTL が restricted または instrumentation category に該当する

そのため primary classification は `OS_UPDATE_ALL_APPS` とする。ただし、すべての Android 16 devices / all apps に広く影響するという意味ではなく、「targetSdkVersion に依存しない OS / device policy change」としての分類である。

<a id="shell--debuggable-app-exception"></a>

##### シェルとデバッグ可能アプリの例外

`set_xperm_filter` は instrumentation IOCTL を `{ allowed_target runas_app shell }` に許可し、その他 appdomain からは `neverallowxperm` で禁止する。`runas_app` は debuggable app と関連する domain であり、公式文書の「shell process or debuggable applications」に整合する。

<a id="production-build-condition"></a>

##### 製品ビルドの条件

公式文書は production builds で block と説明する。AOSP public macro 自体には build variant 条件はない。production / userdebug / eng の差は device/vendor policy の組み込み方、debug policy、または build configuration 側で表現される可能性があるが、今回の public evidence では具体的な Mali policy invocation が未確認である。

<a id="pixel-mali-scope"></a>

##### Mali GPU搭載Pixel端末の対象範囲

Pixel device repos は Mali driver / EGL / Vulkan stack と `/dev/mali0` を示すため、公式の Pixel 6-9 scope と整合する。Pixel 9 については public repo 名と product mapping の完全な tag evidence は確認できていないが、公式文書を根拠として Pixel 6-9 を対象 scope とする。

<a id="non-mali--non-pixel"></a>

##### Mali以外のGPU・Pixel以外の端末

公式文書は Pixel devices using the Mali GPU と明記している。AOSP public evidence では Adreno など non-Mali GPU への適用は確認していない。OEM が同様の policy を opt-in / vendor policy として組み込む可能性はあるが、今回の evidence では device-specific と扱う。

<a id="hypotheses"></a>

#### 仮説

- Pixel production build では vendor/arm/mali 側の policy が `set_xperm_filter(gpu_device, ...)` を呼び、Arm r54p2 の IOCTL categorization に従って unprivileged / restricted / instrumentation IOCTL を分類している可能性が高い。
- Vulkan / OpenGL / EGL が影響しないのは、これらの supported API path が unprivileged / allowed IOCTL のみを使うよう分類されているためと推測される。
- Android GPU Inspector / Streamline Performance Analyzer が影響しないのは、shell または debuggable app / profiling path が instrumentation IOCTL を許可される設計のためと推測される。

これらは公式文書と `set_xperm_filter` macro からの推論であり、具体的な Mali vendor policy / Arm r54p2 `ioctl-categories.rst` / 実機 denial で確認すべきである。

### 調査情報と参照

#### 調査メタデータ

- Android バージョン: Android 16
- バージョンディレクトリ: `android16`
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 以前の targetSdkVersion: 35
- 対象 targetSdkVersion: 36
- Behavior Change セクション: GPU syscall filtering
- 公式ドキュメント URL: https://developer.android.com/about/versions/16/behavior-changes-16#gpu-syscall-filtering
- カメラアプリの PM 向け概要: [BC-014 GPU syscall filtering - PM向け概要](../../../app-reports/wireless-camera-companion/details/bc-014-gpu-syscall-filtering-pm-overview.md)
- 公式ドキュメントの分類: Security
- 適用条件分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium


Confidence の注記: 公式文書は、Pixel の Mali GPU、製品版ビルド、プラットフォーム単位の policy を対象としており、targetSdkVersion の gate は示していない。公開されている AOSP の `system/sepolicy` では IOCTL xperm filter mechanism を確認できたが、Pixel Mali 用の具体的な IOCTL 分類、allowlist、denylist は公開 checkout 内で確認できなかった。そのため Confidence は Medium とする。

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date"></a>

##### 調査日

- 2026-08-22

<a id="公式ドキュメント再確認original-documentation-recheck"></a>

##### 公式ドキュメント再確認

- Android 16 の all-apps / target Behavior Change ページを再取得し、このレポートが参照する公式 section の掲載と適用範囲を再確認した。
- 公式ページの最終更新表示: all-apps: 2026-08-14 UTC / target: 2026-08-17 UTC。
- Android 16 compat framework 一覧も 2026-08-22 に再取得した。
- 既存の引用は短い要約として扱い、適用条件は公式ページ種別と AOSP gate の両方で再評価した。

<a id="aosp-証拠ワークスペースaosp-evidence-workspaces"></a>

##### AOSP 証拠ワークスペース


###### `platform/system/sepolicy`

- AOSPプロジェクト: `platform/system/sepolicy`
- 公式リモートURL: `https://android.googlesource.com/platform/system/sepolicy`
- チェックアウト先: `tmp/aosp-checkouts/sepolicy/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `e4a36f4174b17bbab9dc043f4a65dc8d87377290`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `43e4494a5a78317819dcc2766a11927c12ef3dfd`
- 比較コマンド: `git -C tmp/aosp-checkouts/sepolicy diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


<a id="ソース文脈差分解釈の再確認source-context-reviewed--diff-interpretation"></a>

##### ソース文脈・差分解釈の再確認

- 各 official remote で Android 15 / 16 の最新通常リリースタグが `android-15.0.0_r36` / `android-16.0.0_r4` のままであることを確認した。
- 上表の project-level `--name-only` 比較を再実行し、既存本文の path / symbol 別 source context、gate、追加・削除・条件変更・既定値変更・差分なしの解釈を再確認した。
- タグと解決済み commit が既存調査の比較対象から変わっていないため、本文の evidence record を別タグへ機械的に置換していない。
- 実機 Observed は新規実施していない。既存の「未実施」「未確認」および不足根拠はそのまま維持した。

<a id="事実facts"></a>

##### 事実

- `android-15.0.0_r36` と `android-16.0.0_r4` は 2026-08-22 時点の最新通常リリースタグである。
- 上表に再検証時の working tree 状態を記録し、official remote、両タグ、解決済み commit を確認した。展開中または dirty の working tree は根拠に使用していない。
- 公式 section と AOSP evidence の比較 pair は一致している。

<a id="観察observations"></a>

##### 観察

- 最新タグが変わっていないため、今回の再検証で既存の source diff 解釈を変更する新しい AOSP tag evidence は生じなかった。
- report 内に残る Medium / Low confidence、OEM / Mainline / QPR 条件、未確認の module enforcement は解消したものとして扱わない。

<a id="仮説hypotheses"></a>

##### 仮説

- 新しい仮説は追加しない。既存本文で仮説または可能性として記載した事項は、実機・製品 build・未確認 module の evidence が得られるまで事実へ昇格しない。

<a id="結論conclusions"></a>

##### 調査上の結論

- 既存本文の主分類、confidence、対応候補を維持する。既存の不足根拠がある場合はその制約も維持する。
- 全件再検証の横断記録は [`android16/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/target/security/gpu-syscall-filtering-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

#### 主な根拠

- Android 16 `system/sepolicy` に `set_xperm_filter(...)` macro が追加されている。
- macro は appdomain に対し、権限を必要としない IOCTL を許可し、制限対象の IOCTL を拒否する。また、instrumentation 用 IOCTL は shell / `runas_app` / allowlist の対象に限定する。
- Android 15 tag には `set_xperm_filter` は見つからない。
- Pixel `gs101`, `gs201`, `zuma` device repos は `libGLES_mali`, `vulkan.mali`, `/dev/mali0` を示す。
- 具体的な Mali IOCTL の分類一覧と、vendor policy から呼び出す箇所は、公開されている checkout では未確認である。

#### 期待される挙動

| 条件 | 期待される挙動 |
|---|---|
| Android 16 / Pixel Mali / targetSdkVersion 35 | 制限対象の IOCTL は拒否される可能性がある |
| Android 16 / Pixel Mali / targetSdkVersion 36 | targetSdkVersion 35 と同様 |
| Android 16 / debuggable app | profiling 用 IOCTL は許可される想定 |
| Android 16 / shell process | profiling 用 IOCTL は許可される想定 |
| Android 16 / non-debuggable app | profiling 用または制限対象の IOCTL は拒否される想定 |
| Vulkan / OpenGL | 公式文書上、影響なし |
| Mali 以外の GPU | 今回の公式な対象外 |

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](gpu-syscall-filtering.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
