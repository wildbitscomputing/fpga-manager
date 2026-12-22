from pathlib import Path
import gzip
import random
import subprocess
import tempfile
import unittest
from cpp_harness import ROOT, compile_cpp, compile_miniz, require_compilers
class CoreStoreTests(unittest.TestCase):
    def test_allocation_and_power_failures(self):
        require_compilers('c++')
        with tempfile.TemporaryDirectory() as temporary:
            exe = compile_cpp(Path(temporary) / 'pool', 'tests/core_store_host_test.cpp',
                'core_store.cpp', 'firmware_image.cpp', 'sha256.cpp')
            subprocess.run([str(exe)],check=True)

    def test_legacy_migration_and_large_image(self):
        require_compilers('c++', 'cc')
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            exe = compile_cpp(directory / 'migration', 'tests/core_flash_host_test.cpp',
                'core_flash.cpp', 'core_store.cpp', 'gzip_inspect.cpp', 'firmware_image.cpp',
                'sha256.cpp', *compile_miniz(directory),
                flags=['-DMINIZ_NO_ZLIB_COMPATIBLE_NAMES'])
            raw = random.Random(1).randbytes(3*1024*1024) + b'\0'*(9730652-3*1024*1024)
            large = directory/'large.gz';large.write_bytes(gzip.compress(raw,mtime=0))
            subprocess.run([str(exe),str(ROOT/'fpga/B0C/context1.gz'),str(large)],check=True)
