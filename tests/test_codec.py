"""Тестирование формирования машинного кода."""

import unittest
from pathlib import Path

from src.assembler import parse_program
from src.codec import encode_command, encode_program, format_bytes


EXAMPLE = (
    Path(__file__).resolve().parents[1]
    / "examples/spec.yaml"
)


class CodecTests(unittest.TestCase):
    """Проверяет преобразование команд в байты."""

    def test_load(self):
        """Проверяет загрузку константы."""
        command = {"A": 31, "B": 17, "C": 649}

        expected = bytes([
            0x5F, 0x24, 0x51, 0x00, 0x00
        ])

        self.assertEqual(encode_command(command), expected)

    def test_read(self):
        """Проверяет чтение из памяти."""
        command = {"A": 42, "B": 15, "C": 538}

        expected = bytes([
            0xEA, 0x43, 0x43, 0x00, 0x00
        ])

        self.assertEqual(encode_command(command), expected)

    def test_write(self):
        """Проверяет запись в память."""
        command = {"A": 11, "B": 127, "C": 48}

        expected = bytes([
            0xCB, 0x1F, 0x06, 0x00, 0x00
        ])

        self.assertEqual(encode_command(command), expected)

    def test_min(self):
        """Проверяет машинный код операции MIN."""
        command = {"A": 20, "B": 87, "C": 16, "D": 77}

        expected = bytes([
            0xD4, 0x15, 0xD2, 0x04, 0x00
        ])

        self.assertEqual(encode_command(command), expected)

    def test_program(self):
        """Проверяет машинный код всей программы."""
        text = EXAMPLE.read_text(encoding="utf-8")
        commands = parse_program(text)

        expected = bytes([
            0x5F, 0x24, 0x51, 0x00, 0x00,
            0xEA, 0x43, 0x43, 0x00, 0x00,
            0xCB, 0x1F, 0x06, 0x00, 0x00,
            0xD4, 0x15, 0xD2, 0x04, 0x00,
        ])

        self.assertEqual(encode_program(commands), expected)

    def test_format_bytes(self):
        """Проверяет формат вывода машинного кода."""
        data = bytes([0x5F, 0x24, 0x51])

        self.assertEqual(
            format_bytes(data),
            "0x5F, 0x24, 0x51"
        )


if __name__ == "__main__":
    unittest.main()
