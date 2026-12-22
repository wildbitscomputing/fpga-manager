"""Host regression tests for FPGA completion/handoff and startup RESET handling.

The C++ harness models PIO status, time, and GPIO ownership; it does not replace
on-device timing validation. Functions are extracted so production code is
tested without requiring an ARM toolchain or mocking the entire application.
"""

from pathlib import Path
import re
import subprocess
import tempfile
import unittest

from cpp_harness import ROOT, compile_cpp, extract_definition, require_compilers


class FpgaProgrammingTests(unittest.TestCase):
    def test_completion_and_gpio_handoff(self):
        require_compilers()
        source = (ROOT / "fpga_mgr.cpp").read_text()

        def function(name):
            return extract_definition(source, name)

        constants = "\n".join(re.findall(
            r"^#define (?:FPGA_PIO_DRAIN_TIMEOUT_MS|STARTUP_RESET_HOLD_MS|FPGA_CONFIG_CCLK|"
            r"FPGA_CONFIG_INITn|FPGA_SYSTEM_RSTn|FPGA_BUS_D0)\s+\d+.*$",
            source, re.MULTILINE,
        ))
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "fpga_completion_constants.inc").write_text(constants)
            functions = ["#if USE_PIO_FPGA"]
            functions += [function(name) for name in (
                "fpga_pio_set_gpio_mode", "fpga_pio_enable", "fpga_pio_wait_for_idle",
            )]
            functions += ["#endif", function("pulse_fpga_config_clock"),
                          function("finish_fpga_programming"),
                          function("startup_requests_recovery")]
            (directory / "fpga_completion_functions.inc").write_text("\n".join(functions))
            for pio in (0, 1):
                with self.subTest(pio=pio):
                    executable = compile_cpp(
                        directory / f"completion-{pio}",
                        "tests/fpga_programming_host_test.cpp",
                        includes=[directory], flags=[f"-DUSE_PIO_FPGA={pio}"])
                    subprocess.run([str(executable)], check=True)


if __name__ == "__main__":
    unittest.main()
