release_dir := "build/release"
uart_debug_dir := "build/uart-debug"
custom_golden_dir := "build/custom-golden"

[private]
@default:
    just --list --unsorted

[private]
@build-target dir target *flags:
    cmake -S . -B {{dir}} -DCMAKE_BUILD_TYPE="Release" {{flags}}
    cmake --build {{dir}} --target {{target}}


[group('supervisor')]
@build-release: \
    (build-target release_dir "fpga_mgr fpga_mgr_update_packages" "-DFPGA_MGR_UART_DEBUG=OFF")

[group('supervisor')]
@build-b0c-release: \
    (build-target release_dir "fpga_mgr_B0C fpga_mgr_B0C_update_package" "-DFPGA_MGR_UART_DEBUG=OFF")

[group('supervisor')]
@build-b3b-release: \
    (build-target release_dir "fpga_mgr_B3B fpga_mgr_B3B_update_package" "-DFPGA_MGR_UART_DEBUG=OFF")

[group('supervisor')]
@build-uart-debug: \
    (build-target uart_debug_dir "fpga_mgr fpga_mgr_update_packages" "-DFPGA_MGR_UART_DEBUG=ON")

[group('supervisor')]
@build-custom-golden board image label="":
    case "{{board}}" in B0C|B3B) ;; *) echo "board must be B0C or B3B" >&2; exit 1 ;; esac

    cmake -S . -B {{custom_golden_dir}}/{{board}} -DCMAKE_BUILD_TYPE=Release \
        -DFPGA_MGR_UART_DEBUG=OFF \
        -DGOLDEN_{{board}}_CONTEXT1={{quote(join(invocation_directory(), image))}} \
        -DGOLDEN_{{board}}_CONTEXT1_LABEL={{quote(label)}}

    cmake --build {{custom_golden_dir}}/{{board}} \
        --target fpga_mgr_{{board}} fpga_mgr_{{board}}_update_package

[group('supervisor')]
@clean:
    rm -rf build


k2_build_dir := "k2/build"


[group('k2')]
@build-k2-uploader:
    make -C k2 uploader

[group('k2')]
@build-k2-core-manager:
    make -C k2 coremgr

[group('k2')]
@run-k2-uploader: build-k2-uploader
    foenixmgr --target f256k run-pgz {{k2_build_dir}}/k2uploader.pgz

[group('k2')]
@run-k2-core-manager: build-k2-core-manager
    foenixmgr --target f256k run-pgz {{k2_build_dir}}/k2coremgr.pgz

[group('k2')]
@clean-k2:
    rm -rf {{k2_build_dir}}


[group('release')]
@package-release: build-release build-k2-core-manager
    python3 tools/package_release.py --build-dir {{release_dir}}

[group('test')]
@test:
    uv run --with py65==1.2.0 python3 -m unittest discover -s tests -p 'test_*.py' -v
