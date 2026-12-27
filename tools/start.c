#include <mach-o/dyld.h>
#include <unistd.h>
#include <limits.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
int main(int argc, char **argv) {
    char file[PATH_MAX], dir[PATH_MAX];
    uint32_t n=sizeof(file);
    if (_NSGetExecutablePath(file,&n) || !realpath(file,dir)) return 1;
    *strrchr(dir,'/')=0;
    if (chdir(dir) || chdir("../Resources")) return 2;
    const char *exe="Godot.app/Contents/MacOS/Godot";
    char **args=calloc(argc+3,sizeof(char*));
    args[0]=(char*)exe;args[1]="--path";args[2]="game";
    for(int i=1;i<argc;i++) args[i+2]=argv[i];
    execv(exe,args);
    perror(exe);return 3;
}
