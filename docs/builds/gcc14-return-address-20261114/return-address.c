/* Dynamic-loading prerequisite: protected PIC return-address lookup must
   use the real stack backchain. Compile the callee separately from main. */
extern void consume(void *);
__attribute__((noinline)) void *probe(void)
{
    void *caller = __builtin_return_address(0);
    consume(caller);
    return caller;
}
