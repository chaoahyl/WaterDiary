# 数据逻辑测试

不构建、安装或启动 iOS App。测试脚本直接读取 `Models/WaterModels.swift` 和 `Stores/WaterStore.swift`，临时去掉 Combine 导入和观察标记，用 Swift Foundation 执行 39 项检查。临时文件和独立的 UserDefaults 测试数据会在结束后清理。

安装了 Swift 的环境：

```powershell
python Tests/run_model_tests.py
```

使用已有的 Ubuntu WSL Swift 工具链：

```powershell
python Tests/run_model_tests.py --wsl Ubuntu
```

覆盖新增、输入范围、未来时间校验、修改、移动日期、删除、每日统计、目标快照、重新加载、连续达标、跨天、夏令时和损坏数据保护。Combine 通知与页面交互需要后续真机验证。

## KXBuild 工具链的头文件目录

KXBuild 的 Linux Swift 工具链把 `os`、`dispatch` 等头文件目录改名为 `os_org`、`dispatch_org`（编 iOS App 时改用苹果 SDK 的头文件）。在 Linux / WSL 上直接运行 `python3 Tests/run_model_tests.py` 时，脚本会发现这些 `*_org` 目录，在本次测试的临时目录里建好同名软链接并自动加上 `-Xcc -I`，不修改工具链原文件，测试结束后一起清理。其他 Swift 工具链没有这些目录，脚本不做任何处理。

## Swift 类型检查

全部生产 Swift 文件可执行 iOS 15 目标的 `swiftc -typecheck` 检查，不生成 App。进入已安装 KXBuild 工具链的 Bash 环境，切换到项目根目录，设置自己的 `KXBUILD_ROOT` 后执行：

```bash
# 先设置 KXBUILD_ROOT 为自己的 KXBuild 安装目录，并确保 swiftc 在 PATH 中。
: "${KXBUILD_ROOT:?请先设置 KXBuild 安装目录}"
find WaterDiary -name '*.swift' -print0 | xargs -0 swiftc \
    -typecheck -parse-as-library -swift-version 5 \
    -target arm64-apple-ios15.0 \
    -sdk "$KXBUILD_ROOT/Developer/Platforms/iPhoneOS.platform/Developer/SDKs/iPhoneOS.sdk" \
    -module-cache-path /tmp/waterdiary-ios-typecheck \
    -load-plugin-executable "$KXBUILD_ROOT/bin/SwiftUIMacros-tool#SwiftUIMacros"
```

SDK 与宏插件的位置按实际 KXBuild 安装版本调整。这些命令是操作示例，不能代替各使用者在自己环境中的检查结果。
