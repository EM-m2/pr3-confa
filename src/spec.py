"""Спецификация команд УВМ варианта 14."""

INSTRUCTION_SIZE = 5
OPCODE_BITS = 6
REGISTER_BITS = 7
ADDRESS_BITS = 24

REGISTER_COUNT = 1 << REGISTER_BITS
MEMORY_SIZE = 1 << ADDRESS_BITS

SPECS = {
    "LOAD": (31, {"B": (6, 7), "C": (13, 16)}),
    "READ": (42, {"B": (6, 7), "C": (13, 24)}),
    "WRITE": (11, {"B": (6, 7), "C": (13, 7)}),
    "MIN": (20, {"B": (6, 7), "C": (13, 7), "D": (20, 7)}),
}

BY_OPCODE = {
    code: fields for code, fields in SPECS.values()
}


def validate_fields(command):
    """Проверяет код операции, поля и диапазоны значений."""
    code = command.get("A")

    if type(code) is not int or code not in BY_OPCODE:
        raise ValueError(f"Неизвестный код операции: {code}")

    fields = BY_OPCODE[code]

    if set(command) != {"A", *fields}:
        raise ValueError(f"Неверный набор полей для A={code}")

    for name, (_, width) in fields.items():
        value = command[name]

        if type(value) is not int or not 0 <= value < (1 << width):
            maximum = (1 << width) - 1
            raise ValueError(
                f"Поле {name}: ожидается число от 0 до {maximum}"
            )

    return fields
