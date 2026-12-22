import subprocess
import tempfile
import unittest
from pathlib import Path

from cpp_harness import ROOT, compile_cpp, extract_definition, require_compilers

FUNCTIONS = (
    "ascii_tolower",
    "starts_with_casefold",
    "ends_with_casefold",
    "compare_casefold",
    "find_sd_image",
)


class SdImageSearchTests(unittest.TestCase):
    def test_find_sd_image(self):
        require_compilers()
        source = (ROOT / "fpga_mgr.cpp").read_text()
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "sd_image_search_functions.inc").write_text(
                "\n".join(extract_definition(source, name) for name in FUNCTIONS)
            )

            executable = compile_cpp(
                directory / "sd-image-search-test",
                "tests/sd_image_search_test.cpp",
                includes=[directory],
            )

            subprocess.run([str(executable)], check=True)


if __name__ == "__main__":
    unittest.main()
