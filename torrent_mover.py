import sys
import os
import shutil
import logging
from pathlib import Path
from datetime import datetime


# Папка назначения - сюда переезжают все найденные видео.
# Если папки нет, скрипт создаст её автоматически.
DEST = Path(r"D:\film")

# Расширения, которые считаются видеофайлами.
# При необходимости добавьте свои - например, ".iso" для образов дисков.
VIDEO_EXT = {
    ".mkv", ".mp4", ".avi", ".mov", ".wmv",
    ".m4v", ".ts", ".m2ts", ".flv", ".webm",
    ".mpg", ".mpeg", ".divx", ".rmvb",
}


# Настройка логирования.
# Лог создаётся в AppData, чтобы не засорять папку со скриптом.
log_dir = Path(os.environ["APPDATA"]) / "TorrentMover"
log_dir.mkdir(exist_ok=True)

logging.basicConfig(
    filename=str(log_dir / "log.txt"),
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding="utf-8",
)


def has_video(path: Path) -> bool:
    """
    Проверяет, есть ли в переданном пути хотя бы один видеофайл.

    Для одиночного файла - сравниваем его расширение со списком VIDEO_EXT.
    Для папки - рекурсивно обходим всё содержимое и ищем видеофайл.
    Возвращает True, как только находит первый подходящий файл.
    """
    if path.is_file():
        return path.suffix.lower() in VIDEO_EXT

    # rglob("*") обходит папку рекурсивно, включая все подпапки
    return any(f.suffix.lower() in VIDEO_EXT for f in path.rglob("*"))


def unique_dest(dest_dir: Path, name: str) -> Path:
    """
    Возвращает путь назначения, гарантированно не занятый.

    Если файл или папка с таким именем уже существует в dest_dir,
    к имени добавляется временная метка вида _20240715_143022.
    Это предотвращает случайную перезапись старых файлов.
    """
    candidate = dest_dir / name

    # Имя свободно - используем как есть
    if not candidate.exists():
        return candidate

    # Имя занято - добавляем метку времени
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Для файлов сохраняем расширение: movie.mkv -> movie_20240715_143022.mkv
    suffix = Path(name).suffix.lower()
    if suffix in VIDEO_EXT:
        stem = Path(name).stem
        return dest_dir / f"{stem}_{stamp}{suffix}"

    # Для папок просто добавляем метку в конец: Сериал -> Сериал_20240715_143022
    return dest_dir / f"{name}_{stamp}"


def try_delete(path: Path) -> bool:
    """
    Пытается удалить файл или папку. Возвращает True если удалось.

    На Windows файл может быть заблокирован другим процессом (например,
    qBittorrent продолжает сидировать). В этом случае удаление вернёт
    False, а оригинал останется — его можно удалить вручную позже.
    """
    try:
        if path.is_file():
            path.unlink()
        else:
            shutil.rmtree(path)
        return True
    except OSError:
        return False


def move(src: Path) -> None:
    """
    Копирует файл или папку в DEST, затем пытается удалить оригинал.

    Порядок действий:
      1. Копируем в D:\\film — файл гарантированно окажется там.
      2. Пробуем удалить оригинал из Downloads.
         Если qBittorrent держит файл открытым (сидирует) — удаление
         не получится, но копия уже есть. В лог пишем предупреждение.

    Такой подход надёжнее shutil.move(), который падает целиком,
    если не может удалить хотя бы один файл из папки.
    """
    DEST.mkdir(parents=True, exist_ok=True)

    dst = unique_dest(DEST, src.name)

    # Шаг 1: копируем (copytree для папок, copy2 для одиночного файла)
    if src.is_dir():
        shutil.copytree(str(src), str(dst))
    else:
        shutil.copy2(str(src), str(dst))

    logging.info(f"Скопировано: {src.name}  ->  {dst}")

    # Шаг 2: пробуем удалить оригинал
    if try_delete(src):
        logging.info(f"Оригинал удалён: {src}")
    else:
        # Файл скопирован, но заблокирован (скорее всего qBittorrent сидирует).
        # Оригинал можно удалить вручную когда torrent-клиент отпустит файл.
        logging.warning(
            f"Файл скопирован в {dst}, но оригинал занят и не удалён: {src}. "
            f"Удалите вручную или остановите сидирование в qBittorrent."
        )


def main() -> None:
    """
    Точка входа. Получает путь из аргументов командной строки,
    проверяет наличие видео и запускает перемещение.
    """

    # qBittorrent передаёт путь как первый аргумент (%F)
    if len(sys.argv) < 2:
        logging.error(
            "Путь не передан. Убедитесь, что в настройках qBittorrent "
            'указан аргумент "%F".'
        )
        sys.exit(1)

    src = Path(sys.argv[1])

    # Проверяем, что путь реально существует на диске
    if not src.exists():
        logging.error(f"Путь не найден: {src}")
        sys.exit(1)

    # Если видеофайлов нет - это не фильм/сериал, пропускаем
    if not has_video(src):
        logging.info(f"Видео не обнаружено, пропуск: {src.name}")
        sys.exit(0)

    logging.info(f"Начинаем перемещение: {src}")

    try:
        move(src)
    except Exception as e:
        # Любая ошибка (нет прав, диск недоступен и т.д.) пишется в лог
        logging.error(f"Ошибка при перемещении {src.name}: {e}")
        sys.exit(1)


# Стандартная защита: код в main() запускается только при прямом вызове
# файла, но не при импорте (например, при тестировании).
if __name__ == "__main__":
    main()
