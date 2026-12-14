"""Разбор YAML-программы и интерфейс ассемблера."""

import argparse
import sys
from pathlib import Path

import yaml

from src.spec import SPECS, validate_fields


def parse_program(text):
    """Преобразует YAML в список словарей."""
    rows = yaml.safe_load(text)

    if not isinstance(rows, list):
        raise ValueError("Ожидается список команд YAML")

    return [parse_command(row) for row in rows]


def parse_command(row):
    """Преобразует команду в промежуточное представление."""
    if not isinstance(row, dict):
        raise ValueError("Команда должна быть словарём YAML")

    op = row.get("op")

    if not isinstance(op, str) or op not in SPECS:
        raise ValueError(f"Неизвестная команда: {op}")

    code, fields = SPECS[op]

    if set(row) != {"op", *fields}:
        raise ValueError(f"Неверный набор полей для {op}")

    command = {
        "A": code,
        **{name: row[name] for name in fields}
    }

    validate_fields(command)

    return command


def parse_args():
    """Обрабатывает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Ассемблер УВМ"
    )

    parser.add_argument(
        "--input",
        required=True,
        type=Path,
        help="Путь к исходному YAML-файлу"
    )

    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="Путь к выходному бинарному файлу"
    )

    parser.add_argument(
        "--test",
        action="store_true",
        help="Режим тестирования"
    )

    return parser.parse_args()


def main():
    """Разбирает программу и выводит результат."""
    args = parse_args()

    try:
        text = args.input.read_text(encoding="utf-8")
        commands = parse_program(text)

        if args.test:
            for command in commands:
                print(
                    ", ".join(
                        f"{key}={value}"
                        for key, value in command.items()
                    )
                )
        else:
            print(f"Разобрано команд: {len(commands)}")

    except (OSError, UnicodeError, ValueError, yaml.YAMLError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
