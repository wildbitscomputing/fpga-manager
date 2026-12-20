set default-list

[private]
@prepare:
    mkdir -p build

[private]
[working-directory('build')]
@build-target target: prepare
    cmake .. -DCMAKE_BUILD_TYPE=Release
    cmake --build . --target {{target}}

@build: (build-target "fpga_mgr")
@build-b0c: (build-target "fpga_mgr_B0C")
@build-b3b: (build-target "fpga_mgr_B3B")
@build-with-fpga-load: (build-target "fpga_mgr_with_fpga_uf2")

@test-firmware-packages:
    python3 -m unittest discover -s tests -p 'test_*.py' -v

@build-k2-uploader:
    make -C k2 uploader

@build-k2-core-manager:
    make -C k2 coremgr

@package-release: build build-k2-core-manager
    python3 tools/package_release.py --build-dir build

@run-k2-uploader:
    make -C k2 uploader-pgz
    foenixmgr --target f256k run-pgz k2/build/k2uploader.pgz

@run-k2-core-manager:
    make -C k2 coremgr
    foenixmgr --target f256k run-pgz k2/build/k2coremgr.pgz
