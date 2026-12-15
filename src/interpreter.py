"""Interpreter for UVM variant 12, stage 3."""
import sys
import os
import argparse
import csv

MEMORY_SIZE = 256


def decode_command(data, pos):
    """Decode one command from binary data."""
    opcode = data[pos] & 0x7F
    if opcode == 64:
        word = int.from_bytes(data[pos:pos+3], "little")
        b = (word >> 7) & 0x7FF
        return {"cmd": "LOAD_CONST", "b": b}, pos + 3
    elif opcode == 78:
        word = int.from_bytes(data[pos:pos+2], "little")
        b = (word >> 7) & 0x1FF
        return {"cmd": "MEM_READ", "b": b}, pos + 2
    elif opcode == 99:
        word = int.from_bytes(data[pos:pos+4], "little")
        b = (word >> 7) & 0x7FFFFF
        return {"cmd": "MEM_WRITE", "b": b}, pos + 4
    elif opcode == 0:
        word = int.from_bytes(data[pos:pos+4], "little")
        b = (word >> 7) & 0x7FFFFF
        return {"cmd": "MUL", "b": b}, pos + 4
    else:
        raise ValueError("Unknown opcode: " + str(opcode))


def execute_command(cmd, acc, memory):
    """Execute decoded command. Returns new acc value."""
    name = cmd["cmd"]
    b = cmd["b"]
    if name == "LOAD_CONST":
        return b
    elif name == "MEM_READ":
        addr = acc + b
        return memory[addr]
    elif name == "MEM_WRITE":
        memory[b] = acc
        return acc
    elif name == "MUL":
        return acc * memory[b]
    return acc


def save_dump(memory, filename, start, end):
    """Save memory dump to CSV."""
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["address", "value"])
        for addr in range(start, end + 1):
            writer.writerow([addr, memory[addr]])


def main():
    """Entry point for stage 3."""
    parser = argparse.ArgumentParser()
    parser.add_argument("binary_file")
    parser.add_argument("--dump")
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--end", type=int, default=15)
    args = parser.parse_args()

    with open(args.binary_file, "rb") as f:
        data = f.read()

    acc = 0
    memory = [0] * MEMORY_SIZE

    pos = 0
    while pos < len(data):
        cmd, pos = decode_command(data, pos)
        acc = execute_command(cmd, acc, memory)

    print("Accumulator:", acc)

    if args.dump:
        save_dump(memory, args.dump, args.start, args.end)
        print("Dump saved to", args.dump)


if __name__ == "__main__":
    main()