"""Helpers for building and running the C++ host tests."""

from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]

CXX_FLAGS = ("-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror")


def require_compilers(*names: str) -> None:
    names = names or ("c++",)
    missing = [name for name in names if shutil.which(name) is None]
    if missing:
        raise unittest.SkipTest(f"requires host compilers: {', '.join(missing)}")


def extract_definition(source: str, name: str) -> str:
    """Returns the definition of function `name` from C++ `source`"""
    match = re.search(rf"^(?:static )?[^\n]*\b{name}\([^;{{]*\)\n\{{.*?^\}}",
                      source, re.M | re.S)
    if not match:
        raise AssertionError(f"function not found: {name}")
    return match[0]


def compile_cpp(executable: Path, *sources, includes=(), flags=()) -> Path:
    subprocess.run([
        "c++", *CXX_FLAGS, *flags, f"-I{ROOT}",
        *(f"-I{directory}" for directory in includes),
        *(str(ROOT / source) for source in sources),
        "-o", str(executable),
    ], check=True)
    return executable


def compile_miniz(directory: Path) -> list[str]:
    objects = []
    for name in ("miniz.c", "miniz_tinfl.c"):
        obj = directory / (name + ".o")
        subprocess.run(["cc", "-O2", "-DMINIZ_NO_DEFLATE_APIS", f"-I{ROOT}",
                        "-c", str(ROOT / name), "-o", str(obj)], check=True)
        objects.append(str(obj))
    return objects
