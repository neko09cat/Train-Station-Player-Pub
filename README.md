# Train Station Player

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.13+](https://img.shields.io/badge/python-3.13+-blue.svg)](https://www.python.org/downloads/)

駅構内の複数のホーム（プラットフォーム）で音声案内を再生するためのシステムです。各ホームに異なる音声デバイスを割り当て、REST API経由で柔軟な放送制御を実現します。

## 主な機能

- 🎯 **複数プラットフォーム対応**: 各ホームごとに独立した音声デバイスで放送を管理
- 🎵 **テンプレートベースの音声生成**: JSONテンプレートで柔軟な放送内容を構築
- ⚡ **優先度制御**: 緊急放送などの優先度による割り込み再生をサポート
- 🔄 **キューイング**: 同じ優先度の放送は順番に再生
- 🌐 **REST API**: FastAPIベースのWebインターフェース

## システム構成

```txt
Train-Station-Player/
├── main.py              # FastAPI サーバー（メインエントリーポイント）
├── player.py            # 音声再生管理クラス
├── resolve.py           # テンプレート解決エンジン
├── setup_devices.py     # デバイス設定アシスタント
├── config/
│   ├── audio.json       # 音声パーツ定義
│   ├── device.json      # デバイスマッピング設定
│   ├── server.json      # サーバー設定
│   ├── template.json    # 放送テンプレート
│   └── audios/          # 音声ファイル格納ディレクトリ
└── requirements.txt     # 依存パッケージ
```

## セットアップ

### 1. 必要要件

#### ソフトウェア要件

- **Python**: 3.13 以上（Python 3.14対応）
  - 推奨: Python 3.13.x または 3.14.x
  - テスト済み: Python 3.13.2
- **OS**: Windows / macOS / Linux
- **音声出力デバイス**
  - 複数プラットフォーム使用時は仮想オーディオデバイス推奨（例: [VB-CABLE](https://vb-audio.com/Cable/)）

#### システムレベルの依存パッケージ

Pythonパッケージのインストール前に、以下のシステム依存パッケージをインストールしてください：

##### 1. PortAudio（必須）

`sounddevice` パッケージが音声デバイスにアクセスするために必要です。

**Windows:**

```powershell
# WindowsではPythonパッケージに含まれているため、追加インストール不要
```

**macOS:**

```bash
# Homebrewを使用
brew install portaudio
```

**Linux (Ubuntu/Debian):**

```bash
sudo apt-get update
sudo apt-get install portaudio19-dev python3-pyaudio
```

**Linux (Fedora/RHEL):**

```bash
sudo dnf install portaudio-devel
```

##### 2. FFmpeg（推奨）

`pydub` パッケージが様々な音声フォーマットを扱うために推奨されます。WAVファイルのみを使用する場合は不要です。

**Windows:**

```powershell
# Chocolateyを使用
choco install ffmpeg

# またはScoopを使用
scoop install ffmpeg

# または公式サイトからダウンロード: https://ffmpeg.org/download.html
```

**macOS:**

```bash
# Homebrewを使用
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**

```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**Linux (Fedora/RHEL):**

```bash
sudo dnf install ffmpeg
```

#### Python 3.14での注意事項

Python 3.14（PEP 745）を使用する場合:

- すべての主要パッケージ（FastAPI、numpy、sounddevice等）はPython 3.14に対応しています
- 初回インストール時、C拡張パッケージのビルドに時間がかかる場合があります
- Windows環境では[Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)が必要になる場合があります

### 2. クイックスタート（推奨）

セットアップスクリプトを使用すると、簡単にセットアップできます。

#### Windows

```powershell
# リポジトリのクローン
git clone <repository-url>
cd Train-Station-Player

# セットアップスクリプトの実行
setup.bat
```

#### macOS / Linux

```bash
# リポジトリのクローン
git clone <repository-url>
cd Train-Station-Player

# セットアップスクリプトに実行権限を付与
chmod +x setup.sh run.sh

# セットアップスクリプトの実行
./setup.sh
```

セットアップスクリプトは以下を自動的に実行します：

- 仮想環境の作成
- 依存パッケージのインストール
- 設定ディレクトリの作成
- デバイス設定の実行（オプション）

### 3. 手動インストール

セットアップスクリプトを使用しない場合は、以下の手順に従ってください。

```powershell
# リポジトリのクローン
git clone <repository-url>
cd Train-Station-Player

# 仮想環境の作成
python -m venv .venv

# 仮想環境のアクティベート（Windows）
.venv\Scripts\Activate.ps1

# 仮想環境のアクティベート（macOS/Linux）
source .venv/bin/activate

# 依存パッケージのインストール
pip install -r requirements.txt
```

### 4. 音声デバイスの設定

対話形式で音声デバイスを設定します：

```powershell
python setup_devices.py
```

このスクリプトは：

1. 利用可能な音声デバイスを検出
2. 各プラットフォーム（ホーム）にデバイスを割り当て
3. `config/device.json` を自動生成

### 5. 設定ファイルの準備

#### config/server.json

```json
{
    "host": "0.0.0.0",
    "port": 8000
}
```

#### config/audio.json

音声パーツを定義します：

```json
{
    "parts": [
        {
            "id": "mamonaku",
            "audio": "mamonaku.wav",
            "text": "まもなく"
        },
        {
            "id": "nagoya",
            "audio": "nagoya.wav",
            "text": "名古屋"
        }
    ]
}
```

#### config/template.json

放送テンプレートを定義します：

```json
{
    "main": [
        "mamonaku",
        "{train.destination}",
        "desu"
    ],
    "departure": [
        "densha",
        "ga",
        "hassya",
        "shimasu"
    ]
}
```

**高度なテンプレート機能:**

- **変数展開**: `{train.name}` でデータを埋め込み
- **switch文**: 条件に応じた分岐
- **loop文**: リストの各要素を処理
- **component参照**: 他のテンプレートを再利用

詳細は後述の「テンプレート仕様」を参照してください。

### 6. 音声ファイルの配置

`config/audios/` ディレクトリに WAV ファイルを配置します：

```txt
config/audios/
├── mamonaku.wav
├── nagoya.wav
├── desu.wav
└── ...
```

## 起動方法

### クイックスタート（推奨）

#### Windows での起動

```powershell
run.bat
```

#### macOS / Linux での起動

```bash
./run.sh
```

実行スクリプトは以下を自動的に実行します：

- 仮想環境のアクティベート
- 設定ファイルの存在チェック
- アプリケーションの起動

### 手動起動

仮想環境を手動でアクティベートして起動する場合：

#### Windows での手動起動

```powershell
.venv\Scripts\Activate.ps1
python main.py
```

#### macOS / Linux での手動起動

```bash
source .venv/bin/activate
python main.py
```

サーバーが起動すると、デフォルトで `http://localhost:8000` でAPIが利用可能になります。

サーバーを停止するには、`Ctrl+C` を押してください。

## API リファレンス

### エンドポイント一覧

#### `GET /`

API動作確認用のルートエンドポイント

**レスポンス:**

```json
{
    "message": "Broadcast Player API is running."
}
```

#### `POST /broadcast/`

指定したプラットフォームで放送を実行

**リクエストボディ:**

```json
{
    "platform_id": 1,
    "state": {
        "train": {
            "destination": "nagoya",
            "type": "limited_express"
        }
    },
    "component": "main",
    "priority": 0
}
```

**パラメータ:**

- `platform_id` (int): プラットフォーム番号（1番ホーム、2番ホームなど）
- `state` (dict): テンプレート展開に使用するデータ
- `component` (str, optional): 使用するテンプレートID（デフォルト: "main"）
- `priority` (int, optional): 優先度（0が最高優先度、デフォルト: 0）

**レスポンス:**

```json
{
    "status": "success",
    "message": "Broadcast requested",
    "platform_id": 1,
    "priority": 0
}
```

#### `POST /stop/{platform_id}`

指定したプラットフォームの放送を停止

**パラメータ:**

- `platform_id` (int): 停止するプラットフォーム番号

**レスポンス:**

```json
{
    "status": "success",
    "message": "Broadcast stopped on platform 1"
}
```

#### `GET /platforms/`

すべてのプラットフォームの状態を取得

**レスポンス:**

```json
{
    "platforms": {
        "1": {
            "current_priority": -1,
            "queue_size": 0,
            "is_playing": false
        },
        "2": {
            "current_priority": 5,
            "queue_size": 2,
            "is_playing": true
        }
    }
}
```

#### `GET /platform/{platform_id}/status`

特定のプラットフォームの状態を取得

**レスポンス:**

```json
{
    "platform_id": 1,
    "current_priority": -1,
    "queue_size": 0,
    "is_playing": false
}
```

#### `GET /devices/`

登録されているデバイス情報を取得

**レスポンス:**

```json
{
    "devices": [
        {
            "platform_id": "1",
            "device_index": 1,
            "device_name": "VB-Audio Virtual Cable"
        }
    ]
}
```

#### `GET /templates/`

すべてのテンプレートを取得

#### `GET /template/{template_id}`

特定のテンプレートを取得

#### `GET /parts/`

利用可能な音声パーツ情報を取得

## 使用例

### PowerShellでのAPIコール

```powershell
# 放送リクエスト
$body = @{
    platform_id = 1
    state = @{
        train = @{
            destination = "nagoya"
            type = "limited_express"
        }
    }
    priority = 0
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/broadcast/" -Method Post -Body $body -ContentType "application/json"

# プラットフォーム状態確認
Invoke-RestMethod -Uri "http://localhost:8000/platforms/" -Method Get

# 放送停止
Invoke-RestMethod -Uri "http://localhost:8000/stop/1" -Method Post
```

### curlでのAPIコール

```bash
# 放送リクエスト
curl -X POST "http://localhost:8000/broadcast/" \
  -H "Content-Type: application/json" \
  -d '{
    "platform_id": 1,
    "state": {
      "train": {
        "destination": "nagoya"
      }
    },
    "priority": 0
  }'

# プラットフォーム状態確認
curl "http://localhost:8000/platforms/"

# 放送停止
curl -X POST "http://localhost:8000/stop/1"
```

## テンプレート仕様

### 基本的な文字列展開

```json
{
    "greeting": [
        "hello",
        "{user.name}",
        "san"
    ]
}
```

state: `{"user": {"name": "Tanaka"}}`  
→ 結果: `["hello", "Tanaka", "san"]`

### switch文

条件分岐を実行します：

```json
{
    "train_type": {
        "function": "switch",
        "params": {
            "variable": "train.type",
            "cases": {
                "limited_express": ["tokkyuu"],
                "rapid": ["kaisoku"],
                "local": ["futsu"],
                "default": ["densha"]
            }
        }
    }
}
```

### loop文

リストの各要素を処理します：

```json
{
    "stop_list": {
        "function": "loop",
        "params": {
            "list_var": "stops",
            "item_template": [
                "{item.name}",
                "ni",
                "tomarimasu"
            ]
        }
    }
}
```

ループ内では以下の特殊変数が使用可能：

- `item`: 現在の要素
- `item.is_first`: 最初の要素かどうか
- `item.is_last`: 最後の要素かどうか

### component参照

他のテンプレートを再利用します：

```json
{
    "full_announcement": [
        {"function": "component", "params": {"id": "greeting"}},
        {"function": "component", "params": {"id": "train_type"}},
        {"function": "component", "params": {"id": "departure"}}
    ]
}
```

## 優先度制御

優先度は数値が小さいほど高くなります（0が最高優先度）。

### 動作ルール

1. **未使用状態 (priority = -1)**: すべてのリクエストを受け付ける
2. **同じ優先度**: キューに追加して順番に再生
3. **高い優先度**: 現在の再生を中断して即座に放送
4. **低い優先度**: 無視される

### 例

```powershell
# 通常放送（優先度 10）
curl -X POST "http://localhost:8000/broadcast/" -H "Content-Type: application/json" \
  -d '{"platform_id": 1, "state": {}, "priority": 10}'

# 緊急放送（優先度 0）で割り込み
curl -X POST "http://localhost:8000/broadcast/" -H "Content-Type: application/json" \
  -d '{"platform_id": 1, "state": {}, "priority": 0}'
```

## トラブルシューティング

### Python 3.14でパッケージのインストールに失敗する

Python 3.14を使用している場合、C拡張パッケージのビルドが必要になることがあります。

#### Windows でのビルドツール

Microsoft C++ Build Toolsをインストール:

```powershell
# Visual Studio Build Toolsのダウンロード
# https://visualstudio.microsoft.com/visual-cpp-build-tools/
# 「C++によるデスクトップ開発」をインストール
```

#### macOS でのビルドツール

Xcode Command Line Toolsをインストール:

```bash
xcode-select --install
```

#### Linux でのビルドツール (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install build-essential python3-dev
```

### 音声デバイスが見つからない

```powershell
# デバイス設定を再実行
python setup_devices.py
```

Windowsで仮想オーディオデバイスを使用する場合は、[VB-CABLE](https://vb-audio.com/Cable/) などをインストールしてください。

### ポートが既に使用されている

`config/server.json` でポート番号を変更してください：

```json
{
    "host": "0.0.0.0",
    "port": 8080
}
```

### 音声ファイルが再生されない

1. `config/audio.json` でパーツIDとファイル名が一致しているか確認
2. `config/audios/` ディレクトリにWAVファイルが存在するか確認
3. WAVファイルのフォーマットが対応しているか確認（推奨: 44.1kHz, 16bit）

### テンプレートエラー

1. `config/template.json` のJSON構文が正しいか確認
2. 参照しているパーツIDが `config/audio.json` に定義されているか確認
3. state データの構造がテンプレートの変数参照と一致しているか確認

## ライセンス

このプロジェクトは MIT License の下でライセンスされています。

Copyright (c) 2026 neko09cat

詳細は [LICENCE](LICENCE) ファイルを参照してください。

### 主な権利

- ✅ 商用利用可能
- ✅ 修正・再配布可能
- ✅ 私的利用可能
- ✅ サブライセンス可能
- ⚠️ 無保証（現状のまま提供）

## 貢献

バグ報告や機能リクエストは Issue でお知らせください。プルリクエストも歓迎します。

## 開発者向け情報

### プロジェクト構造

- **main.py**: FastAPIアプリケーション。全エンドポイントを定義
- **player.py**: `BroadcastPlayer` クラス。音声デバイス管理と再生制御
- **resolve.py**: テンプレート解決エンジン。JSON形式のテンプレートを音声IDリストに変換
- **setup_devices.py**: デバイス設定アシスタント。対話形式で `device.json` を生成

### アーキテクチャ

```txt
┌─────────────┐
│  REST API   │ ← FastAPI
│  (main.py)  │
└──────┬──────┘
       │
       ├──────────────────────┐
       │                      │
┌──────▼────────┐    ┌────────▼─────────┐
│ Template      │    │  Broadcast       │
│ Resolver      │    │  Player          │
│ (resolve.py)  │    │  (player.py)     │
└───────────────┘    └──────────────────┘
                              │
                     ┌────────┴────────┐
                     │  Audio Devices  │
                     │  (sounddevice)  │
                     └─────────────────┘
```

## サポート

質問や問題がある場合は、Issue を作成してください。

## 作者

neko09cat

## 謝辞

このプロジェクトは以下のオープンソースライブラリを使用しています：

- [FastAPI](https://fastapi.tiangolo.com/) - モダンな Web API フレームワーク
- [sounddevice](https://python-sounddevice.readthedocs.io/) - 音声デバイス制御
- [pydub](https://github.com/jiaaro/pydub) - 音声ファイル処理
- [pytest](https://pytest.org/) - テストフレームワーク

---

**Train Station Player** - 駅放送システムの未来を作る
