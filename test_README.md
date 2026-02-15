# テストガイド

このプロジェクトのテストスイートの使用方法を説明します。

## テストのセットアップ

### 1. テスト用パッケージのインストール

```powershell
pip install -r requirements-test.txt
```

### 2. 通常の依存関係もインストール（まだの場合）

```powershell
pip install -r requirements.txt
```

## テストの実行

### すべてのテストを実行

```powershell
pytest
```

### 特定のテストファイルのみ実行

```powershell
# resolve.pyのテストのみ
pytest test_resolve.py

# player.pyのテストのみ
pytest test_player.py

# APIのテストのみ
pytest test_api.py
```

### 詳細な出力で実行

```powershell
pytest -v
```

### カバレッジレポート付きで実行

```powershell
pytest --cov=. --cov-report=html
```

カバレッジレポートは `htmlcov/index.html` に生成されます。

### 特定のテストクラスのみ実行

```powershell
pytest test_resolve.py::TestResolve
```

### 特定のテスト関数のみ実行

```powershell
pytest test_resolve.py::TestResolve::test_simple_string_template
```

## テストファイルの構成

### test_resolve.py

- `resolve.py` のテンプレート解決機能をテスト
- 文字列展開、switch、loop、component機能をカバー

### test_player.py

- `player.py` の BroadcastPlayer クラスをテスト
- 音声再生、優先度制御、キュー管理機能をテスト
- sounddevice と pydub はモック化

### test_api.py

- `main.py` の FastAPI エンドポイントをテスト
- 全APIエンドポイントの動作を検証
- TestClient を使用した統合テスト

## トラブルシューティング

### pytest が見つからない

```powershell
pip install pytest
```

### 非同期テストでエラーが出る

```powershell
pip install pytest-asyncio
```

### カバレッジが計測できない

```powershell
pip install pytest-cov
```

## 継続的インテグレーション (CI)

GitHub Actions や他のCIツールで自動テストを実行する場合：

```yaml
# .github/workflows/test.yml の例
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - run: pip install -r requirements.txt
      - run: pip install -r requirements-test.txt
      - run: pytest --cov=. --cov-report=xml
```

## テストのベストプラクティス

1. **新機能を追加する前にテストを書く**（TDD）
2. **各テストは独立していること**
3. **モックを適切に使用すること**（外部依存を排除）
4. **テスト名は機能を明確に表すこと**
5. **エッジケースもテストすること**

## テストのメンテナンス

- 新機能を追加したら対応するテストも追加
- バグ修正時は再現テストを追加
- 定期的にカバレッジを確認し、未テスト部分を特定
