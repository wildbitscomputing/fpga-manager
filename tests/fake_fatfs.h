// Minimal FatFs API for host tests
#pragma once

#include <cstddef>
#include <cstdio>
#include <vector>

using FRESULT = int;

constexpr FRESULT FR_OK = 0;
constexpr unsigned char AM_HID = 0x02, AM_SYS = 0x04, AM_DIR = 0x10;

struct DIR {
    size_t next;
};

struct FILINFO {
    unsigned char fattrib;
    char fname[256];
};

struct FakeDirEntry {
    const char* name;
    unsigned char attrib;
};

inline std::vector<FakeDirEntry> fake_dir_listing;

inline FRESULT f_opendir(DIR* dp, const char*)
{
    dp->next = 0;
    return FR_OK;
}

inline FRESULT f_closedir(DIR*) { return FR_OK; }

// returns the entries of `fake_dir_listing`
inline FRESULT f_readdir(DIR* dp, FILINFO* fno)
{
    if (dp->next == fake_dir_listing.size()) {
        fno->fname[0] = '\0';
    } else {
        const FakeDirEntry& entry = fake_dir_listing[dp->next++];
        std::snprintf(fno->fname, sizeof(fno->fname), "%s", entry.name);
        fno->fattrib = entry.attrib;
    }

    return FR_OK;
}
