from __future__ import annotations

import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from cpp_harness import ROOT, compile_cpp, require_compilers

sys.path.insert(0, str(ROOT / "tools"))

import firmware_package as package


def application_payload(size: int = 4096) -> bytes:
    data = bytearray((index * 17 + 3) & 0xFF for index in range(size))
    payload_address = package.XIP_BASE + package.APPLICATION_PAYLOAD_OFFSET
    struct.pack_into(
        "<II",
        data,
        package.SDK_VECTOR_OFFSET,
        0x20042000,
        payload_address + 0x201,
    )
    return bytes(data)


class CppFirmwareImageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        require_compilers()
        cls.temporary = tempfile.TemporaryDirectory()
        cls.directory = Path(cls.temporary.name)
        common = ("firmware_image.cpp", "sha256.cpp")
        engine = ("firmware_update_engine.cpp", "core_store.cpp", *common)
        cls.executable = compile_cpp(
            cls.directory / "firmware_image_host_test",
            "tests/firmware_image_host_test.cpp",
            *common,
        )

        cls.engine_executable = compile_cpp(
            cls.directory / "firmware_update_engine_host_test",
            "tests/firmware_update_engine_host_test.cpp",
            *engine,
        )

        cls.staging_executable = compile_cpp(
            cls.directory / "firmware_staging_host_test",
            "tests/firmware_staging_host_test.cpp",
            "firmware_staging.cpp",
            *engine,
        )

    @classmethod
    def tearDownClass(cls) -> None:
        if hasattr(cls, "temporary"):
            cls.temporary.cleanup()

    def test_python_packages_match_cpp_validator(self) -> None:
        for board in package.BOARD_IDS:
            with self.subTest(board=board):
                image = package.create_package(
                    application_payload(), board, "1.16", "cross-language-test"
                )
                path = self.directory / f"test-{board}.k2fw"
                path.write_bytes(image)
                subprocess.run([str(self.executable), str(path), board], check=True)

    def test_power_failure_state_machine(self) -> None:
        for board in package.BOARD_IDS:
            with self.subTest(board=board):
                old_path = self.directory / f"old-{board}.k2fw"
                candidate_path = self.directory / f"candidate-{board}.k2fw"
                old_path.write_bytes(
                    package.create_package(
                        application_payload(), board, "1.16", "old-image"
                    )
                )
                candidate_path.write_bytes(
                    package.create_package(
                        application_payload(6144),
                        board,
                        "1.17",
                        "candidate-image",
                    )
                )
                subprocess.run(
                    [
                        str(self.engine_executable),
                        str(old_path),
                        str(candidate_path),
                        board,
                    ],
                    check=True,
                )

    def test_incremental_staging_receiver(self) -> None:
        for board in package.BOARD_IDS:
            with self.subTest(board=board):
                old_path = self.directory / f"staging-old-{board}.k2fw"
                candidate_path = self.directory / f"staging-new-{board}.k2fw"
                older_path = self.directory / f"staging-older-{board}.k2fw"
                old_path.write_bytes(
                    package.create_package(
                        application_payload(), board, "1.16", "staging-old"
                    )
                )
                candidate_path.write_bytes(
                    package.create_package(
                        application_payload(6543),
                        board,
                        "1.17",
                        "staging-candidate",
                    )
                )
                older_path.write_bytes(
                    package.create_package(
                        application_payload(), board, "1.15", "staging-older"
                    )
                )
                subprocess.run(
                    [
                        str(self.staging_executable),
                        str(old_path),
                        str(candidate_path),
                        str(older_path),
                        board,
                    ],
                    check=True,
                )


if __name__ == "__main__":
    unittest.main()
