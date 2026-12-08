<a id="gpu-syscall-filtering---1ページ要約"></a>

# GPUシステムコールの制限 - 1ページ要約

## 結論

Android 16 の GPU syscall filtering は、Mali GPU の非推奨、開発専用、profiling 用の IOCTL を製品版ビルドで制限する、プラットフォーム単位のセキュリティ強化である。公式に示されている対象は Mali GPU を使う Pixel 端末で、具体的には Pixel 6〜9 である。

通常の Vulkan / OpenGL 利用には影響しないと説明されている。影響が疑われるのは、アプリや native library が `/dev/mali0` に対して IOCTL を直接発行している場合である。

カメラアプリ向けの変更概要、用語、影響予測、調査方法は [BC-014 GPU syscall filtering - PM向け概要](../../../app-reports/wireless-camera-companion/details/bc-014-gpu-syscall-filtering-pm-overview.md) を参照する。

Mali は Arm が設計し、SoC または端末メーカーがチップへ組み込む GPU IP の名称である。通常のアプリは Mali を直接操作せず、`app -> Vulkan / OpenGL ES / EGL -> userspace driver -> /dev/mali0 kernel driver -> GPU` という正式に対応している経路を使う。今回の filtering は GPU へのアクセスや `ioctl` 全体を止めるものではなく、非推奨、開発専用、profiling 用などの IOCTL command を分類ごとに制限する。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

## 必要な対応

- Mali IOCTL を直接使用していないか、native code、同梱 SDK、middleware を確認する。
- Pixel 6〜9 / Android 16 の製品版ビルドで SELinux 拒否ログを確認する。
- 拒否ログの `ioctlcmd`、`scontext`、`tcontext`、`tclass`、パッケージ名を記録する。
- 正式に対応しているグラフィックス API で代替できる場合は、Vulkan / OpenGL / EGL 経由へ移行する。
- 制限対象の IOCTL が必要な場合は不具合を報告し、`android-partner-security@google.com` を担当に指定する。

簡易確認:

```bash
rg -n -i '/dev/mali0|ioctl\s*\(|mali|gpu_device' <native-source-or-sdk-directory>
rg -a -n -i '/dev/mali0|mali' <directory-containing-so-files>

adb shell getprop ro.product.model
adb shell getprop ro.build.version.release
adb shell getprop ro.build.type
adb logcat -c
# release app で対象操作を実行
adb logcat -d | rg 'avc: denied.*ioctl|/dev/mali0|gpu_device'
```

debuggable app では profiling / instrumentation 用 IOCTL が許可される可能性があるため、non-debuggable の製品版ビルドを必ず含める。拒否ログが出た場合は、Android 15 / 16、targetSdkVersion 35 / 36、debug / release、通常のグラフィックス API / native 機能による直接アクセスを比較する。そのうえで、クラッシュ、機能停止、安全な代替処理への切り替え、診断ログだけの失敗のどれに該当するかまで確認する。詳細手順は [主レポートの「確認方法」](../../../behavior-changes/target/security/gpu-syscall-filtering.md#確認方法)を参照する。

## 対象条件

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- 実際に影響する条件:
  - Android 16 以上
  - Pixel 6〜9 などの Mali GPU 搭載端末
  - 製品版ビルド
  - アプリプロセスから `/dev/mali0` に IOCTL を直接発行する
  - 非推奨、開発専用、profiling 用のいずれかの IOCTL に該当する
- targetSdkVersion の条件なし:
  - 公開されている AOSP 根拠では、targetSdkVersion 36 の gate は確認できなかった。
  - targetSdkVersion 35 / 36 のどちらでも、該当する端末、policy、IOCTL の条件を満たせば影響する可能性がある。

### 顧客影響

通常のゲームやグラフィックスアプリが、正式に対応している Vulkan / OpenGL ES API だけを使っている場合、影響は想定されない。

要注意:

- `/dev/mali0` を直接開き、`ioctl` を呼び出す
- 独自の GPU middleware、profiling、tracing、診断、ベンチマーク用ツールを含む
- 製品版アプリで GPU profiling 用 IOCTL を使う
- 不正対策やベンダー固有の GPU アクセスコードがある

主な診断情報は、次の SELinux 拒否ログである。

`avc: denied { ioctl } ... path="/dev/mali0" ... tcontext=u:object_r:gpu_device:s0 tclass=chr_file`

## 検証と未確認

- 具体的なMaliベンダーポリシー、ArmのIOCTL分類資料、実機の拒否結果による照合が原調査の追加確認事項である。拒否ログだけで、対象アプリの機能障害が発生したとは判断しない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/security/gpu-syscall-filtering.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/security/gpu-syscall-filtering.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/security/gpu-syscall-filtering.md#要約の補足記録)を参照する。

<a id="人間の判断欄"></a>

### 所有者の判断

- 最終優先度: 人間が判断する
- 最終影響度: 人間が判断する
- リリース判断への影響: 人間が判断する
- 顧客通知の優先度: 人間が判断する
- 管理者の判断 / 次の対応: 人間が判断する
