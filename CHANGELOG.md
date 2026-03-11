# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-03-11

### Added

- キューで追加後2分経過時に破棄する機能を追加

### Changed

- キューの追加仕様を優先度が低い場合に破棄ではなく後部への追加に変更
- 割り込み時に破棄ではなく後部への追加に変更

### Fixed

- キュー機能の動作不良を修正

## [1.0.0] - 2026-02-15

### Added

- 初回リリース
- 複数プラットフォーム対応の音声放送システム
- REST API（FastAPI）による制御インターフェース
- JSONテンプレートベースの音声生成機能
- 優先度制御とキューイングシステム
- Python 3.13以上対応（3.14対応済み）
- MIT ライセンス

---

## リリースタイプの説明

### Added

新機能の追加

### Changed

既存機能の変更

### Deprecated

今後削除予定の機能

### Removed

削除された機能

### Fixed

バグ修正

### Security

セキュリティに関する修正
