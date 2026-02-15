# 設定ファイルガイド

このディレクトリには、Train Station Playerの動作に必要な設定ファイルが格納されています。

## ファイル一覧

### 必須ファイル

| ファイル名 | 説明 | サンプル |
|-----------|------|---------|
| `audio.json` | 音声パーツの定義 | `audio.json.example` |
| `device.json` | 音声デバイスのマッピング | `device.json.example` |
| `server.json` | サーバー設定 | `server.json.example` |
| `template.json` | 放送テンプレートの定義 | `template.json.example` |

### サブディレクトリ

- `audios/` - WAV形式の音声ファイルを格納

## セットアップ手順

### 1. サンプルファイルをコピー

初めてセットアップする場合は、`.example` ファイルをコピーして作成してください：

```bash
# Windows (PowerShell)
Copy-Item config\server.json.example config\server.json
Copy-Item config\audio.json.example config\audio.json
Copy-Item config\template.json.example config\template.json

# macOS / Linux
cp config/server.json.example config/server.json
cp config/audio.json.example config/audio.json
cp config/template.json.example config/template.json
```

### 2. device.json の作成

`device.json` は対話型のセットアップスクリプトで作成することを推奨します：

```bash
python setup_devices.py
```

または、手動で作成する場合は `device.json.example` をコピーして編集してください。

### 3. 音声ファイルの配置

`audios/` ディレクトリにWAV形式の音声ファイルを配置します。

```txt
config/audios/
├── mamonaku.wav
├── platform1.wav
├── station_a.wav
└── ...
```

## 設定ファイルの詳細

### server.json

サーバーの起動設定を定義します。

```json
{
    "host": "0.0.0.0",
    "port": 8000
}
```

#### パラメータ

- **host** (string): バインドするIPアドレス
  - `"0.0.0.0"` - すべてのネットワークインターフェースからアクセス可能
  - `"127.0.0.1"` - ローカルホストのみ
  - 特定のIPアドレス - 指定したネットワークのみ
  
- **port** (integer): ポート番号（デフォルト: 8000）

### device.json

音声デバイスとプラットフォームのマッピングを定義します。

```json
{
    "platforms": {
        "1": {
            "keyword": "Speaker",
            "note": "1番線：ホーム"
        },
        "2": {
            "keyword": "Headphones",
            "note": "2番線：ホーム"
        }
    }
}
```

#### パラメータ

- **platforms** (object): プラットフォーム定義のマップ
  - **[プラットフォームID]** (string): 識別番号（"1", "2", "3"...）
    - **keyword** (string): デバイス名に含まれる検索キーワード
    - **note** (string): 説明（管理用）

#### デバイスキーワードの確認方法

利用可能なデバイス一覧を確認：

```python
python setup_devices.py
```

または、Pythonで直接確認：

```python
import sounddevice as sd
print(sd.query_devices())
```

### audio.json

音声パーツの定義ファイルです。各パーツID、表示テキスト、音声ファイル名を関連付けます。

```json
{
    "parts": [
        {
            "id": "station_a",
            "text": "A駅",
            "audio": "station_a.wav"
        },
        {
            "id": "mamonaku",
            "text": "まもなく",
            "audio": "mamonaku.wav"
        }
    ]
}
```

#### パラメータ

- **parts** (array): 音声パーツのリスト
  - **id** (string): パーツの一意な識別子（テンプレートで使用）
  - **text** (string): 表示用テキスト（ログ出力用）
  - **audio** (string): `audios/` ディレクトリ内の音声ファイル名

#### 音声ファイルの要件

- **フォーマット**: WAV形式（推奨）
- **サンプルレート**: 44.1kHz または 48kHz
- **ビット深度**: 16bit
- **チャンネル**: モノラルまたはステレオ

### template.json

放送内容のテンプレートを定義します。

```json
{
    "main": [
        "mamonaku",
        "platform{platform}",
        "ni"
    ],
    "train_type": [
        {
            "function": "switch",
            "params": {
                "variable": "type",
                "cases": {
                    "local": ["local"],
                    "exp": ["exp"]
                }
            }
        }
    ]
}
```

#### テンプレート構造

テンプレートは以下の要素で構成されます：

##### 1. 文字列

音声パーツのIDを直接指定：

```json
["mamonaku", "station_a"]
```

##### 2. 変数展開

`{変数名}` で状態データから値を取得：

```json
["platform{platform}", "{dest}"]
```

状態データ例：
```json
{"platform": "1", "dest": "station_a"}
```

結果：`["platform1", "station_a"]`

##### 3. switch文

条件による分岐：

```json
{
    "function": "switch",
    "params": {
        "variable": "type",
        "cases": {
            "local": ["local"],
            "exp": ["exp"],
            "ltdexp": ["ltdexp"],
            "default": ["local"]
        }
    }
}
```

- **variable**: 判定する変数のパス（ドット記法対応: `"train.type"`）
- **cases**: 値とテンプレートのマッピング
- **default**: どの条件にも一致しない場合のデフォルト値

##### 4. loop文

リストの各要素を処理：

```json
{
    "function": "loop",
    "params": {
        "list_var": "stations",
        "item_template": [
            "{item.name}",
            {
                "function": "switch",
                "params": {
                    "variable": "item.is_last",
                    "cases": {
                        "true": ["desu"],
                        "false": []
                    }
                }
            }
        ]
    }
}
```

- **list_var**: ループするリストの変数パス
- **item_template**: 各要素に適用するテンプレート

ループ内で使用可能な特殊変数：
- `item` - 現在の要素
- `item.is_first` - 最初の要素かどうか（boolean）
- `item.is_last` - 最後の要素かどうか（boolean）

##### 5. component参照

他のテンプレートを再利用：

```json
{
    "function": "component",
    "params": {
        "id": "train_type"
    }
}
```

- **id**: 参照するテンプレートのID

#### テンプレートの例

##### 基本的な案内

```json
{
    "arrival": [
        "mamonaku",
        "platform{platform}",
        "ni",
        "{dest}",
        "boundfor",
        "local",
        "ga",
        "mairimasu"
    ]
}
```

##### 停車駅案内

```json
{
    "stopping_pattern": [
        "callingat",
        {
            "function": "loop",
            "params": {
                "list_var": "stations",
                "item_template": [
                    "{item.name}",
                    {
                        "function": "switch",
                        "params": {
                            "variable": "item.is_last",
                            "cases": {
                                "true": ["desu"],
                                "false": []
                            }
                        }
                    }
                ]
            }
        }
    ]
}
```

状態データ例：
```json
{
    "stations": [
        {"name": "station_a"},
        {"name": "station_b"},
        {"name": "station_c"}
    ]
}
```

結果：`["callingat", "station_a", "station_b", "station_c", "desu"]`

## ベストプラクティス

### 1. ファイル管理

- `.example` ファイルは編集せず、コピーして使用する
- 実際の設定ファイル（`.json`）はGitにコミットしない（.gitignoreで除外済み）
- 変更前にバックアップを作成する

### 2. 音声パーツの命名

- IDは英数字とアンダースコアのみ使用
- 分かりやすく、一貫性のある命名規則を使用
- 例：`station_osaka`, `platform1`, `exp_train`

### 3. テンプレート設計

- 共通部分は `component` として切り出す
- テンプレート名は用途が明確になるように命名
- 複雑なロジックは段階的に構築してテストする

### 4. デバイス設定

- 本番環境とテスト環境で異なるデバイスを使用する場合は、環境ごとに `device.json` を用意
- デバイスキーワードは一意に識別できる文字列を選ぶ

## トラブルシューティング

### sounddevice または pydub のインストールに失敗する

システムレベルの依存パッケージが不足している可能性があります。

**PortAudio が見つからないエラー:**
```
ERROR: Could not find PortAudio library
```

**解決方法:**

- **macOS**: `brew install portaudio`
- **Linux (Ubuntu/Debian)**: `sudo apt-get install portaudio19-dev python3-pyaudio`
- **Linux (Fedora)**: `sudo dnf install portaudio-devel`

**FFmpeg が見つからない警告:**

pydub は FFmpeg なしでも WAV ファイルの処理は可能ですが、他の形式（MP3、AAC等）を扱う場合は必要です。

- **Windows**: `choco install ffmpeg` または `scoop install ffmpeg`
- **macOS**: `brew install ffmpeg`
- **Linux**: `sudo apt-get install ffmpeg` または `sudo dnf install ffmpeg`

詳細は[README.mdのシステムレベルの依存パッケージ](../README.md#システムレベルの依存パッケージ)を参照してください。

### 音声が再生されない

1. `audio.json` でパーツIDとファイル名が一致しているか確認
2. `audios/` ディレクトリに該当ファイルが存在するか確認
3. WAVファイルのフォーマットを確認（44.1kHz, 16bit推奨）

### デバイスが見つからない

1. `python setup_devices.py` を再実行してデバイス一覧を確認
2. `device.json` のキーワードがデバイス名に含まれているか確認
3. 音声出力デバイスのドライバーが正しくインストールされているか確認

### テンプレートエラー

1. JSON構文が正しいか確認（カンマ、括弧の対応など）
2. 参照している音声パーツIDが `audio.json` に存在するか確認
3. component参照先のテンプレートIDが存在するか確認
4. 変数パスが状態データの構造と一致しているか確認

### ポート使用エラー

1. `server.json` でポート番号を変更（例: 8080, 8888など）
2. 他のアプリケーションがポートを使用していないか確認

## サンプルリクエスト

設定ファイルを正しくセットアップした後、以下のようにAPIを使用できます：

### PowerShell

```powershell
$body = @{
    platform_id = 1
    state = @{
        platform = "1"
        dest = "station_a"
        type = "local"
        cars = "4"
        stations = @(
            @{name = "station_a"},
            @{name = "station_b"}
        )
    }
    component = "main"
    priority = 0
} | ConvertTo-Json -Depth 10

Invoke-RestMethod -Uri "http://localhost:8000/broadcast/" `
    -Method Post `
    -Body $body `
    -ContentType "application/json"
```

### curl

```bash
curl -X POST "http://localhost:8000/broadcast/" \
  -H "Content-Type: application/json" \
  -d '{
    "platform_id": 1,
    "state": {
      "platform": "1",
      "dest": "station_a",
      "type": "local",
      "cars": "4",
      "stations": [
        {"name": "station_a"},
        {"name": "station_b"}
      ]
    },
    "component": "main",
    "priority": 0
  }'
```

## 参考リンク

- [メインドキュメント](../README.md)
- [API リファレンス](../README.md#api-リファレンス)
- [テンプレート仕様](../README.md#テンプレート仕様)
- [トラブルシューティング](../README.md#トラブルシューティング)
