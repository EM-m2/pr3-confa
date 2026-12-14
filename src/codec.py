"""Преобразование команд УВМ в машинный код."""

from src.spec import INSTRUCTION_SIZE, validate_fields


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
