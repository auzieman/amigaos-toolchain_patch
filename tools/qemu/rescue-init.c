#define _GNU_SOURCE
#include <sys/mount.h>
#include <sys/stat.h>
#include <sys/ioctl.h>
#include <sys/wait.h>
#include <fcntl.h>
#include <unistd.h>
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <string.h>
static void setup_mount(const char *type,const char *path) {
    mkdir(path,0755);
    if (mount(type,path,type,0,NULL) && errno != EBUSY)
        fprintf(stderr,"rescue: mount %s: %s\n",path,strerror(errno));
}
int main(int argc,char **argv) {
    setup_mount("devtmpfs","/dev");
    setup_mount("proc","/proc");
    setup_mount("sysfs","/sys");
    setup_mount("tmpfs","/run");
    mkdir("/dev/pts",0755);
    setup_mount("devpts","/dev/pts");
    setenv("PATH","/usr/sbin:/usr/bin:/sbin:/bin",1);
    setenv("HOME","/root",1); setenv("TERM","vt100",1);
    if (argc>1 && !strcmp(argv[1],"--check")) {
        puts("RESCUE_MOUNTS_BEGIN"); fflush(stdout);
        system("cat /proc/mounts; lscpu; lsmem");
        puts("RESCUE_MOUNTS_END"); fflush(stdout);
        for (;;) pause();
    }
    setsid();
    int fd=open("/dev/ttyS0",O_RDWR);
    if (fd>=0) { ioctl(fd,TIOCSCTTY,0); for(int i=0;i<3;i++) dup2(fd,i); if(fd>2)close(fd); }
    puts("Debian SPE development rescue shell: proc/sys/dev mounted. Installation incomplete.");
    execl("/bin/bash","bash","--noprofile","--norc","-i",NULL);
    perror("exec bash"); for (;;) pause();
}
