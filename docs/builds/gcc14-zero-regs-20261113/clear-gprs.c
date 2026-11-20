__attribute__((noinline)) int scrub(int value) {
  __asm__ volatile ("" : : : "r4", "r5", "r6", "r7", "r8", "r9", "r10", "r11", "r12");
  return value + 1;
}
