# 使用 GitHub API 令牌自动上传项目并构建 macOS DMG 教程

作者：**Manus AI**

这份教程按你的 GitHub 账户 `z574926542-cmyk` 编写。它适合你想用“API 代码/令牌”的方式来创建仓库、上传项目，并让 GitHub 自动构建 macOS `.dmg` 安装包。整个流程的结果是：GitHub Actions 会生成 `OfflineBackgroundReplacer_macos.dmg`，你可以直接下载使用。

> **重要安全提醒**：GitHub Token 相当于账号钥匙。不要把 Token 发到公开网页、GitHub 仓库、朋友圈或群聊。你可以在自己电脑终端里粘贴使用；如果后续你让我代操作，请只在你信任的安全环境中提供，并在操作完成后立刻删除或撤销该 Token。

## 一、你要准备的东西

开始前，你需要准备一个 GitHub Token、一个源码压缩包，以及一个能运行 Git 命令的电脑。GitHub 官方推荐使用个人访问令牌进行 API 或命令行认证；Fine-grained personal access token 可以精确控制仓库和权限范围。[1] [2]

| 准备项 | 说明 | 你需要做什么 |
| --- | --- | --- |
| GitHub 账号 | 你的账号是 `z574926542-cmyk`。 | 登录 GitHub。 |
| GitHub Token | 用来通过 API 创建仓库、推送代码。 | 按第二部分创建。 |
| 源码包 | 我已准备：`offline-background-replacer-git-source.zip`。 | 下载并解压。 |
| Git | 用来上传项目文件。 | Windows 可安装 Git for Windows，macOS 通常可通过命令安装。 |
| GitHub Actions | GitHub 自动构建 `.dmg`。 | 上传后自动运行。 |

## 二、创建 GitHub Token

打开这个页面：

```text
https://github.com/settings/tokens?type=beta
```

然后按下面步骤创建 Fine-grained token。

| 步骤 | 页面操作 |
| --- | --- |
| 1 | 点击 `Generate new token`。 |
| 2 | `Token name` 填：`build-dmg-token`。 |
| 3 | `Expiration` 建议选 `7 days` 或 `30 days`，不要长期有效。 |
| 4 | `Resource owner` 选择 `z574926542-cmyk`。 |
| 5 | `Repository access` 可先选 `All repositories`；如果你已经有仓库，也可以只选目标仓库。 |
| 6 | 在 `Repository permissions` 里设置 `Contents: Read and write`、`Actions: Read and write`、`Workflows: Read and write`、`Metadata: Read-only`。 |
| 7 | 点击 `Generate token`。 |
| 8 | 复制生成的 Token，通常以 `github_pat_` 开头。 |

如果 Fine-grained token 不好用，也可以用 Classic token。Classic token 页面是：

```text
https://github.com/settings/tokens
```

Classic token 至少勾选 `repo` 和 `workflow` 权限。GitHub 对 Actions 工作流文件有单独权限要求；如果 Token 没有 `workflow` 相关权限，上传 `.github/workflows/*.yml` 时可能会失败。[3]

## 三、解压源码包

请下载我给你的附件：

```text
offline-background-replacer-git-source.zip
```

解压后进入项目目录。你必须能看到这些文件：

| 文件或目录 | 作用 |
| --- | --- |
| `.github/workflows/build-macos-dmg.yml` | GitHub 自动构建 DMG 的配置。 |
| `scripts/build_macos_dmg.sh` | macOS 打包脚本。 |
| `scripts/download_models.py` | 自动下载 U²-Net 和 MODNet 模型。 |
| `app.py` | 软件主界面。 |
| `matting_core.py` | 抠图与换背景核心逻辑。 |
| `requirements.txt` | Python 依赖。 |

## 四、方法 A：最推荐，使用 GitHub CLI 加 Token 一键创建并推送

这个方法最简单。你只需要安装 GitHub CLI，然后把 Token 输入进去。GitHub CLI 支持使用 `gh auth login --with-token` 从标准输入读取 Token。[4]

### 4.1 安装 GitHub CLI

如果你是 macOS，可在终端执行：

```bash
brew install gh git
```

如果你是 Windows，请安装：

```text
https://git-scm.com/download/win
https://cli.github.com/
```

### 4.2 在项目目录打开终端

进入解压后的源码目录。例如 macOS：

```bash
cd ~/Downloads/offline-background-replacer-git-source
```

如果你的目录名字不同，请把路径改成你的实际目录。

### 4.3 登录 GitHub CLI

把下面命令中的 `你的TOKEN粘贴到这里` 换成你刚生成的 Token：

```bash
echo "你的TOKEN粘贴到这里" | gh auth login --with-token
```

验证登录：

```bash
gh auth status
```

正常情况下会显示你已登录到 `z574926542-cmyk`。

### 4.4 创建私有仓库并推送代码

在源码目录执行：

```bash
git init
git branch -M main
git add .
git commit -m "Initial offline background replacer with macOS DMG build"
gh repo create z574926542-cmyk/offline-background-replacer --private --source=. --remote=origin --push
```

如果提示仓库已经存在，请改用下面命令：

```bash
git remote remove origin 2>/dev/null || true
git remote add origin https://github.com/z574926542-cmyk/offline-background-replacer.git
git push -u origin main
```

## 五、方法 B：纯 API 创建仓库，然后用 Git 推送

如果你更想用“API 代码”的形式，可以按这个方式。下面命令会调用 GitHub REST API 创建私有仓库。GitHub REST API 创建用户仓库的接口是 `POST /user/repos`。[5]

### 5.1 macOS / Linux 终端命令

先设置 Token。把 `你的TOKEN粘贴到这里` 改成你的真实 Token：

```bash
export GITHUB_TOKEN="你的TOKEN粘贴到这里"
export GITHUB_USER="z574926542-cmyk"
export REPO_NAME="offline-background-replacer"
```

创建私有仓库：

```bash
curl -L \
  -X POST \
  -H "Accept: application/vnd.github+json" \
  -H "Authorization: Bearer $GITHUB_TOKEN" \
  -H "X-GitHub-Api-Version: 2022-11-28" \
  https://api.github.com/user/repos \
  -d "{\"name\":\"$REPO_NAME\",\"private\":true}"
```

然后初始化并推送代码：

```bash
git init
git branch -M main
git add .
git commit -m "Initial offline background replacer with macOS DMG build"
git remote add origin "https://github.com/$GITHUB_USER/$REPO_NAME.git"
git push -u origin main
```

推送时如果要求用户名和密码，请这样填写：

| 提示 | 填什么 |
| --- | --- |
| Username | `z574926542-cmyk` |
| Password | 粘贴你的 GitHub Token，不是 GitHub 登录密码。 |

### 5.2 Windows PowerShell 命令

在解压后的项目目录打开 PowerShell，然后执行：

```powershell
$env:GITHUB_TOKEN="你的TOKEN粘贴到这里"
$env:GITHUB_USER="z574926542-cmyk"
$env:REPO_NAME="offline-background-replacer"
```

创建私有仓库：

```powershell
$body = @{ name=$env:REPO_NAME; private=$true } | ConvertTo-Json
Invoke-RestMethod `
  -Method Post `
  -Uri "https://api.github.com/user/repos" `
  -Headers @{ Authorization="Bearer $env:GITHUB_TOKEN"; Accept="application/vnd.github+json"; "X-GitHub-Api-Version"="2022-11-28" } `
  -Body $body
```

然后推送：

```powershell
git init
git branch -M main
git add .
git commit -m "Initial offline background replacer with macOS DMG build"
git remote add origin "https://github.com/$env:GITHUB_USER/$env:REPO_NAME.git"
git push -u origin main
```

推送时如果要求密码，粘贴 GitHub Token。

## 六、等待 GitHub 自动构建 DMG

推送完成后，打开这个地址：

```text
https://github.com/z574926542-cmyk/offline-background-replacer/actions
```

你应该能看到工作流：

```text
Build macOS DMG
```

如果它没有自动运行，请点击它，然后点击 `Run workflow`。GitHub Actions 支持手动运行带有 `workflow_dispatch` 的工作流。[2]

构建过程会做这些事：

| 构建步骤 | 说明 |
| --- | --- |
| Checkout repository | 拉取你的项目代码。 |
| Set up Python | 安装 Python 3.11。 |
| Build DMG | 安装依赖、下载模型、PyInstaller 打包、hdiutil 生成 DMG。 |
| Upload DMG artifact | 上传 `OfflineBackgroundReplacer_macos.dmg`。 |

## 七、下载 DMG 文件

构建成功后，绿色对勾会出现。点击这次构建记录，拉到页面底部，找到 `Artifacts`。下载：

```text
OfflineBackgroundReplacer-macos-dmg
```

下载后解压，里面就是：

```text
OfflineBackgroundReplacer_macos.dmg
```

双击 `.dmg`，把 `OfflineBackgroundReplacer.app` 拖到 `Applications` 文件夹即可。

## 八、常见错误和解决方法

| 错误提示 | 可能原因 | 解决方法 |
| --- | --- | --- |
| `Resource not accessible by personal access token` | Token 权限不够。 | 重新生成 Token，确保有 `Contents`、`Actions`、`Workflows` 写权限，或 Classic token 勾选 `repo` 和 `workflow`。 |
| `remote: Permission to ... denied` | 推送认证失败。 | Username 用 `z574926542-cmyk`，Password 用 Token。 |
| `repository already exists` | 仓库已经创建过。 | 不要再创建，直接 `git remote add origin` 后 `git push`。 |
| Actions 不运行 | 工作流文件没上传或被禁用。 | 检查 `.github/workflows/build-macos-dmg.yml` 是否存在，然后到 Actions 手动运行。 |
| DMG 构建失败 | 模型下载或依赖安装失败。 | 重新运行 workflow；如果连续失败，把失败日志发给我。 |

## 九、最短版操作命令

如果你已经装好 `gh`，并且当前终端在源码目录里，直接执行下面这组命令即可。只需要改第一行 Token。

```bash
export GITHUB_TOKEN="你的TOKEN粘贴到这里"
echo "$GITHUB_TOKEN" | gh auth login --with-token
git init
git branch -M main
git add .
git commit -m "Initial offline background replacer with macOS DMG build"
gh repo create z574926542-cmyk/offline-background-replacer --private --source=. --remote=origin --push
```

然后打开：

```text
https://github.com/z574926542-cmyk/offline-background-replacer/actions
```

等待 `Build macOS DMG` 成功，下载 Artifact 即可。

## References

[1]: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens "GitHub Docs: Managing your personal access tokens"
[2]: https://docs.github.com/en/actions/using-workflows/manually-running-a-workflow "GitHub Docs: Manually running a workflow"
[3]: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token "GitHub Docs: Creating a personal access token"
[4]: https://cli.github.com/manual/gh_auth_login "GitHub CLI Manual: gh auth login"
[5]: https://docs.github.com/en/rest/repos/repos#create-a-repository-for-the-authenticated-user "GitHub REST API: Create a repository for the authenticated user"
