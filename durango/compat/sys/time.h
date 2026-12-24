/* OpenBOR-Durango : sys/time.h pour MSVC */
#ifndef DURANGO_SYS_TIME_H
#define DURANGO_SYS_TIME_H
#include <time.h>
#include <winsock2.h> /* struct timeval */
int durango_gettimeofday(struct timeval *tv, void *tz);
#define gettimeofday durango_gettimeofday
#endif
