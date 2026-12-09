#!/usr/bin/env python3
"""Create a reproducible 5% AML sample for the Orange practical work.

Expected project layout (the script should be placed in B:\\Практика3):
    data\\aml\\HI-Small_Trans.csv

Output:
    data\\aml\\HI-Small_Trans_sample_5pct.csv

Uses only the Python standard library and never modifies the original CSV.
"""

import csv
import random
import sys
from collections import Counter
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
SOURCE = PROJECT_DIR / "data" / "aml" / "HI-Small_Trans.csv"
SAMPLE_PERCENT = 5  # Change to 10 for a larger sample; output name updates too.
SEED = 42


def main() -> int:
    if not SOURCE.is_file():
        print(f"Не найден исходный файл:\n  {SOURCE}")
        print("Проверьте, что скрипт лежит в B:\\Практика3, а CSV — в data\\aml.")
        return 1

    if not 1 <= SAMPLE_PERCENT <= 100:
        print("SAMPLE_PERCENT должен быть от 1 до 100.")
        return 1

    output = SOURCE.with_name(
        f"HI-Small_Trans_sample_{SAMPLE_PERCENT}pct.csv"
    )
    keep_probability = SAMPLE_PERCENT / 100.0
    rng = random.Random(SEED)
    total_by_label = Counter()
    sample_by_label = Counter()
    total_rows = 0
    sampled_rows = 0

    print(f"Источник: {SOURCE}")
    print(f"Результат: {output}")
    print(f"Выборка: примерно {SAMPLE_PERCENT}% (seed={SEED})")
    print("Чтение большого CSV может занять несколько минут...", flush=True)

    try:
        with SOURCE.open("r", encoding="utf-8-sig", newline="") as source_file:
            reader = csv.reader(source_file)
            header = next(reader, None)
            if not header:
                raise ValueError("В CSV отсутствует строка заголовков.")

            normalized_header = [name.strip().lstrip("\ufeff") for name in header]
            try:
                target_index = normalized_header.index("Is Laundering")
            except ValueError as exc:
                raise ValueError(
                    "В заголовке не найден столбец 'Is Laundering'. "
                    f"Найденные столбцы: {normalized_header}"
                ) from exc

            # Output is opened only after the input header was checked.
            with output.open("w", encoding="utf-8", newline="") as output_file:
                writer = csv.writer(output_file)
                writer.writerow(header)

                for row in reader:
                    total_rows += 1
                    if len(row) != len(header):
                        raise ValueError(
                            f"Строка {total_rows + 1}: ожидалось {len(header)} полей, "
                            f"получено {len(row)}. Выборка остановлена."
                        )

                    label = row[target_index].strip()
                    total_by_label[label] += 1

                    # Each row has the same sampling probability, so the rare-class
                    # proportion is preserved approximately rather than oversampled.
                    if rng.random() < keep_probability:
                        writer.writerow(row)
                        sampled_rows += 1
                        sample_by_label[label] += 1

                    if total_rows % 500_000 == 0:
                        print(
                            f"Прочитано {total_rows:,}; выбрано {sampled_rows:,} строк...",
                            flush=True,
                        )

    except (OSError, csv.Error, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1

    print("\nГотово.")
    print(f"Строк в исходном файле (без заголовка): {total_rows:,}")
    print(f"Строк в выборке (без заголовка): {sampled_rows:,}")
    print(f"Классы в исходном файле: {dict(total_by_label)}")
    print(f"Классы в выборке: {dict(sample_by_label)}")
    print(f"Файл создан: {output}")
    print("Исходный HI-Small_Trans.csv не изменён.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
