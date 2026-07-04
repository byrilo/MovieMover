@echo off
:: Обёртка — qBittorrent вызывает этот .bat файл при завершении загрузки.
:: Положи torrent_mover.py рядом с этим файлом.

set SCRIPT_DIR=%~dp0
set LOG_FILE=%APPDATA%\TorrentMover\bat_log.txt

:: Создаём папку для лога если её нет
if not exist "%APPDATA%\TorrentMover" mkdir "%APPDATA%\TorrentMover"

:: Пробуем "py" (Python Launcher), если нет — обычный "python"
where py >nul 2>&1
if %ERRORLEVEL% == 0 (
    py "%SCRIPT_DIR%torrent_mover.py" %* >> "%LOG_FILE%" 2>&1
) else (
    python "%SCRIPT_DIR%torrent_mover.py" %* >> "%LOG_FILE%" 2>&1
)

:: Если всё равно ошибка — пишем в лог
if %ERRORLEVEL% NEQ 0 (
    echo %DATE% %TIME% ERROR: python не найден или скрипт упал >> "%LOG_FILE%"
)
