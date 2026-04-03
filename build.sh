#!/bin/bash
# Build Kook Basher into a standalone macOS app
set -e

cd "$(dirname "$0")"

echo "Building Kook Basher..."

python3 -m PyInstaller \
    --onefile \
    --windowed \
    --name "KookBasher" \
    --add-data "assets:assets" \
    --hidden-import pygame \
    --hidden-import numpy \
    src/main.py

echo ""
echo "Done! App is at dist/KookBasher"
echo "Run it with: open dist/KookBasher"
