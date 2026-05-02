#!/usr/bin/env bash
set -euo pipefail

APP_NAME="OfflineBackgroundReplacer"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "==> 当前目录：$ROOT_DIR"
echo "==> 安装 Python 依赖"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller

echo "==> 下载/检查本地模型"
python scripts/download_models.py

echo "==> 清理旧构建"
rm -rf build dist "${APP_NAME}.spec" release/macos
mkdir -p release/macos

echo "==> 使用 PyInstaller 构建 macOS .app"
pyinstaller \
  --noconfirm \
  --clean \
  --windowed \
  --name "$APP_NAME" \
  --add-data "models:models" \
  app.py

echo "==> 检查 .app 是否生成"
if [[ ! -d "dist/${APP_NAME}.app" ]]; then
  echo "未找到 dist/${APP_NAME}.app，构建失败。" >&2
  exit 1
fi

echo "==> 创建 DMG 临时目录"
DMG_STAGING="release/macos/dmg_staging"
rm -rf "$DMG_STAGING"
mkdir -p "$DMG_STAGING"
cp -R "dist/${APP_NAME}.app" "$DMG_STAGING/"
ln -s /Applications "$DMG_STAGING/Applications"

echo "==> 使用 hdiutil 生成 DMG"
DMG_PATH="release/macos/${APP_NAME}_macos.dmg"
rm -f "$DMG_PATH"
hdiutil create \
  -volname "$APP_NAME" \
  -srcfolder "$DMG_STAGING" \
  -ov \
  -format UDZO \
  "$DMG_PATH"

echo "==> DMG 构建完成：$DMG_PATH"
ls -lh "$DMG_PATH"
