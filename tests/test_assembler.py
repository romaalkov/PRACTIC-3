"""Тесты ассемблера."""

import unittest
from pathlib import Path

from src.assembler import encode_program, load_program


class AssemblerTests(unittest.TestCase):
    """Проверки команд из спецификации варианта 1."""

    def test_specification(self):
        """Проверить поля всех четырёх команд."""
        path = Path(__file__).with_name("specification.json")
        expected = [
            {"A": 212, "B": 2, "C": 392},
            {"A": 191, "B": 3, "C": 15, "D": 88},
            {"A": 198, "B": 5, "C": 54},
            {"A": 167, "B": 237, "C": 358},
        ]
        self.assertEqual(load_program(path), expected)

    def test_machine_code(self):
        """Проверить байты всех четырёх команд."""
        path = Path(__file__).with_name("specification.json")
        expected = bytes.fromhex(
            "D4 82 18 00 00 "
            "BF F3 58 00 00 "
            "C6 65 03 00 00 "
            "A7 ED C0 2C 00"
        )
        program = load_program(path)
        self.assertEqual(encode_program(program), expected)