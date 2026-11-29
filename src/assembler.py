"""Ассемблер учебной виртуальной машины."""

import argparse
import json
from pathlib import Path


COMMANDS = {
    "load": (212, "register", "value"),
    "read": (191, "base", "register", "offset"),
    "write": (198, "register", "address"),
    "sgn": (167, "destination", "source"),
}


def translate(command):
    """Преобразовать команду JSON в поля A, B, C, D."""
    opcode, *arguments = COMMANDS[command["op"]]
    result = {"A": opcode}
    for field, argument in zip("BCD", arguments):
        result[field] = command[argument]
    return result


def load_program(path):
    """Прочитать JSON и вернуть промежуточное представление."""
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    return [translate(command) for command in data["program"]]


def main():
    """Обработать аргументы и вывести результат в тестовом режиме."""
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("output")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    program = load_program(args.source)
    if args.test:
        for command in program:
            print(", ".join(f"{k}={v}" for k, v in command.items()))


if __name__ == "__main__":
    main()