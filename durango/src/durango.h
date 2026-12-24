/* OpenBOR-Durango : fonctions propres à la Xbox One (UWP) */
#ifndef DURANGO_H
#define DURANGO_H
#ifdef __cplusplus
extern "C" {
#endif
void durango_init(void);                 /* se place dans le dossier local de l'appli */
const char *durango_data_dir(void);      /* ...\LocalState */
unsigned long long durango_ram_total(void);
unsigned long long durango_ram_free(void);
unsigned long long durango_ram_used(void);
void durango_log(const char *fmt, ...);  /* LocalState\Logs\durango.txt */
#ifdef __cplusplus
}
#endif
#endif
