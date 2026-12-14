
"""Проверки декодирования, выполнения и XML-дампа."""

import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from src.assembler import parse_program
from src.codec import decode_command, encode_program
from src.interpreter import run_program, save_dump
from src.spec import INSTRUCTION_SIZE


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class InterpreterTests(unittest.TestCase):
    """Тесты интерпретатора УВМ."""

    def test_roundtrip(self):
        """Проверяет декодирование всех четырёх команд."""
        commands = parse_program(
            (EXAMPLES / "spec.yaml").read_text()
        )

        data = encode_program(commands)

        decoded = [
            decode_command(data[i:i + INSTRUCTION_SIZE])
            for i in range(0, len(data), INSTRUCTION_SIZE)
        ]

        self.assertEqual(decoded, commands)

    def test_copy(self):
        """Проверяет копирование массива."""
        commands = parse_program(
            (EXAMPLES / "copy.yaml").read_text()
        )

        memory = run_program(encode_program(commands))

        self.assertEqual(
            [memory[i] for i in range(100, 103)],
            [10, 20, 30]
        )

        self.assertEqual(
            [memory[i] for i in range(200, 203)],
            [10, 20, 30]
        )

    def test_xml(self):
        """Проверяет содержимое XML-дампа."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "dump.xml"

            save_dump({200: 10, 201: 20}, path, 200, 202)

            cells = ET.parse(path).getroot().findall("cell")

            self.assertEqual(
                [(cell.get("address"), cell.text) for cell in cells],
                [("200", "10"), ("201", "20"), ("202", "0")]
            )

    def test_truncated(self):
        """Проверяет неполную машинную команду."""
        with self.assertRaises(ValueError):
            run_program(b"\x00")

    def test_min_not_implemented(self):
        """Проверяет ограничение третьего этапа."""
        data = encode_program([
            {"A": 20, "B": 0, "C": 1, "D": 2}
        ])

        with self.assertRaisesRegex(ValueError, "этапу 4"):
            run_program(data)


if __name__ == "__main__":
    unittest.main()
