#!/bin/bash

echo "========================================"
echo "Train Station Player"
echo "========================================"
echo ""

# 色の定義
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 仮想環境の存在チェック
if [ ! -d ".venv" ]; then
    echo -e "${RED}[ERROR]${NC} 仮想環境が見つかりません。"
    echo "まず ./setup.sh を実行してセットアップを完了してください。"
    echo ""
    exit 1
fi

# 設定ファイルのチェック
missing_config=0
if [ ! -f "config/device.json" ]; then
    echo -e "${RED}[ERROR]${NC} config/device.json が見つかりません。"
    missing_config=1
fi
if [ ! -f "config/audio.json" ]; then
    echo -e "${RED}[ERROR]${NC} config/audio.json が見つかりません。"
    missing_config=1
fi
if [ ! -f "config/template.json" ]; then
    echo -e "${RED}[ERROR]${NC} config/template.json が見つかりません。"
    missing_config=1
fi
if [ ! -f "config/server.json" ]; then
    echo -e "${RED}[ERROR]${NC} config/server.json が見つかりません。"
    missing_config=1
fi

if [ $missing_config -eq 1 ]; then
    echo ""
    echo -e "${RED}[ERROR]${NC} 必要な設定ファイルが見つかりません。"
    echo "README.md を参照して設定ファイルを作成してください。"
    echo ""
    exit 1
fi

echo -e "${YELLOW}[INFO]${NC} 仮想環境をアクティベートしています..."
source .venv/bin/activate

echo -e "${YELLOW}[INFO]${NC} Train Station Player を起動しています..."
echo ""
echo "サーバーを停止するには Ctrl+C を押してください。"
echo "========================================"
echo ""

python main.py

if [ $? -ne 0 ]; then
    echo ""
    echo -e "${RED}[ERROR]${NC} アプリケーションがエラーで終了しました。"
    exit 1
fi
