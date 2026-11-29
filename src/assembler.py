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

COMMAND_SIZE = 5

FIELD_LAYOUTS = {
    212: {"B": (8, 4), "C": (12, 12)},
    191: {"B": (8, 4), "C": (12, 4), "D": (16, 7)},
    198: {"B": (8, 4), "C": (12, 13)},
    167: {"B": (8, 13), "C": (21, 13)},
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


def mask(bits):
    """Создать битовую маску заданной длины."""
    return 2 ** bits - 1


def encode_command(command):
    """Преобразовать одну команду в машинный код."""
    opcode = command["A"]
    result = opcode
    for field, (shift, bits) in FIELD_LAYOUTS[opcode].items():
        result |= (command[field] & mask(bits)) << shift
    return result.to_bytes(COMMAND_SIZE, "little")


def encode_program(program):
    """Преобразовать всю программу в последовательность байтов."""
    return b"".join(encode_command(command) for command in program)


def main():
    """Обработать аргументы и записать машинный код в файл."""
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("output")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    program = load_program(args.source)
    binary = encode_program(program)
    Path(args.output).write_bytes(binary)

    if args.test:
        for command in program:
            encoded = encode_command(command)
            print(", ".join(f"0x{byte:02X}" for byte in encoded))

    print(f"Ассемблировано команд: {len(program)}")


if __name__ == "__main__":
    main()