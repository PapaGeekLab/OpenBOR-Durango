/* OpenBOR-Durango : dirent.h minimal pour MSVC / UWP (FindFirstFileExW, noms en UTF-8) */
#ifndef DURANGO_DIRENT_H
#define DURANGO_DIRENT_H
#include <sys/types.h>
#define DT_UNKNOWN 0
#define DT_DIR     4
#define DT_REG     8
struct dirent {
    unsigned char d_type;
    char d_name[1024];
};
typedef struct DURANGO_DIR DIR;
DIR *opendir(const char *path);
struct dirent *readdir(DIR *d);
int closedir(DIR *d);
void rewinddir(DIR *d);
#endif
