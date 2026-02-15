@echo off
echo ========================================
echo Train Station Player
echo ========================================
echo.

REM 仮想環境の存在チェック
if not exist .venv (
    echo [ERROR] 仮想環境が見つかりません。
    echo まず setup.bat を実行してセットアップを完了してください。
    echo.
    pause
    exit /b 1
)

REM 設定ファイルのチェック
set missing_config=0
if not exist config\device.json (
    echo [ERROR] config\device.json が見つかりません。
    set missing_config=1
)
if not exist config\audio.json (
    echo [ERROR] config\audio.json が見つかりません。
    set missing_config=1
)
if not exist config\template.json (
    echo [ERROR] config\template.json が見つかりません。
    set missing_config=1
)
if not exist config\server.json (
    echo [ERROR] config\server.json が見つかりません。
    set missing_config=1
)

if %missing_config%==1 (
    echo.
    echo [ERROR] 必要な設定ファイルが見つかりません。
    echo README.md を参照して設定ファイルを作成してください。
    echo.
    pause
    exit /b 1
)

echo [INFO] 仮想環境をアクティベートしています...
call .venv\Scripts\activate.bat

echo [INFO] Train Station Player を起動しています...
echo.
echo サーバーを停止するには Ctrl+C を押してください。
echo ========================================
echo.

python main.py

if errorlevel 1 (
    echo.
    echo [ERROR] アプリケーションがエラーで終了しました。
    pause
    exit /b 1
)
