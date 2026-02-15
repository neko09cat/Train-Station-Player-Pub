# 貢献ガイド

Train Station Playerへの貢献に興味を持っていただきありがとうございます！このドキュメントでは、プロジェクトへの貢献方法について説明します。

## 目次

- [行動規範](#行動規範)
- [始め方](#始め方)
- [開発環境のセットアップ](#開発環境のセットアップ)
- [貢献の方法](#貢献の方法)
- [プルリクエストのガイドライン](#プルリクエストのガイドライン)
- [コーディング規約](#コーディング規約)
- [テストの実行](#テストの実行)

## 行動規範

このプロジェクトでは、すべての貢献者に対して敬意を持って接することを期待しています。

- 建設的で親切なコミュニケーションを心がけてください
- 異なる視点や経験を尊重してください
- 批判は建設的に行い、フィードバックは具体的にしてください

## 始め方

1. **リポジトリをフォーク**
   - GitHubでこのリポジトリをフォークします

2. **ローカルにクローン**

   ```bash
   git clone https://github.com/YOUR-USERNAME/Train-Station-Player.git
   cd Train-Station-Player
   ```

3. **ブランチを作成**

   ```bash
   git checkout -b feature/your-feature-name
   ```

## 開発環境のセットアップ

### 必要要件

- Python 3.13以上
- pip
- 仮想環境（推奨）

#### システムレベルの依存パッケージ

開発環境のセットアップ前に、以下をインストールしてください：

##### PortAudio（必須）

- Windows: Python パッケージに含まれる
- macOS: `brew install portaudio`
- Linux (Ubuntu/Debian): `sudo apt-get install portaudio19-dev python3-pyaudio`
- Linux (Fedora): `sudo dnf install portaudio-devel`

##### FFmpeg（推奨）

- Windows: `choco install ffmpeg` または `scoop install ffmpeg`
- macOS: `brew install ffmpeg`
- Linux: `sudo apt-get install ffmpeg` または `sudo dnf install ffmpeg`

詳細は[README.mdのシステムレベルの依存パッケージセクション](README.md#システムレベルの依存パッケージ)を参照してください。

### セットアップ手順

#### Windows

```powershell
# セットアップスクリプトを実行
setup.bat
```

#### macOS / Linux

```bash
# セットアップスクリプトを実行
chmod +x setup.sh
./setup.sh
```

#### 手動セットアップ

```bash
# 仮想環境の作成
python -m venv .venv

# 仮想環境のアクティベート
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate

# 依存パッケージのインストール
pip install -r requirements.txt

# テスト用パッケージのインストール
pip install -r test_requirements.txt
```

## 貢献の方法

### バグ報告

バグを発見した場合は、以下の情報を含めてIssueを作成してください：

- **バグの概要**: 何が起こったのか簡潔に説明
- **再現手順**: バグを再現するための詳細な手順
- **期待される動作**: 本来どうあるべきか
- **実際の動作**: 実際に何が起こったか
- **環境情報**:
  - OS（Windows、macOS、Linuxなど）
  - Pythonバージョン
  - 関連するパッケージのバージョン
- **スクリーンショットやログ**: 可能であれば添付

### 機能リクエスト

新機能の提案は大歓迎です！以下の情報を含めてIssueを作成してください：

- **機能の概要**: 提案する機能の簡潔な説明
- **動機**: なぜこの機能が必要なのか
- **使用例**: 具体的な使用シーン
- **代替案**: 検討した他の方法（あれば）

### コードの貢献

1. **Issueを確認または作成**
   - 既存のIssueを確認し、作業の重複を避けてください
   - 大きな変更の場合は、事前にIssueで議論してください

2. **コードを書く**
   - コーディング規約に従ってください
   - 適切なコメントを追加してください
   - 新機能にはテストを追加してください

3. **テストを実行**

   ```bash
   pytest
   ```

4. **コミット**

   ```bash
   git add .
   git commit -m "feat: 簡潔で明確なコミットメッセージ"
   ```

5. **プッシュ**

   ```bash
   git push origin feature/your-feature-name
   ```

6. **プルリクエストを作成**
   - GitHubでプルリクエストを作成します
   - 変更内容を明確に説明します
   - 関連するIssue番号を記載します（例: `Fixes #123`）

## プルリクエストのガイドライン

### プルリクエストのチェックリスト

- [ ] コードはコーディング規約に従っている
- [ ] 新機能にはテストが追加されている
- [ ] すべてのテストがパスしている
- [ ] コミットメッセージは明確で分かりやすい
- [ ] 関連するドキュメントを更新している
- [ ] 変更内容をCHANGELOG.mdに追記している（メンテナーが行う場合もあります）

### プルリクエストのタイトル

以下のプレフィックスを使用してください：

- `feat:` 新機能
- `fix:` バグ修正
- `docs:` ドキュメントのみの変更
- `style:` コードの意味に影響しない変更（空白、フォーマットなど）
- `refactor:` バグ修正や機能追加を伴わないコードの変更
- `perf:` パフォーマンス改善
- `test:` テストの追加や修正
- `chore:` ビルドプロセスやツールの変更

例：

```text
feat: WebSocket対応の放送配信機能を追加
fix: プラットフォーム切り替え時の音声途切れを修正
docs: テンプレート機能のドキュメントを更新
```

## コーディング規約

### Python スタイルガイド

- [PEP 8](https://pep8-ja.readthedocs.io/ja/latest/) に準拠
- インデント: スペース4つ
- 行の長さ: 最大120文字（推奨: 100文字以内）
- エンコーディング: UTF-8

### 命名規則

- **クラス名**: `PascalCase`（例: `BroadcastPlayer`）
- **関数名**: `snake_case`（例: `request_broadcast`）
- **変数名**: `snake_case`（例: `platform_id`）
- **定数**: `UPPER_SNAKE_CASE`（例: `MAX_PRIORITY`）

### ドキュメント

- すべての公開関数とクラスにdocstringを追加
- 複雑なロジックにはコメントを追加
- README.mdは日本語で記述

### 例

```python
class BroadcastPlayer:
    """
    音声放送を管理するクラス
    
    複数のプラットフォーム（ホーム）で独立した音声再生を管理し、
    優先度制御とキューイング機能を提供します。
    """
    
    def request_broadcast(self, platform_id: int, id_list: list, priority: int):
        """
        放送リクエストを受け付けます
        
        Args:
            platform_id: プラットフォームID
            id_list: 音声パーツのIDリスト
            priority: 優先度（0が最高、-1は未使用）
        
        Returns:
            None
        """
        # 実装
        pass
```

## テストの実行

### すべてのテストを実行

```bash
pytest
```

### 特定のテストファイルを実行

```bash
pytest test_player.py
```

### カバレッジレポートを生成

```bash
pytest --cov=. --cov-report=html
```

### テストの追加

新機能を追加する場合は、対応するテストも追加してください：

- `test_player.py`: プレイヤー機能のテスト
- `test_api.py`: API エンドポイントのテスト
- `test_resolve.py`: テンプレート解決エンジンのテスト

## 質問やサポート

- **質問**: Issueで質問してください（`question` ラベルを付けてください）
- **議論**: 大きな変更については、Issueで事前に議論してください

## ライセンス

このプロジェクトに貢献することで、あなたの貢献が[MIT License](LICENCE)の下でライセンスされることに同意したものとみなされます。

---

貢献していただきありがとうございます！あなたの貢献がTrain Station Playerをより良いものにします。🚉🎵
