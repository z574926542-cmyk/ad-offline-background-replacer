#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
python3 scripts/download_models.py

rm -rf build dist
pyinstaller --noconfirm --onedir --name OfflineBackgroundReplacer --add-data "models:models" app.py

mkdir -p release
(
  cd dist
  zip -qr ../release/OfflineBackgroundReplacer_linux_x64.zip OfflineBackgroundReplacer
)

echo "构建完成: release/OfflineBackgroundReplacer_linux_x64.zip"
