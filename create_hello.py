#!/usr/bin/env python3
import struct

# Mach-O header constants for ARM64
MH_MAGIC_64 = 0xFEEDFACF
CPU_TYPE_ARM64 = 0x0100000C
CPU_SUBTYPE_ARM64_ALL = 0x00000000
MH_EXECUTE = 0x2
MH_NOUNDEFS = 0x1

# Load command constants
LC_SEGMENT_64 = 0x19
VM_PROT_READ = 0x1
VM_PROT_WRITE = 0x2
VM_PROT_EXECUTE = 0x4
LC_UNIXTHREAD = 0x5

# ARM64 machine code for hello world
# This is the actual program code
code = bytearray([
    # Set up write syscall - write(1, message, 14)
    0x00, 0x00, 0x80, 0xd2,  # mov x0, #0     (will be changed to 1 for stdout)
    0x20, 0x00, 0x80, 0xd2,  # mov x0, #1     (stdout)
    0x01, 0x00, 0x00, 0x58,  # ldr x1, #0     (load address of message, PC-relative)
    0xb0, 0x00, 0x00, 0x10,  # adr x1, message (get address of message)
    0xc2, 0x01, 0x80, 0xd2,  # mov x2, #14    (length of "Hello, World!\n")
    0x90, 0x00, 0x80, 0xd2,  # mov x16, #4    (write syscall)
    0x01, 0x10, 0x00, 0xd4,  # svc #0x80      (make syscall)

    # Exit syscall - exit(0)
    0x00, 0x00, 0x80, 0xd2,  # mov x0, #0     (exit code 0)
    0x20, 0x00, 0x80, 0xd2,  # mov x16, #1    (exit syscall)
    0x01, 0x10, 0x00, 0xd4,  # svc #0x80      (make syscall)
])

# The message to print
message = b"Hello, World!\n"

# Combine code and data
program = code + message

# Pad to page alignment
page_size = 0x4000
program += b'\x00' * (page_size - len(program))

# Build Mach-O header
mach_header = struct.pack('<IIIIIIII',
    MH_MAGIC_64,           # magic
    CPU_TYPE_ARM64,        # cputype
    CPU_SUBTYPE_ARM64_ALL, # cpusubtype
    MH_EXECUTE,            # filetype
    2,                     # ncmds (number of load commands)
    0,                     # sizeofcmds (will calculate)
    MH_NOUNDEFS,           # flags
    0                      # reserved
)

# Build segment command for __TEXT
vmaddr = 0x100000000
fileoff = 0
vmsize = page_size
filesize = page_size

segment_cmd = struct.pack('<II16sQQQQIIII',
    LC_SEGMENT_64,                           # cmd
    72 + 80,                                  # cmdsize (sizeof(segment_command_64) + sizeof(section_64))
    b'__TEXT\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00',  # segname
    vmaddr,                                   # vmaddr
    vmsize,                                   # vmsize
    fileoff + len(mach_header) + 72 + 80 + 184,  # fileoff (after headers)
    filesize,                                 # filesize
    VM_PROT_READ | VM_PROT_EXECUTE,          # maxprot
    VM_PROT_READ | VM_PROT_EXECUTE,          # initprot
    1,                                        # nsects
    0                                         # flags
)

# Build section for __text
section = struct.pack('<16s16sQQIIIIIIII',
    b'__text\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00',  # sectname
    b'__TEXT\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00',  # segname
    vmaddr,                                   # addr
    len(program),                             # size
    len(mach_header) + 72 + 80 + 184,         # offset
    0,                                        # align
    0,                                        # reloff
    0,                                        # nreloc
    0x80000400,                               # flags (S_REGULAR | S_ATTR_PURE_INSTRUCTIONS | S_ATTR_SOME_INSTRUCTIONS)
    0,                                        # reserved1
    0,                                        # reserved2
    0                                         # reserved3
)

# Build LC_UNIXTHREAD command to set entry point
# ARM64 thread state
thread_cmd_size = 184
thread_cmd = struct.pack('<II',
    LC_UNIXTHREAD,      # cmd
    thread_cmd_size     # cmdsize
)

# ARM64 thread state
ARM_THREAD_STATE64 = 6
ARM_THREAD_STATE64_COUNT = 68

thread_state = struct.pack('<II',
    ARM_THREAD_STATE64,
    ARM_THREAD_STATE64_COUNT
)

# x0-x28, fp, lr, sp, pc (68 64-bit values total = 272 bytes)
# We only care about PC (program counter) which is the last value
regs = [0] * 68
regs[67] = vmaddr  # pc = start of our code

thread_state += struct.pack('<68Q', *regs)

# Update header with correct sizeofcmds
sizeofcmds = len(segment_cmd) + len(section) + len(thread_cmd) + len(thread_state)
mach_header = struct.pack('<IIIIIIII',
    MH_MAGIC_64,
    CPU_TYPE_ARM64,
    CPU_SUBTYPE_ARM64_ALL,
    MH_EXECUTE,
    2,
    sizeofcmds,
    MH_NOUNDEFS,
    0
)

# Write the binary
with open('hello', 'wb') as f:
    f.write(mach_header)
    f.write(segment_cmd)
    f.write(section)
    f.write(thread_cmd)
    f.write(thread_state)
    f.write(program)

print("Binary 'hello' created successfully!")
