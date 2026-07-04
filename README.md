# MovieMover
MovieMover for qBitTorrent allows you to automate the transfer of downloaded movies/TV series to the desired location.

torrent_mover.py - автоматическое перемещение видео из торрентов

ИСПОЛЬЗОВАНИЕ

Скрипт вызывается qBittorrent автоматически при завершении загрузки.
Вручную его запускать не нужно, но можно для теста:

    python torrent_mover.py "C:\Users\Dmitriy\Downloads\Фильм (2024)"
    python torrent_mover.py "C:\Users\Dmitriy\Downloads\movie.mkv"

Скрипт принимает один аргумент - путь к завершённому торренту.
Это может быть как отдельный файл, так и папка (многофайловый торрент).

Если внутри обнаружены видеофайлы, содержимое перемещается в DEST.
Если видео нет (например, скачали архив или музыку) - скрипт ничего не делает.

НАСТРОЙКА В QBITTORRENT

1. Откройте: Настройки - Загрузки
2. Включите: "Запускать внешнюю программу при завершении загрузки"
3. Вставьте строку (путь замените на свой):

       "C:\Scripts\torrent_mover.bat" "%F"

   %F - специальная переменная qBittorrent: путь к скачанному контенту.

4. Нажмите OK.

ЛОГИ

Все события записываются в файл:
    C:\Users\<имя>\AppData\Roaming\TorrentMover\log.txt

ЗАВИСИМОСТИ

Только стандартная библиотека Python (3.6+). Ничего устанавливать не нужно.
