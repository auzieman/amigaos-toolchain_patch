#include <stdio.h>
extern void *probe(void);
static void *observed;
void consume(void *caller) { observed = caller; }
int main(void)
{
    void *caller = probe();
    if (!caller || observed != caller)
        return 1;
    puts("RETURN_ADDRESS_OK");
    return 0;
}
