.global _main
.align 2

_main:
    // write(1, message, 14)
    mov x0, #1              // stdout
    adr x1, message         // address of message
    mov x2, #14             // length
    mov x16, #4             // write syscall
    svc #0x80               // make syscall

    // exit(0)
    mov x0, #0              // exit code
    mov x16, #1             // exit syscall
    svc #0x80               // make syscall

message:
    .ascii "Hello, World!\n"
