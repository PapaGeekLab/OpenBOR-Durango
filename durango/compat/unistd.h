/* OpenBOR-Durango : petit unistd.h pour MSVC (UWP / Xbox One) */
#ifndef DURANGO_UNISTD_H
#define DURANGO_UNISTD_H
#include <io.h>
#include <direct.h>
#include <process.h>
#include <stdlib.h>
#ifndef F_OK
#define F_OK 0
#define W_OK 2
#define R_OK 4
#define X_OK 0
#endif
#define access   _access
#define getcwd   _getcwd
#define chdir    _chdir
#define rmdir    _rmdir
#define unlink   _unlink
#define isatty   _isatty
#define fileno   _fileno
typedef long long ssize_t_durango;
#ifndef _SSIZE_T_DEFINED
#define _SSIZE_T_DEFINED
typedef long long ssize_t;
#endif
int  durango_usleep(unsigned int usec);
unsigned int durango_sleep(unsigned int sec);
#define usleep durango_usleep
#define sleep  durango_sleep
#endif
