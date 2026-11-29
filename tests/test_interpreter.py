"""Тесты интерпретатора."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.assembler import encode_program, load_program
from src.interpreter import decode_command, run_program, write_dump


class InterpreterTests(unittest.TestCase):
    """Проверки декодирования, памяти и CSV."""

    def test_decode(self):
        """Проверить декодирование всех команд спецификации."""
        examples = [
            ("D4 82 18 00 00", {"A": 212, "B": 2, "C": 392}),
            ("BF F3 58 00 00", {"A": 191, "B": 3, "C": 15, "D": 88}),
            ("C6 65 03 00 00", {"A": 198, "B": 5, "C": 54}),
            ("A7 ED C0 2C 00", {"A": 167, "B": 237, "C": 358}),
        ]
        for binary, expected in examples:
            self.assertEqual(decode_command(bytes.fromhex(binary)), expected)

    def test_copy_array(self):
        """Проверить копирование массива."""
        path = Path(__file__).with_name("copy_array.json")
        code = encode_program(load_program(path))
        memory = run_program(code)

        self.assertEqual(memory[10:13], [12, 34, 56])
        self.assertEqual(memory[20:23], [12, 34, 56])

    def test_dump(self):
        """Проверить содержимое CSV-файла."""
        memory = [12, 34, 56]
        with TemporaryDirectory() as directory:
            path = Path(directory) / "dump.csv"
            write_dump(memory, path, 0, 2)
            expected = "address,value\n0,12\n1,34\n2,56\n"
            self.assertEqual(path.read_text(encoding="utf-8"), expected)

    def test_negative_constant(self):
        """Проверить загрузку отрицательной константы."""
        program = [
            {"A": 212, "B": 0, "C": -7},
            {"A": 198, "B": 0, "C": 10},
        ]
        memory = run_program(encode_program(program))
        self.assertEqual(memory[10], -7)
    def test_sgn(self):
        """Проверить определение знака числа."""
        path = Path(__file__).with_name("sgn_test.json")
        code = encode_program(load_program(path))
        memory = run_program(code)

        self.assertEqual(memory[10:13], [-15, 0, 27])
        self.assertEqual(memory[20:23], [-1, 0, 1])
    def test_vector_1(self):
        """Проверить смешанный вектор."""
        path = Path(__file__).with_name("vector_1.json")
        code = encode_program(load_program(path))
        memory = run_program(code)
        expected = [-1, 1, 0, -1, 1, -1, 1, 0]
        self.assertEqual(memory[10:18], expected)

    def test_vector_2(self):
        """Проверить вектор положительных чисел."""
        path = Path(__file__).with_name("vector_2.json")
        code = encode_program(load_program(path))
        memory = run_program(code)
        expected = [1, 1, 1, 1, 1, 1, 1, 1]
        self.assertEqual(memory[10:18], expected)

    def test_vector_3(self):
        """Проверить вектор с граничными значениями."""
        path = Path(__file__).with_name("vector_3.json")
        code = encode_program(load_program(path))
        memory = run_program(code)
        expected = [-1, -1, 0, -1, -1, 1, 0, -1]
        self.assertEqual(memory[10:18], expected)