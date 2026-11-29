"""Интерпретатор учебной виртуальной машины."""

import argparse
import csv
from pathlib import Path

from src.assembler import COMMANDS, COMMAND_SIZE, FIELD_LAYOUTS, mask


REGISTER_COUNT = 2 ** 4
MEMORY_SIZE = 2 ** 13
OPCODE_BITS = 8
CONSTANT_BITS = 12
ZERO = 0

LOAD = COMMANDS["load"][0]
READ = COMMANDS["read"][0]
WRITE = COMMANDS["write"][0]
SGN = COMMANDS["sgn"][0]


def decode_command(data):
    """Восстановить поля команды из пяти байтов."""
    value = int.from_bytes(data, "little")
    opcode = value & mask(OPCODE_BITS)
    command = {"A": opcode}
    for field, (shift, bits) in FIELD_LAYOUTS[opcode].items():
        command[field] = (value >> shift) & mask(bits)
    return command


def signed_constant(value):
    """Интерпретировать 12-битную константу со знаком."""
    sign_bit = 1 << (CONSTANT_BITS - 1)
    if value & sign_bit:
        return value - (1 << CONSTANT_BITS)
    return value

def sgn(value):
    """Определить знак числа."""
    return (value > ZERO) - (value < ZERO)

def execute_command(command, registers, memory):
    """Выполнить одну машинную команду."""
    opcode = command["A"]
    b = command["B"]
    c = command["C"]

    if opcode == LOAD:
        registers[b] = signed_constant(c)
    elif opcode == READ:
        address = registers[b] + command["D"]
        registers[c] = memory[address]
    elif opcode == WRITE:
        memory[c] = registers[b]
    elif opcode == SGN:
        memory[b] = sgn(memory[c])
    else:
        raise ValueError(f"Команда {opcode} не поддерживается")


def run_program(code):
    """Выполнить машинную программу и вернуть память данных."""
    registers = [0] * REGISTER_COUNT
    memory = [0] * MEMORY_SIZE

    for pc in range(0, len(code), COMMAND_SIZE):
        data = code[pc:pc + COMMAND_SIZE]
        command = decode_command(data)
        execute_command(command, registers, memory)

    return memory


def write_dump(memory, path, start, end):
    """Сохранить указанный диапазон памяти в CSV."""
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["address", "value"])

        for address in range(start, end + 1):
            writer.writerow([address, memory[address]])


def main():
    """Прочитать машинный код, выполнить его и сохранить дамп."""
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("output")
    parser.add_argument("start", type=int)
    parser.add_argument("end", type=int)
    args = parser.parse_args()

    code = Path(args.source).read_bytes()
    memory = run_program(code)
    write_dump(memory, args.output, args.start, args.end)

    print(f"Дамп памяти сохранён: {args.output}")


if __name__ == "__main__":
    main()