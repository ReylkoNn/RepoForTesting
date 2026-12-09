#!/usr/bin/env python3
"""Check that the files shown in the Практика3 project layout are in place.

Place this script in B:\\Практика3, alongside data, report, and workflows.
It reads only the headers of the large AML file; it does not load the file into RAM.
"""

import csv
import sys
from collections import Counter
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent


def normalized_header(header):
    return [name.strip().lstrip("\ufeff") for name in header]


def inspect_csv(relative_path: str, target_name: str, count_labels: bool = False) -> bool:
    path = PROJECT_DIR / relative_path
    if not path.is_file():
        print(f"[НЕТ ФАЙЛА] {path}")
        return False

    size_mb = path.stat().st_size / (1024 * 1024)
    print(f"\n[НАЙДЕН] {path} ({size_mb:.1f} MiB)")

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.reader(file)
            header = next(reader, None)

        if not header:
            print("  [ОШИБКА] Файл пустой или без строки заголовков.")
            return False

        names = normalized_header(header)
        print(f"  Столбцов: {len(names)}")
        if target_name not in names:
            print(f"  [ОШИБКА] Не найден Target '{target_name}'.")
            print(f"  Заголовки: {names}")
            return False
        print(f"  Target найден: {target_name}")

        if count_labels:
            # This scans the small loan/bankruptcy tables only, not the AML source.
            counts = Counter()
            rows = 0
            with path.open("r", encoding="utf-8-sig", newline="") as file:
                reader = csv.DictReader(file)
                target_key = next(
                    (key for key in (reader.fieldnames or []) if key.strip() == target_name),
                    None,
                )
                if target_key is None:
                    print(f"  [ОШИБКА] Не удалось прочитать Target '{target_name}'.")
                    return False
                for row in reader:
                    rows += 1
                    counts[(row.get(target_key) or "").strip()] += 1
            print(f"  Строк: {rows:,}; распределение классов: {dict(counts)}")

        return True

    except (OSError, csv.Error, UnicodeError) as exc:
        print(f"  [ОШИБКА] Не удалось прочитать CSV: {exc}")
        return False


def main() -> int:
    print(f"Папка проекта: {PROJECT_DIR}")
    required_ok = True

    # These three files are expected in the layout from the screenshots.
    required_ok &= inspect_csv(
        "data/loan_approval_dataset.csv", "loan_status", count_labels=True
    )
    required_ok &= inspect_csv(
        "data/american_bankruptcy.csv", "status_label", count_labels=True
    )
    required_ok &= inspect_csv(
        "data/aml/HI-Small_Trans.csv", "Is Laundering", count_labels=False
    )

    sample = PROJECT_DIR / "data" / "aml" / "HI-Small_Trans_sample_5pct.csv"
    if sample.is_file():
        inspect_csv(
            "data/aml/HI-Small_Trans_sample_5pct.csv",
            "Is Laundering",
            count_labels=True,
        )
    else:
        print(f"\n[ПОКА НЕТ] {sample}")
        print("  Он появится после запуска make_aml_sample.py.")

    for folder_name in ("data", "report", "workflows"):
        folder = PROJECT_DIR / folder_name
        print(f"[{ 'ПАПКА ЕСТЬ' if folder.is_dir() else 'НЕТ ПАПКИ' }] {folder}")
        if folder_name in ("report", "workflows") and not folder.is_dir():
            required_ok = False

    if not required_ok:
        print(
            "\nПроверка нашла отсутствующий/неподходящий обязательный файл. "
            "См. строки [НЕТ ФАЙЛА] или [ОШИБКА] выше."
        )
        return 1

    print("\nОсновные файлы на месте. Можно переходить к созданию AML-подвыборки и Orange.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
