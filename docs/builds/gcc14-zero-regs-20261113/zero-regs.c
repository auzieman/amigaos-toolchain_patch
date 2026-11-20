extern int sink(void *);
int probe(void *p) { return sink(p) + 1; }
