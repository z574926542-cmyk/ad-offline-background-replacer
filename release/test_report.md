# 测试报告

## 测试环境

| 项目 | 内容 |
| --- | --- |
| 操作系统 | Ubuntu 22.04 x86_64 |
| Python | 3.11 |
| 推理后端 | ONNX Runtime CPUExecutionProvider |
| 打包方式 | PyInstaller onedir |

## 已完成测试

| 测试项 | 结果 |
| --- | --- |
| U²-Net ONNX 模型加载 | 通过 |
| MODNet ONNX 模型加载 | 通过 |
| MODNet 红色背景替换 | 通过，输出 `assets/test_modnet_red.png` |
| U²-Net 蓝色背景替换 | 通过，输出 `assets/test_u2net_blue.png` |
| 核心模块语法检查 | 通过 |
| GUI 源码语法检查 | 通过 |
| Linux 离线程序打包 | 通过 |
| 压缩包完整性校验 | 通过 |

## 说明

当前沙盒环境没有真实桌面显示器，因此未进行人工点击式 GUI 预览测试；但 Tkinter 依赖已安装并被 PyInstaller 正确收集，核心推理流程、模型文件和压缩包完整性均已验证。
