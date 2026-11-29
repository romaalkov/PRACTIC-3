"""Тесты промежуточного представления."""

import unittest
from pathlib import Path

from src.assembler import load_program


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