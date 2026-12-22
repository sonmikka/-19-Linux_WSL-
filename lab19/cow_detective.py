import mmap
import os

FILE_NAME = "big_data.bin"

def get_rss_memory_kb():
    """Читает объем физической памяти процесса из /proc/self/status"""
    with open("/proc/self/status", "r") as status_file:
        for line in status_file:
            if line.startswith("VmRSS:"):
                return int(line.split()[1])
    return 0

# Открываем файл только для чтения
with open(FILE_NAME, "rb") as f:

    # Создаем частную проекцию MAP_PRIVATE
    mm = mmap.mmap(
        f.fileno(),
        0,
        flags=mmap.MAP_PRIVATE,
        prot=mmap.PROT_READ | mmap.PROT_WRITE
    )

    print("[ШАГ 1] Файл 50 МБ спроецирован (MAP_PRIVATE).")
    print(f"Физическая память процесса (VmRSS) до обращения: {get_rss_memory_kb()} КБ")

    # Чтение по одному байту на страницу (4096 байт)
    for offset in range(0, 20 * 1024 * 1024, 4096):
        _ = mm[offset]

    print("\n[ШАГ 2] Прочитано 20 МБ данных из проекции.")
    print(f"Физическая память процесса (VmRSS) после чтения: {get_rss_memory_kb()} КБ")

    # Запись одного байта в каждую страницу
    for offset in range(0, 20 * 1024 * 1024, 4096):
        mm[offset] = 0xFF

    print("\n[ШАГ 3] Выполнена запись в 20 МБ проекции (сработал Copy-on-Write).")
    print(f"Физическая память процесса (VmRSS) после записи: {get_rss_memory_kb()} КБ")

    mm.close()

# Проверяем оригинальный файл на диске
with open(FILE_NAME, "rb") as f:
    first_byte = f.read(1)
    print(f"\n[ПРОВЕРКА ДИСКА] Первый байт файла на диске: {hex(first_byte[0])} (Ожидается 0x0)")
