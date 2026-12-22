// Test for find_sd_image()
#include <cassert>
#include <cstdio>
#include <cstring>
#include <string>

#include "fake_fatfs.h"
#include "sd_image_search_functions.inc"

// Returns the chosen file name, or "" if none
static std::string find(const char* suffix, bool wildbits)
{
    char path[256];
    if (!find_sd_image("CNTX1", suffix, wildbits, "context1.bin", path,
                       sizeof(path))) {
        return "";
    }
    assert(std::strncmp(path, "CNTX1/", 6) == 0);
    return path + 6;
}

int main()
{
    // The name that sorts last, ignoring case, wins
    fake_dir_listing = {
        { "Wildbits_a.gz", 0 },
        { "WILDBITS_C.gz", 0 },
        { "wildbits_b.gz", 0 },
    };

    assert(find(".gz", true) == "WILDBITS_C.gz");

    // The prefix selects Wildbits or non-Wildbits files; the suffix is matched
    // case-insensitively
    fake_dir_listing = {
        { "Wildbits_a.gz", 0 },
        { "core_v2.GZ", 0 },
        { "core_v3.bin", 0 },
    };

    assert(find(".gz", true) == "Wildbits_a.gz");
    assert(find(".gz", false) == "core_v2.GZ");
    assert(find(".bin", false) == "core_v3.bin");
    assert(find(".bin", true).empty());

    // Directories, hidden, system and dot files, and contextn.bin are skipped
    fake_dir_listing = {
        { "z_dir.bin", AM_DIR },
        { "z_hidden.bin", AM_HID },
        { "z_system.bin", AM_SYS },
        { "._z_apple.bin", 0 },
        { "context1.bin", 0 },
        { "CONTEXT1.BIN", 0 },
        { "a_core.bin", 0 },
    };

    assert(find(".bin", false) == "a_core.bin");

    // Nothing to choose from
    fake_dir_listing = {
        { "readme.txt", 0 },
        { ".z.gz.part", AM_HID },
    };

    assert(find(".gz", false).empty());
    assert(find(".bin", false).empty());

    std::puts("sd image search OK");
    return 0;
}
