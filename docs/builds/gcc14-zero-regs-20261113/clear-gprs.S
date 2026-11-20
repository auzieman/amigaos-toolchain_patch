.text
.globl _start
_start:
 evsplati 4,-1
 evsplati 5,-1
 evsplati 6,-1
 evsplati 7,-1
 evsplati 8,-1
 evsplati 9,-1
 evsplati 10,-1
 evsplati 11,-1
 evsplati 12,-1
 li 3,41
 bl scrub
 cmpwi 3,42
 bne fail
 lis 31,results@ha
 addi 31,31,results@l
 evstdd 4,0(31)
 evstdd 5,8(31)
 evstdd 6,16(31)
 evstdd 7,24(31)
 evstdd 8,32(31)
 evstdd 9,40(31)
 evstdd 10,48(31)
 evstdd 11,56(31)
 evstdd 12,64(31)
 li 30,18
 mtctr 30
1:
 lwz 29,0(31)
 cmpwi 29,0
 bne fail
 addi 31,31,4
 bdnz 1b
 li 3,0
 b exit
fail:
 li 3,1
exit:
 li 0,1
 sc
.bss
.balign 8
results: .space 72
.section .note.GNU-stack,"",@progbits
