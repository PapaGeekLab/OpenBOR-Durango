// OpenBOR-Durango : mémoire de l'appli par l'API Windows Runtime (compilé avec /ZW)
#include "durango.h"
using namespace Windows::System;

extern "C" unsigned long long durango_ram_total(void)
{
    return MemoryManager::AppMemoryUsageLimit;
}

extern "C" unsigned long long durango_ram_used(void)
{
    return MemoryManager::AppMemoryUsage;
}

extern "C" unsigned long long durango_ram_free(void)
{
    unsigned long long lim = MemoryManager::AppMemoryUsageLimit, use = MemoryManager::AppMemoryUsage;
    return lim > use ? lim - use : 0;
}
