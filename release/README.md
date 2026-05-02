# 离线人物抠图换背景工具

这是一个可在电脑本地离线运行的人物识别、抠图与背景替换程序。软件内置 **U²-Net** 与 **MODNet** 两种本地模型，图片处理过程不上传云端，不依赖联网服务。程序支持红色、蓝色、白色背景，也支持自定义颜色和上传背景图片。

## 一、主要功能

| 功能 | 说明 |
| --- | --- |
| 人物识别与抠图 | 使用本地 ONNX Runtime 调用 U²-Net 或 MODNet 模型，生成 alpha 蒙版。 |
| 红蓝白背景 | 适合证件照、报名照、资料照等常见场景。 |
| 自定义背景颜色 | 可通过颜色选择器设置任意背景颜色。 |
| 上传背景图 | 可导入本地背景图片，程序会自动等比填充并居中裁切。 |
| 结果预览 | 左侧显示原图，右侧显示替换背景后的结果。 |
| 保存结果 | 可保存普通 PNG/JPG 结果，也可保存透明 PNG 抠图。 |
| 离线部署 | 模型文件已放在本地 `models/` 目录，打包版本无需联网下载模型。 |

## 二、Linux 离线运行方式

本次交付的 `OfflineBackgroundReplacer_linux_x64.zip` 是 Linux x64 版本。解压后进入文件夹，运行：

```bash
./OfflineBackgroundReplacer
```

如果系统阻止执行，可先赋予执行权限：

```bash
chmod +x OfflineBackgroundReplacer
./OfflineBackgroundReplacer
```

> 注意：Linux 图形界面需要桌面环境。如果在无显示器服务器或纯命令行环境中运行，界面无法打开。

## 三、源码运行方式

如果需要在 Windows 或 macOS 上生成对应系统的可执行程序，请在目标系统上使用源码包构建。推荐 Python 3.10 或 Python 3.11。

```bash
pip install -r requirements.txt
python app.py
```

源码运行时，必须保证以下模型文件存在：

| 文件 | 位置 | 用途 |
| --- | --- | --- |
| `u2net.onnx` | `models/u2net.onnx` | U²-Net 抠图模型 |
| `modnet.onnx` | `models/modnet.onnx` | MODNet 人像抠图模型 |

## 四、Windows / macOS 打包方式

由于桌面可执行程序通常需要在对应操作系统中打包，Windows 的 `.exe` 应在 Windows 电脑上构建，macOS 的 `.app` / `.dmg` 应在 macOS 电脑上构建。进入源码目录后执行：

```bash
pip install -r requirements.txt
pyinstaller --noconfirm --onedir --name OfflineBackgroundReplacer --add-data "models;models" app.py
```

macOS / Linux 的 `--add-data` 分隔符通常为冒号：

```bash
pyinstaller --noconfirm --onedir --name OfflineBackgroundReplacer --add-data "models:models" app.py
```

打包完成后，程序位于 `dist/OfflineBackgroundReplacer/` 目录。将整个目录复制到离线电脑即可运行。

## 五、模型选择建议

| 模型 | 适用场景 | 特点 |
| --- | --- | --- |
| MODNet | 人像、证件照、半身照 | 速度较快，头发边缘通常更自然。 |
| U²-Net | 通用人物或显著目标 | 泛化能力较强，但模型较大、速度较慢。 |

## 六、命令行批处理

除图形界面外，源码还提供 `cli.py`，可用于批处理：

```bash
python cli.py input.jpg output.png --model MODNet --background-type color --color "#FFFFFF"
python cli.py input.jpg output.png --model U2NET --background-type image --background-image bg.jpg
```

## 七、离线与隐私说明

本程序没有调用云端 AI 服务，所有识别、抠图、合成步骤均在本地完成。使用打包版本时，模型文件已随程序一起携带，不需要联网下载。

## 八、已知限制

当前交付环境为 Linux，因此可直接运行的桌面包是 Linux x64 版本。如果你需要 Windows `.exe` 或 macOS `.dmg`，需要在对应操作系统上按本文说明重新打包，或提供对应系统环境后继续生成目标安装包。
