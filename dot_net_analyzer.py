#!/usr/bin/env python3
"""
Static .NET Malware Analyzer for Linux

- Always runs 'diec <file>' and prints output.
- Always decompiles to ./decompiled/ (as a project folder).
- Use -d to deobfuscate with de4dot first.
- No file renaming, no overwrite prompts, no single-file mode.
"""

import subprocess
import sys
import os

def show_help():
    print(f"""Usage: {sys.argv[0]} <malware_file> [-d]

Options:
  -d          Deobfuscate with de4dot before decompiling
  --help, -h  Show this help message

Output:
  Decompiled project saved to ./decompiled/ (ilspycmd default behavior)
  Directory is created if it doesn't exist.
  Existing contents may be overwritten or merged (depends on ilspycmd).
""")

def run_cmd(cmd, description, print_stdout=True):
    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        if print_stdout and result.stdout:
            print(result.stdout, end='', flush=True)
        if result.returncode != 0:
            err = result.stderr.strip()
            print(f"[!] {description} failed", file=sys.stderr)
            if err:
                print(f"    Error: {err}", file=sys.stderr)
            return False
        return True
    except FileNotFoundError:
        print(f"[!] '{cmd[0]}' not found. Please install it.", file=sys.stderr)
        return False
    except Exception as e:
        print(f"[!] Unexpected error in {description}: {e}", file=sys.stderr)
        return False

def main():
    if len(sys.argv) == 1 or (len(sys.argv) == 2 and sys.argv[1] in ("--help", "-h")):
        show_help()
        sys.exit(0)

    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print("Error: Invalid arguments. Use --help for usage.", file=sys.stderr)
        sys.exit(1)

    original_file = sys.argv[1]
    use_deobfuscate = (len(sys.argv) == 3 and sys.argv[2] == "-d")

    if not os.path.isfile(original_file):
        print(f"[!] File not found: {original_file}", file=sys.stderr)
        sys.exit(2)

    print(f"[*] Analyzing: {os.path.abspath(original_file)}")
    if use_deobfuscate:
        print("[*] Mode: Deobfuscate with de4dot (-d enabled)")
    else:
        print("[*] Mode: Decompile original file directly")
    print()

    # Step 1: Run diec
    print("Step 1: Running diec (Detect It Easy)...")
    print("-" * 60)
    run_cmd(["diec", original_file], "diec analysis")
    print("-" * 60 + "\n")

    # Step 2: Optionally deobfuscate
    input_file = original_file
    if use_deobfuscate:
        print("Step 2: Deobfuscating with de4dot...")
        print("-" * 60)
        if run_cmd(["de4dot", original_file, "-vv"], "de4dot deobfuscation"):
            base, ext = os.path.splitext(original_file)
            cleaned = f"{base}-cleaned{ext}"
            if os.path.isfile(cleaned):
                input_file = cleaned
                print(f"    Using cleaned file: {input_file}")
            else:
                print(f"[!] Cleaned file not found. Using original.")
        else:
            print("[!] de4dot failed. Using original file.")
        print("-" * 60 + "\n")

    # Step 3: Decompile to ./decompiled/ (as directory)
    output_dir = "./decompiled"
    os.makedirs(output_dir, exist_ok=True)
    print(f"Step 3: Decompiling to: {os.path.abspath(output_dir)}")
    print("-" * 60)
    if not run_cmd(["ilspycmd", input_file, "-o", output_dir], "ilspycmd decompilation"):
        print("[!] Decompilation failed.", file=sys.stderr)
        sys.exit(4)
    print("-" * 60)
    print(f"\nSuccess! Output saved to: {os.path.abspath(output_dir)}")

if __name__ == "__main__":
    main()
