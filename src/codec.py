
"""Кодирование и декодирование команд УВМ."""

from src.spec import (
    BY_OPCODE,
    INSTRUCTION_SIZE,
    OPCODE_BITS,
    validate_fields,
)


def encode_command(command):
    """Преобразует одну команду в машинный код."""
    fields = validate_fields(command)

    word = command["A"]

    for name, (shift, _) in fields.items():
        word |= command[name] << shift

    return word.to_bytes(INSTRUCTION_SIZE, "little")


def encode_program(commands):
    """Преобразует список команд в последовательность байтов."""
    return b"".join(
        encode_command(command) for command in commands
    )


def format_bytes(data):
    """Форматирует байты для вывода в тестовом режиме."""
    return ", ".join(f"0x{byte:02X}" for byte in data)


def decode_command(data):
    """Преобразует машинный код в словарь полей."""
    if len(data) != INSTRUCTION_SIZE:
        raise ValueError("Неверный размер команды")

    word = int.from_bytes(data, "little")
    opcode_mask = (1 << OPCODE_BITS) - 1
    opcode = word & opcode_mask

    if opcode not in BY_OPCODE:
        raise ValueError(f"Неизвестный код операции: {opcode}")

    command = {"A": opcode}

    for name, (shift, width) in BY_OPCODE[opcode].items():
        mask = (1 << width) - 1
        command[name] = (word >> shift) & mask

    validate_fields(command)

    return command
