
"""Интерпретатор УВМ: регистры, память и XML-дамп."""

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from src.codec import decode_command
from src.spec import INSTRUCTION_SIZE, MEMORY_SIZE, REGISTER_COUNT, SPECS


LOAD = SPECS["LOAD"][0]
READ = SPECS["READ"][0]
WRITE = SPECS["WRITE"][0]
MIN = SPECS["MIN"][0]


def execute(command, registers, memory):
    """Выполняет одну машинную команду."""
    a, b, c = (command[key] for key in ("A", "B", "C"))

    if a == LOAD:
        registers[b] = c

    elif a == READ:
        registers[b] = memory.get(c, 0)

    elif a == WRITE:
        address = registers[c]

        if not 0 <= address < MEMORY_SIZE:
            raise ValueError(f"Недопустимый адрес памяти: {address}")

        memory[address] = registers[b]

    elif a == MIN:
        raise ValueError("Выполнение MIN относится к этапу 4")

    else:
        raise ValueError(f"Неизвестная команда: {a}")


def run_program(data):
    """Выполняет программу и возвращает память данных."""
    if len(data) % INSTRUCTION_SIZE:
        raise ValueError("Размер файла не кратен размеру команды")

    registers = [0] * REGISTER_COUNT
    memory = {}

    for pc in range(0, len(data), INSTRUCTION_SIZE):
        command = decode_command(data[pc:pc + INSTRUCTION_SIZE])
        execute(command, registers, memory)

    return memory


def validate_range(start, end):
    """Проверяет границы диапазона дампа."""
    if not 0 <= start <= end < MEMORY_SIZE:
        raise ValueError("Некорректный диапазон адресов")


def save_dump(memory, path, start, end):
    """Сохраняет содержимое памяти в XML-файл."""
    validate_range(start, end)

    root = ET.Element("memory")

    for address in range(start, end + 1):
        cell = ET.SubElement(root, "cell", address=str(address))
        cell.text = str(memory.get(address, 0))

    tree = ET.ElementTree(root)

    ET.indent(tree, space="    ")

    tree.write(
        path,
        encoding="utf-8",
        xml_declaration=True
    )


def parse_args():
    """Обрабатывает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ"
    )

    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--start", required=True, type=int)
    parser.add_argument("--end", required=True, type=int)

    return parser.parse_args()


def main():
    """Запускает программу и сохраняет дамп памяти."""
    args = parse_args()

    try:
        if args.input.resolve() == args.output.resolve():
            raise ValueError("Входной и выходной файлы совпадают")

        validate_range(args.start, args.end)

        memory = run_program(args.input.read_bytes())

        save_dump(memory, args.output, args.start, args.end)

        print(f"Дамп памяти сохранён: {args.output}")

    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
