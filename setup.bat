@echo off
echo ========================================
echo Train Station Player - Setup Script
echo ========================================
echo.

REM Pythonバージョンチェック
echo [INFO] Pythonのバージョンを確認しています...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Pythonが見つかりません。
    echo Python 3.13以上をインストールしてください。
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [INFO] 検出されたPythonバージョン: %PYTHON_VERSION%

REM バージョン番号を分解（例: 3.13.1 -> 3, 13, 1）
for /f "tokens=1,2 delims=." %%a in ("%PYTHON_VERSION%") do (
    set PYTHON_MAJOR=%%a
    set PYTHON_MINOR=%%b
)

REM Python 3.13以上かチェック
if %PYTHON_MAJOR% LSS 3 (
    echo [ERROR] Python 3.13以上が必要です。現在: %PYTHON_VERSION%
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)
if %PYTHON_MAJOR% EQU 3 (
    if %PYTHON_MINOR% LSS 13 (
        echo [ERROR] Python 3.13以上が必要です。現在: %PYTHON_VERSION%
        echo https://www.python.org/downloads/
        pause
        exit /b 1
    )
)
echo [SUCCESS] Pythonバージョン確認完了: %PYTHON_VERSION%
echo.

REM 仮想環境の存在チェック
if exist .venv (
    echo [INFO] 仮想環境が既に存在します。
    choice /C YN /M "既存の仮想環境を削除して再作成しますか？"
    if errorlevel 2 goto skip_venv
    if errorlevel 1 (
        echo [INFO] 既存の仮想環境を削除しています...
        rmdir /s /q .venv
    )
)

REM 仮想環境の作成
:skip_venv
if not exist .venv (
    echo [INFO] 仮想環境を作成しています...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] 仮想環境の作成に失敗しました。
        echo Pythonがインストールされているか確認してください。
        pause
        exit /b 1
    )
    echo [SUCCESS] 仮想環境を作成しました。
) else (
    echo [INFO] 既存の仮想環境を使用します。
)

echo.
echo [INFO] 仮想環境をアクティベートしています...
call .venv\Scripts\activate.bat

REM 依存パッケージのインストール
echo.
echo [INFO] 依存パッケージをインストールしています...
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] 依存パッケージのインストールに失敗しました。
    pause
    exit /b 1
)
echo [SUCCESS] 依存パッケージをインストールしました。

REM 設定ディレクトリの作成
echo.
echo [INFO] 設定ディレクトリを確認しています...
if not exist config mkdir config
if not exist config\audios mkdir config\audios
echo [SUCCESS] 設定ディレクトリを準備しました。

REM デバイス設定
echo.
echo ========================================
echo デバイス設定
echo ========================================
echo 音声デバイスを設定します。
echo 各ホーム（プラットフォーム）に音声デバイスを割り当てます。
echo.
choice /C YN /M "デバイス設定を今すぐ実行しますか？"
if errorlevel 1 (
    if not errorlevel 2 (
        python setup_devices.py
    )
) else (
    echo [INFO] デバイス設定をスキップしました。
    echo 後で 'python setup_devices.py' を実行してください。
)

REM 設定ファイルの確認
echo.
echo [INFO] 設定ファイルを確認しています...
set missing_config=0

if not exist config\audio.json (
    echo [WARNING] config\audio.json が見つかりません。
    set missing_config=1
)
if not exist config\server.json (
    echo [WARNING] config\server.json が見つかりません。
    set missing_config=1
)
if not exist config\template.json (
    echo [WARNING] config\template.json が見つかりません。
    set missing_config=1
)
if not exist config\device.json (
    echo [WARNING] config\device.json が見つかりません。
    set missing_config=1
)

if %missing_config%==1 (
    echo.
    echo [WARNING] 一部の設定ファイルが見つかりませんでした。
    echo README.md を参照して、必要な設定ファイルを作成してください。
)

echo.
echo ========================================
echo セットアップが完了しました！
echo ========================================
echo.
echo 次のステップ:
echo   1. config\audios\ ディレクトリに音声ファイル(.wav)を配置
echo   2. config\audio.json を編集して音声パーツを定義
echo   3. config\template.json を編集して放送テンプレートを定義
echo   4. config\server.json を編集してサーバー設定を調整
echo.
echo アプリケーションを起動するには:
echo   run.bat
echo.
pause
