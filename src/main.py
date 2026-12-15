"""Assembler for UVM variant 12, stages 1-2."""
import sys
import os
import argparse
import struct

COMMANDS = {
    "LOAD_CONST": {"opcode": 64, "size": 3},
    "MEM_READ": {"opcode": 78, "size": 2},
    "MEM_WRITE": {"opcode": 99, "size": 4},
    "MUL": {"opcode": 0, "size": 4},
}


def tokenize_line(line):
    """Split line into command and arguments."""
    line = line.split(";")[0].strip()
    if not line:
        return None
    parts = line.replace(",", " ").split()
    if not parts:
        return None
    return parts


def parse_asm(text):
    """Parse assembler text into intermediate representation."""
    text = text.replace("\ufeff", "")
    result = []
    for raw in text.splitlines():
        parts = tokenize_line(raw)
        if not parts:
            continue
        cmd = parts[0].upper()
        if cmd not in COMMANDS:
            raise ValueError("Unknown command: " + cmd)
        info = COMMANDS[cmd]
        args = parts[1:]
        if len(args) != 1:
            raise ValueError("Wrong arg count for " + cmd)
        arg_val = int(args[0], 0)
        result.append({
            "command": cmd,
            "opcode": info["opcode"],
            "size": info["size"],
            "arg": arg_val,
        })    
    return result


def print_test_ir(ir):
    """Print IR in test format."""
    for item in ir:
        print("A=" + str(item["opcode"]) + ", B=" + str(item["arg"]))


def encode_command(item):
    """Encode one command into binary bytes."""
    opcode = item["opcode"]
    b = item["arg"]
    size = item["size"]
    if size == 3:
        word = (opcode & 0x7F) | ((b & 0x7FF) << 7)
        return word.to_bytes(3, "little")
    elif size == 2:
        word = (opcode & 0x7F) | ((b & 0x1FF) << 7)
        return word.to_bytes(2, "little")
    elif size == 4:
        word = (opcode & 0x7F) | ((b & 0x7FFFFF) << 7)
        return word.to_bytes(4, "little")
    else:
        raise ValueError("Unknown size")


def assemble_to_binary(ir):
    """Convert IR to binary bytes."""
    out = bytearray()
    for item in ir:
        out.extend(encode_command(item))
    return bytes(out)


def print_hex(data):
    """Print bytes in hex format."""
    print(", ".join("0x{:02x}".format(b) for b in data))


def main():
    """Entry point for stages 1-2."""
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", help="Assembler source file")
    parser.add_argument("--binary", help="Output binary file")
    parser.add_argument("--test", action="store_true", help="Test mode")
    args = parser.parse_args()

    if not os.path.exists(args.input_file):
        print("Error: file not found: " + args.input_file)
        sys.exit(1)

    with open(args.input_file, "r", encoding="utf-8") as f:
        text = f.read()

    ir = parse_asm(text)

    if args.test:
        print_test_ir(ir)

    binary = assemble_to_binary(ir)

    if args.test:
        print_hex(binary)

    if args.binary:
        with open(args.binary, "wb") as f:
            f.write(binary)
        print("Binary size: " + str(len(binary)) + " bytes")
    else:
        print("Parsed " + str(len(ir)) + " commands")


if __name__ == "__main__":
    main()
