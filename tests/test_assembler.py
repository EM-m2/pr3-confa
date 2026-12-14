"""Автоматические тесты ассемблера."""

import unittest
from pathlib import Path

from src.assembler import parse_program


EXAMPLE = (
    Path(__file__).resolve().parents[1]
    / "examples/spec.yaml"
)


class AssemblerTests(unittest.TestCase):
    """Проверяет преобразование команд."""

    def test_spec_fields(self):
        """Проверяет команды из методички."""
        text = EXAMPLE.read_text(encoding="utf-8")

        expected = [
            {"A": 31, "B": 17, "C": 649},
            {"A": 42, "B": 15, "C": 538},
            {"A": 11, "B": 127, "C": 48},
            {"A": 20, "B": 87, "C": 16, "D": 77},
        ]

        self.assertEqual(parse_program(text), expected)

    def test_invalid_register(self):
        """Проверяет недопустимый номер регистра."""
        with self.assertRaises(ValueError):
            parse_program("- {op: LOAD, B: 128, C: 1}")

    def test_invalid_constant(self):
        """Проверяет слишком большую константу."""
        with self.assertRaises(ValueError):
            parse_program("- {op: LOAD, B: 0, C: 65536}")

    def test_unknown_command(self):
        """Проверяет неизвестную команду."""
        with self.assertRaises(ValueError):
            parse_program("- {op: UNKNOWN}")

    def test_missing_field(self):
        """Проверяет отсутствие обязательного поля."""
        with self.assertRaises(ValueError):
            parse_program("- {op: READ, B: 0}")


if __name__ == "__main__":
    unittest.main()
