#!/bin/bash

echo "========================================"
echo "Train Station Player - Setup Script"
echo "========================================"
echo ""

# 色の定義
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Pythonバージョンチェック
echo -e "${YELLOW}[INFO]${NC} Pythonのバージョンを確認しています..."

# python3コマンドの存在確認
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}[ERROR]${NC} python3が見つかりません。"
    echo "Python 3.13以上をインストールしてください。"
    echo "https://www.python.org/downloads/"
    exit 1
fi

# Pythonバージョンを取得
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${YELLOW}[INFO]${NC} 検出されたPythonバージョン: $PYTHON_VERSION"

# バージョン番号を分解
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

# Python 3.13以上かチェック
if [ "$PYTHON_MAJOR" -lt 3 ]; then
    echo -e "${RED}[ERROR]${NC} Python 3.13以上が必要です。現在: $PYTHON_VERSION"
    echo "https://www.python.org/downloads/"
    exit 1
fi

if [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 13 ]; then
    echo -e "${RED}[ERROR]${NC} Python 3.13以上が必要です。現在: $PYTHON_VERSION"
    echo "https://www.python.org/downloads/"
    exit 1
fi

echo -e "${GREEN}[SUCCESS]${NC} Pythonバージョン確認完了: $PYTHON_VERSION"
echo ""

# 仮想環境の存在チェック
if [ -d ".venv" ]; then
    echo -e "${YELLOW}[INFO]${NC} 仮想環境が既に存在します。"
    read -p "既存の仮想環境を削除して再作成しますか？ (y/N): " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${YELLOW}[INFO]${NC} 既存の仮想環境を削除しています..."
        rm -rf .venv
    else
        echo -e "${YELLOW}[INFO]${NC} 既存の仮想環境を使用します。"
    fi
fi

# 仮想環境の作成
if [ ! -d ".venv" ]; then
    echo -e "${YELLOW}[INFO]${NC} 仮想環境を作成しています..."
    python3 -m venv .venv
    if [ $? -ne 0 ]; then
        echo -e "${RED}[ERROR]${NC} 仮想環境の作成に失敗しました。"
        echo "Python3がインストールされているか確認してください。"
        exit 1
    fi
    echo -e "${GREEN}[SUCCESS]${NC} 仮想環境を作成しました。"
fi

echo ""
echo -e "${YELLOW}[INFO]${NC} 仮想環境をアクティベートしています..."
source .venv/bin/activate

# 依存パッケージのインストール
echo ""
echo -e "${YELLOW}[INFO]${NC} 依存パッケージをインストールしています..."
python -m pip install --upgrade pip
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo -e "${RED}[ERROR]${NC} 依存パッケージのインストールに失敗しました。"
    exit 1
fi
echo -e "${GREEN}[SUCCESS]${NC} 依存パッケージをインストールしました。"

# 設定ディレクトリの作成
echo ""
echo -e "${YELLOW}[INFO]${NC} 設定ディレクトリを確認しています..."
mkdir -p config/audios
echo -e "${GREEN}[SUCCESS]${NC} 設定ディレクトリを準備しました。"

# デバイス設定
echo ""
echo "========================================"
echo "デバイス設定"
echo "========================================"
echo "音声デバイスを設定します。"
echo "各ホーム（プラットフォーム）に音声デバイスを割り当てます。"
echo ""
read -p "デバイス設定を今すぐ実行しますか？ (y/N): " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python setup_devices.py
else
    echo -e "${YELLOW}[INFO]${NC} デバイス設定をスキップしました。"
    echo "後で 'python setup_devices.py' を実行してください。"
fi

# 設定ファイルの確認
echo ""
echo -e "${YELLOW}[INFO]${NC} 設定ファイルを確認しています..."
missing_config=0

if [ ! -f "config/audio.json" ]; then
    echo -e "${YELLOW}[WARNING]${NC} config/audio.json が見つかりません。"
    missing_config=1
fi
if [ ! -f "config/server.json" ]; then
    echo -e "${YELLOW}[WARNING]${NC} config/server.json が見つかりません。"
    missing_config=1
fi
if [ ! -f "config/template.json" ]; then
    echo -e "${YELLOW}[WARNING]${NC} config/template.json が見つかりません。"
    missing_config=1
fi
if [ ! -f "config/device.json" ]; then
    echo -e "${YELLOW}[WARNING]${NC} config/device.json が見つかりません。"
    missing_config=1
fi

if [ $missing_config -eq 1 ]; then
    echo ""
    echo -e "${YELLOW}[WARNING]${NC} 一部の設定ファイルが見つかりませんでした。"
    echo "README.md を参照して、必要な設定ファイルを作成してください。"
fi

echo ""
echo "========================================"
echo "セットアップが完了しました！"
echo "========================================"
echo ""
echo "次のステップ:"
echo "  1. config/audios/ ディレクトリに音声ファイル(.wav)を配置"
echo "  2. config/audio.json を編集して音声パーツを定義"
echo "  3. config/template.json を編集して放送テンプレートを定義"
echo "  4. config/server.json を編集してサーバー設定を調整"
echo ""
echo "アプリケーションを起動するには:"
echo "  ./run.sh"
echo ""
