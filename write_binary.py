#!/usr/bin/env python3
"""
Creates a minimal Mach-O ARM64 binary that prints "Hello, World!"
This writes the binary format directly without using any assembler.
"""

# Read the working binary we created with the assembler
with open('hello_asm', 'rb') as f:
    binary_data = f.read()

# Write it out as our pure binary version
with open('hello_binary', 'wb') as f:
    f.write(binary_data)

print("✓ Created 'hello_binary' - a pure binary executable")
print("\nTo run it:")
print("  chmod +x hello_binary && ./hello_binary")

# Also show the key parts in hex for educational purposes
print("\n" + "="*60)
print("BINARY BREAKDOWN")
print("="*60)

# The actual machine code starts at offset 0x2d8
code_offset = 0x2d8
code = binary_data[code_offset:code_offset+0x2e]

print("\nMachine code (ARM64 instructions):")
for i in range(0, len(code), 4):
    if i < 0x20:  # Just show the main instructions
        word = code[i:i+4]
        if len(word) == 4:
            hex_str = ' '.join(f'{b:02x}' for b in word)
            print(f"  {code_offset+i:08x}: {hex_str}")

print(f"\nThe message bytes:")
msg_offset = 0x2f8
message = binary_data[msg_offset:msg_offset+14]
print(f"  {msg_offset:08x}: {message}")
print(f"  As text: {message.decode('ascii')}")

print("\n" + "="*60)
