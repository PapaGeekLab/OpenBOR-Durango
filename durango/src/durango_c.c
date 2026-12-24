/* OpenBOR-Durango : équivalents POSIX pour MSVC / UWP, et démarrage */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <winsock2.h>
#include <stdio.h>
#include <stdarg.h>
#include <string.h>
#include <stdlib.h>
#include <direct.h>
#include <SDL.h>
#include "dirent.h"
#include "durango.h"

int durango_usleep(unsigned int usec)
{
    DWORD ms = usec / 1000;
    Sleep(ms ? ms : (usec ? 1 : 0));
    return 0;
}

unsigned int durango_sleep(unsigned int sec)
{
    Sleep(sec * 1000);
    return 0;
}

int durango_gettimeofday(struct timeval *tv, void *tz)
{
    FILETIME ft;
    unsigned long long t;
    (void)tz;
    GetSystemTimePreciseAsFileTime(&ft);
    t = ((unsigned long long)ft.dwHighDateTime << 32) | ft.dwLowDateTime;
    t = (t - 116444736000000000ULL) / 10;   /* microsecondes depuis 1970 */
    tv->tv_sec  = (long)(t / 1000000ULL);
    tv->tv_usec = (long)(t % 1000000ULL);
    return 0;
}

/* ---------- dirent ---------- */
struct DURANGO_DIR {
    HANDLE h;
    WIN32_FIND_DATAW fd;
    int first;
    wchar_t pattern[1100];
    struct dirent ent;
};

DIR *opendir(const char *path)
{
    DIR *d = (DIR *)calloc(1, sizeof(DIR));
    wchar_t wpath[1024];
    size_t n;
    if (!d) return NULL;
    if (!MultiByteToWideChar(CP_UTF8, 0, path, -1, wpath, 1024)) { free(d); return NULL; }
    n = wcslen(wpath);
    while (n && (wpath[n-1] == L'/' || wpath[n-1] == L'\\')) wpath[--n] = 0;
    _snwprintf(d->pattern, 1100, L"%s\\*", wpath);
    d->h = FindFirstFileExW(d->pattern, FindExInfoBasic, &d->fd, FindExSearchNameMatch, NULL, 0);
    if (d->h == INVALID_HANDLE_VALUE) { free(d); return NULL; }
    d->first = 1;
    return d;
}

struct dirent *readdir(DIR *d)
{
    if (!d) return NULL;
    if (!d->first) {
        if (!FindNextFileW(d->h, &d->fd)) return NULL;
    }
    d->first = 0;
    WideCharToMultiByte(CP_UTF8, 0, d->fd.cFileName, -1, d->ent.d_name, sizeof(d->ent.d_name), NULL, NULL);
    d->ent.d_type = (d->fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) ? DT_DIR : DT_REG;
    return &d->ent;
}

int closedir(DIR *d)
{
    if (!d) return -1;
    FindClose(d->h);
    free(d);
    return 0;
}

void rewinddir(DIR *d)
{
    if (!d) return;
    FindClose(d->h);
    d->h = FindFirstFileExW(d->pattern, FindExInfoBasic, &d->fd, FindExSearchNameMatch, NULL, 0);
    d->first = 1;
}

/* ---------- démarrage ---------- */
static char data_dir[1024] = "";

const char *durango_data_dir(void) { return data_dir; }

void durango_log(const char *fmt, ...)
{
    char p[1200];
    FILE *f;
    va_list ap;
    if (!data_dir[0]) return;
    snprintf(p, sizeof(p), "%s\\Logs\\durango.txt", data_dir);
    f = fopen(p, "at");
    if (!f) return;
    va_start(ap, fmt);
    vfprintf(f, fmt, ap);
    va_end(ap);
    fputc('\n', f);
    fclose(f);
}

void durango_init(void)
{
    const char *p = SDL_WinRTGetFSPathUTF8(SDL_WINRT_PATH_LOCAL_FOLDER);
    char logs[1200];
    if (p) {
        strncpy(data_dir, p, sizeof(data_dir) - 1);
        _chdir(data_dir);
        snprintf(logs, sizeof(logs), "%s\\Logs", data_dir);
        _mkdir(logs);
        snprintf(logs, sizeof(logs), "%s\\Logs\\durango.txt", data_dir);
        remove(logs);
    }
    durango_log("OpenBOR-Durango : dossier %s", data_dir);
    {
        char cwd[1024] = "";
        _getcwd(cwd, sizeof(cwd));
        durango_log("dossier courant : %s", cwd);
    }
}
