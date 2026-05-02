# GitHub 自动构建 macOS DMG 逐步教程

作者：**Manus AI**

这份教程会教你把项目放到 GitHub，然后让 GitHub 自动生成 macOS 的 `.dmg` 安装包。你不需要自己买 Mac 电脑，也不需要自己安装 Xcode；构建会在 GitHub 的 macOS 运行环境中完成。GitHub Actions 支持在仓库发生推送时自动运行工作流，也支持手动点击运行；生成后的文件可以通过构建产物下载。[1] [2]

## 一、你最终要得到什么

完成后，你会在 GitHub 页面下载到这个文件：

```text
OfflineBackgroundReplacer_macos.dmg
```

这个 `.dmg` 就是 macOS 安装包。打开后，把里面的 `OfflineBackgroundReplacer.app` 拖到 `Applications` 文件夹即可安装。

| 目标 | 说明 |
| --- | --- |
| 仓库 | 存放离线人物识别换背景程序源码。 |
| GitHub Actions | 自动在 macOS 环境中打包。 |
| 结果文件 | `OfflineBackgroundReplacer_macos.dmg`。 |
| 适用人群 | 不会本地打包、希望直接用 GitHub 云端构建的人。 |

## 二、第一步：下载我给你的源码包

请先下载附件里的这个文件：

```text
offline-background-replacer-git-source.zip
```

把它解压到你的电脑桌面，解压后你会看到类似这些文件：

```text
app.py
matting_core.py
requirements.txt
scripts/
.github/
README.md
```

如果你看到 `.github/workflows/build-macos-dmg.yml`，说明自动构建 DMG 的配置已经在里面。

## 三、第二步：在 GitHub 创建一个空仓库

打开 [GitHub](https://github.com)，登录你的账号 `z574926542-cmyk`。然后按下面步骤操作。

| 步骤 | 操作 |
| --- | --- |
| 1 | 点击右上角的 `+`。 |
| 2 | 选择 `New repository`。 |
| 3 | Repository name 填：`offline-background-replacer`。 |
| 4 | 选择 `Private` 或 `Public`，建议选 `Private`。 |
| 5 | 不要勾选 `Add a README file`。 |
| 6 | 点击 `Create repository`。 |

创建完成后，GitHub 会显示一个仓库地址，格式大概是：

```text
https://github.com/z574926542-cmyk/offline-background-replacer.git
```

> 注意：如果你创建仓库时勾选了 README，也能用，但后面上传时可能会多一步合并。为了最简单，建议创建空仓库。

## 四、第三步：把源码上传到 GitHub

如果你不熟悉命令行，最简单的方法是直接在网页上传。

进入你刚创建的空仓库页面后，点击页面里的：

```text
uploading an existing file
```

然后把解压后的所有文件和文件夹拖进去。需要特别确认这些目录也被上传：

| 必须上传的文件或目录 | 用途 |
| --- | --- |
| `.github/workflows/build-macos-dmg.yml` | 让 GitHub 自动构建 `.dmg`。 |
| `scripts/build_macos_dmg.sh` | 真正执行 macOS 打包。 |
| `scripts/download_models.py` | 构建时自动下载 U²-Net 和 MODNet 模型。 |
| `app.py` | 软件图形界面入口。 |
| `matting_core.py` | 人物抠图和换背景核心逻辑。 |
| `requirements.txt` | Python 依赖列表。 |

拖进去后，页面底部会有 `Commit changes`。你直接点击它即可。

## 五、第四步：等待 GitHub 自动构建 DMG

上传完成后，点击仓库上方的 `Actions` 标签。你会看到一个工作流：

```text
Build macOS DMG
```

它通常会自动开始运行。如果没有自动开始，你可以这样手动运行：

| 步骤 | 操作 |
| --- | --- |
| 1 | 点击 `Actions`。 |
| 2 | 左侧选择 `Build macOS DMG`。 |
| 3 | 点击右侧或上方的 `Run workflow`。 |
| 4 | 分支选择 `main`。 |
| 5 | 再点击绿色的 `Run workflow`。 |

构建过程可能需要几分钟，因为它需要安装依赖、下载本地模型并打包应用。

## 六、第五步：下载生成的 DMG 文件

当 `Build macOS DMG` 显示绿色对勾后，点进去。拉到页面下面，你会看到 `Artifacts`，里面有：

```text
OfflineBackgroundReplacer-macos-dmg
```

点击下载后会得到一个压缩包。解压它，里面就是：

```text
OfflineBackgroundReplacer_macos.dmg
```

这就是你要的 macOS 安装包。

## 七、如果构建失败，先看这几个地方

如果 Actions 显示红色叉号，不要慌。点进去查看失败日志，重点看下面几类问题。

| 错误位置 | 常见原因 | 解决方法 |
| --- | --- | --- |
| `download_models.py` | 网络下载模型失败。 | 重新点击 `Run workflow`，一般重试即可。 |
| `pip install` | Python 依赖安装失败。 | 重新运行；如果多次失败，把日志发给我。 |
| `pyinstaller` | 打包失败。 | 确认 `app.py`、`matting_core.py`、`models` 路径没有被改坏。 |
| `upload-artifact` | 没有找到 `.dmg`。 | 说明前面的 DMG 生成失败，需要看 `Build DMG` 日志。 |

## 八、我已经为你准备好的 GitHub 构建文件

你的项目里已经增加了两个关键文件：

| 文件 | 作用 |
| --- | --- |
| `.github/workflows/build-macos-dmg.yml` | 告诉 GitHub 使用 macOS 机器构建 DMG，并把结果上传为 Artifacts。 |
| `scripts/build_macos_dmg.sh` | 安装依赖、下载模型、用 PyInstaller 生成 `.app`，再用 `hdiutil` 生成 `.dmg`。 |

其中 `hdiutil` 是 macOS 系统自带的磁盘镜像工具，可以把 `.app` 和 `Applications` 快捷方式打包成 `.dmg`。PyInstaller 用来把 Python 程序打包成可执行的 macOS 应用。[3] [4]

## 九、如果你会用命令行，也可以这样上传

如果你电脑安装了 Git，也可以打开终端，进入解压后的项目目录，然后执行：

```bash
git init
git branch -M main
git add .
git commit -m "Initial macOS DMG build setup"
git remote add origin https://github.com/z574926542-cmyk/offline-background-replacer.git
git push -u origin main
```

推送成功后，回到 GitHub 的 `Actions` 页面等待构建即可。

## 十、最简单总结

你只需要按这个顺序做：

| 顺序 | 操作 |
| --- | --- |
| 1 | 下载 `offline-background-replacer-git-source.zip`。 |
| 2 | 在 GitHub 创建空仓库 `offline-background-replacer`。 |
| 3 | 把源码包解压后的全部文件拖到 GitHub 仓库网页上传。 |
| 4 | 进入 `Actions`，等待或手动运行 `Build macOS DMG`。 |
| 5 | 构建成功后，在 `Artifacts` 下载 `OfflineBackgroundReplacer-macos-dmg`。 |
| 6 | 解压得到 `OfflineBackgroundReplacer_macos.dmg`。 |

> 如果你卡在任何一步，直接把当前页面截图或错误文字发给我，我可以继续带你做下一步。

## References

[1]: https://docs.github.com/en/actions "GitHub Docs: GitHub Actions documentation"
[2]: https://docs.github.com/en/actions/using-workflows/manually-running-a-workflow "GitHub Docs: Manually running a workflow"
[3]: https://pyinstaller.org/en/stable/ "PyInstaller Manual"
[4]: https://keith.github.io/xcode-man-pages/hdiutil.1.html "hdiutil Manual Page"
