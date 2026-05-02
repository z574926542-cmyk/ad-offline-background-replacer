# Git 部署说明

本文档用于将 **OfflineBackgroundReplacer** 作为 Git 项目部署。仓库默认不提交 `.onnx` 大模型文件，而是在构建阶段通过 `scripts/download_models.py` 下载模型。模型下载完成后，程序可完全离线运行。

## 一、推荐仓库结构

| 路径 | 说明 |
| --- | --- |
| `app.py` | 桌面图形界面入口。 |
| `matting_core.py` | U²-Net 与 MODNet 的本地 ONNX 推理及背景合成核心逻辑。 |
| `cli.py` | 命令行批处理入口。 |
| `scripts/download_models.py` | 下载 `models/u2net.onnx` 与 `models/modnet.onnx`。 |
| `scripts/build_linux.sh` | Linux 一键构建离线程序包。 |
| `.github/workflows/build-linux.yml` | GitHub Actions 构建配置。 |
| `models/.gitkeep` | 保留模型目录；真实 `.onnx` 文件不进入普通 Git。 |

## 二、本地克隆部署

在目标电脑上执行以下命令即可完成源码运行：

```bash
git clone <你的仓库地址> OfflineBackgroundReplacer
cd OfflineBackgroundReplacer
python3 -m pip install -r requirements.txt
python3 scripts/download_models.py
python3 app.py
```

如果需要打包为 Linux 离线运行包，可执行：

```bash
chmod +x scripts/build_linux.sh
./scripts/build_linux.sh
```

构建完成后，压缩包会生成到：

```text
release/OfflineBackgroundReplacer_linux_x64.zip
```

## 三、GitHub Actions 构建

仓库已包含 `.github/workflows/build-linux.yml`。推送 `v*` 标签或手动触发工作流后，GitHub Actions 会自动安装依赖、下载模型、执行 PyInstaller，并上传 Linux 离线程序包 Artifact。

```bash
git tag v1.0.0
git push origin v1.0.0
```

## 四、推送远程仓库

如果你已经创建了远程仓库，可执行：

```bash
git remote add origin <你的仓库地址>
git branch -M main
git push -u origin main
```

如果远程仓库需要登录，请在浏览器或终端中完成 GitHub、Gitee 或 GitLab 授权后再推送。

## 五、关于大模型文件

普通 Git 平台通常不适合直接提交上百 MB 的模型文件。当前仓库采用“源码进 Git、模型构建时下载”的方式。如果你希望模型也随 Git 管理，应启用 Git LFS，并将 `models/*.onnx` 改为 LFS 跟踪文件。

```bash
git lfs install
git lfs track "models/*.onnx"
git add .gitattributes models/*.onnx
git commit -m "Add ONNX models via Git LFS"
```

这种方式适合私有仓库或企业内网部署；如果目标平台没有启用 Git LFS，建议继续使用当前脚本下载模型的方案。
