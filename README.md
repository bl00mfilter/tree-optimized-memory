# Экономия памяти в Linux-утилите tree

Исходная версия [tree 2.3.2](https://github.com/Old-Man-Programmer/tree/tree/1a41b51bea1cec4109eb9f726370449b384b4576) от 16.03.2026. Каталог original содержит неизменённый релиз, optimized — исходники с патчем. Лицензия исходной программы и патча — GNU GPL v2 или более поздняя версия, см. [LICENSE](original/LICENSE).

[Патч](patches/tree-memory-optimization.patch) · [Данные](results/summary.csv) · [Методика](benchmarks/README.md)

## Что измерено

| Вход | RSS A, МиБ | RSS B, МиБ | Экономия | Изменение времени |
|---|---:|---:|---:|---:|
| 100 тыс. файлов | 22,01 | 15,90 | 27,75% | −6,11% |
| 500 тыс. файлов | 107,38 | 76,88 | 28,41% | −1,28% |
| 500 тыс. объектов, баланс | 0,96 | 0,95 | 1,30% | −2,08% |
| Тот же набор с --du | 104,36 | 74,67 | 28,45% | +31,89% |
| 100 тыс. объектов, широкие предки | 21,35 | 15,30 | 28,34% | −4,24% |
| 100 тыс. объектов, проект | 1,11 | 1,11 | −0,56% | −6,30% |

Средние по 20 парам после прогрева. Одновременно выполнялись до шести сценариев. В дополнительном последовательном контроле замедление --du не повторилось (−4,90%). Все три 95% интервала контрольной разности времени включают ноль. Устойчивого ускорения не установлено. Единичные увеличения RSS и все выбросы сохранены.

![Пиковый RSS](results/graphs/rss.png)

## Быстрый запуск на Linux

Для сборки нужны GCC, GNU Make и заголовки libc. Тесты используют Python 3. Запускайте их от обычного пользователя для проверки отказа в доступе.

```bash
make build
./optimized/tree -L 2 optimized
make test
make verify
```

Проверка verify копирует оригинал в новый временный каталог, выполняет git apply --check и git apply, сравнивает исходники с optimized, пересобирает обе версии и запускает 252 теста. Для применения вне проекта укажите абсолютный путь к патчу из чистой копии tree 2.3.2.

```bash
git apply --check /path/to/tree-memory-optimization.patch
git apply /path/to/tree-memory-optimization.patch
make clean && CFLAGS="-O2 -g" make
```

## Полный эксперимент

Выполняйте в отдельной копии проекта. Новые запуски перезаписывают CSV и графики. Для Debian 13 установите gcc, libc6-dev, make, git, python3-venv, valgrind, libc6-dbg, time, procps и fonts-dejavu-core. Для Python 3.12–3.13 используйте закреплённые версии.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r benchmarks/requirements.txt
df -ih /dev/shm /tmp
./reproduce.sh
```

По умолчанию требуется около 1,07 млн свободных inode в /dev/shm и 0,81 млн в /tmp. Для небольшого tmpfs задайте TREE_WIDE и TREE_DATA как абсолютные пути к разным новым каталогам на подходящих томах. При едином томе потребуется суммарное число inode. Сохраните свободную память для Valgrind. Наборы лежат вне репозитория. Маркер .done означает завершённую генерацию. Для повторной генерации укажите новые пути.

Как дополнительный вариант приложен Dockerfile. Образ на исходном стенде не собирался. Для запуска используйте отдельную рабочую копию.

```bash
docker build -t tree-study .
docker run --rm --shm-size=2g --tmpfs /tmp:rw,exec,size=3g,mode=1777 \
  -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD:/project" tree-study
```

## Проверяемые изменения в ветке memory-optimization

- [b65245d](https://github.com/bl00mfilter/tree-optimized-memory/commit/b65245d0299425a699b7d98ab904d4dd7dda116f) — исходная копия с замерами до изменения программы.
- [60b2310](https://github.com/bl00mfilter/tree-optimized-memory/commit/60b2310e7e7b5e36b7ff91fc326c3ddaf414ed2a) — условное хранение метаданных.
- [e10e9a1](https://github.com/bl00mfilter/tree-optimized-memory/commit/e10e9a112f90a85c4658d56c608343544c9679f3) — встроенные имена.
- [78e3160](https://github.com/bl00mfilter/tree-optimized-memory/commit/78e31602a5a80bfd5003b273d1624c00fcbacb6d) — геометрический рост.
- [e9faeca](https://github.com/bl00mfilter/tree-optimized-memory/commit/e9faeca072b42859088bef226ce1c21040eecff4) — освобождение аргументов, комментариев и удалённых записей.
