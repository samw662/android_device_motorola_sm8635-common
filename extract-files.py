#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from hashlib import sha256
from pathlib import Path

from extract_utils.fixups_blob import blob_fixup
from extract_utils.fixups_lib import lib_fixups
from extract_utils.main import ExtractUtils, ExtractUtilsModule

namespace_imports = [
    'device/motorola/sm8635-common',
    'hardware/motorola',
    'hardware/qcom-caf/sm8650',
    'hardware/qcom-caf/wlan',
    'hardware/qcom-caf/wlan/qcwcn',
    'vendor/qcom/opensource/commonsys-intf/display',
    'vendor/qcom/opensource/dataservices',
]


def stock_vendor_lib(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_stock' if partition == 'vendor' else None


def ims_system_ext_lib(lib: str, partition: str):
    return f'{lib}_system_ext' if partition == 'system_ext' else None


def fix_component_store_allocation(
    _ctx, _file, file_path, offset, stock_hash, fixed_hash, **_kwargs
):
    path = Path(file_path)
    data = path.read_bytes()
    digest = sha256(data).hexdigest()
    if digest == fixed_hash:
        return
    if digest != stock_hash:
        raise ValueError(f'{path.name}: unsupported Codec2 blob SHA-256 {digest}')

    # The platform HIDL constructor places RefBase at 0x110 and needs 0x120 bytes.
    # Change only the allocation argument from mov w0, #0x108 to mov w0, #0x120.
    if data[offset:offset + 4] != bytes.fromhex('00218052'):
        raise ValueError(f'{path.name}: unexpected ComponentStore allocation instruction')
    fixed = data[:offset] + bytes.fromhex('00248052') + data[offset + 4:]
    if sha256(fixed).hexdigest() != fixed_hash:
        raise ValueError(f'{path.name}: unexpected patched Codec2 blob SHA-256')
    path.write_bytes(fixed)


def fix_codec2_crash_dump_policy(_ctx, _file, file_path, **_kwargs):
    path = Path(file_path)
    policy = path.read_bytes()
    # Missing from both CTWO arm64 base/extension pairs. Limit setsockopt to
    # SOL_SOCKET receive/send timeouts used by crash_dump and liblog.
    rules = (
        b'getppid: 1',
        b'uname: 1',
        b'setsockopt: arg1 == 1 && arg2 == 20 || arg1 == 1 && arg2 == 21',
    )
    existing = {
        line.split(b':', 1)[0].strip()
        for line in policy.splitlines()
        if not line.lstrip().startswith(b'#') and b':' in line
    }
    missing = [rule for rule in rules if rule.split(b':', 1)[0] not in existing]
    if missing:
        path.write_bytes(policy.rstrip(b'\n') + b'\n\n' + b'\n'.join(missing) + b'\n')


module = ExtractUtilsModule(
    'sm8635-common',
    'motorola',
    namespace_imports=namespace_imports,
    lib_fixups={
        **lib_fixups,
        (
            'vendor.qti.diaghal@1.0',
            'vendor.qti.imsrtpservice@3.0',
            'vendor.qti.imsrtpservice@3.1',
        ): ims_system_ext_lib,
        (
            'android.hardware.bluetooth.audio-V3-ndk',
            'libtensorflowlite_c',
            'vendor.qti.hardware.bluetooth.audio-V2-ndk',
            'vendor.qti.hardware.bluetooth_audio@2.0',
            'vendor.qti.hardware.bluetooth_audio@2.1',
            'libwifi-hal',
        ): stock_vendor_lib,
    },
    blob_fixups={
        # Gatekeeper uses the same verified kernel interfaces as KeyMint.
        'vendor/etc/init/android.hardware.gatekeeper-service-qti.rc': blob_fixup()
            .regex_replace(
                r'(?m)^on property:vendor\.gatekeeper\.is_security_level_spu=0\n'
                r'    enable vendor\.gatekeeper_default\n?', '',
            ),
        # Start the TEE KeyMint provider after the QSEECom device checks.
        'vendor/etc/init/android.hardware.security.keymint-service-qti.rc': blob_fixup()
            .regex_replace(r'(?m)^on init\n    start vendor\.keymint-qti\n\n', '')
            .regex_replace(r'(?m)^    class early_hal$(?!\n    disabled$)', '    class early_hal\n    disabled'),
        # Start QSEECom only through the device-local kernel interface check.
        'vendor/etc/init/qseecomd.rc': blob_fixup()
            .regex_replace(r'(?m)^on init\n    start vendor\.qseecomd\n\n', '')
            .regex_replace(r'(?m)^    class core$(?!\n    disabled$)', '    class core\n    disabled'),
        'vendor/etc/init/vendor.qti.hardware.qseecom@1.0-service.rc': blob_fixup()
            .regex_replace(r'(?m)^on init\n    start qseecom-service\n\n', '')
            .regex_replace(r'(?m)^service qseecom-service ', 'service vendor.qseecom-service ')
            .regex_replace(r'(?m)^    class hal$(?!\n    disabled$)', '    class hal\n    disabled')
            .regex_replace(
                r'(?m)^    interface aidl vendor\.qti\.hardware\.qseecom(?:\.IQSEECom/default)?\n',
                '',
            ),
        # CTWO STOCK17 A171SUVH.42-20-1 executables with direct HIDL store allocation.
        'vendor/bin/hw/vendor.qti.media.c2@1.0-service': blob_fixup().call(
            fix_component_store_allocation, 0x29c8,
            '43e2535ccea69a64c7743559ed4e85920395c257d2aec25f82535059745e8da9',
            '96c3cb41d41c9409356f38f7c393d361afd3bd54a2c87762af0cb1bf0ca19659',
            need_tmp_dir=False,
        ),
        'vendor/bin/hw/vendor.qti.media.c2audio@1.0-service': blob_fixup().call(
            fix_component_store_allocation, 0x60b4,
            'f866605bf407105fa51c64ef1d5eb4438ebaf57dfca116d65bea1fe773ce5b77',
            'a398c2cc055ecc002bfab5abc6852c01131faa2c0cbb5cb14964e6c28bb97a8a',
            need_tmp_dir=False,
        ),
        'vendor/bin/hw/dolbycodec2': blob_fixup().call(
            fix_component_store_allocation, 0x1150,
            '978b41607635e9b6a1d9d523ed0b935416c61f3433e105d2c420c50b4ba77578',
            '5c67981b93512669bee903924d6c9ef5fed80c1613577ab3454d7c6d15fef09e',
            need_tmp_dir=False,
        ),
        (
            'vendor/etc/seccomp_policy/c2audio.vendor.ext-arm64.policy',
            'vendor/etc/seccomp_policy/codec2.vendor.ext-arm64.policy',
        ): blob_fixup().call(fix_codec2_crash_dump_policy, need_tmp_dir=False),
        (
            'vendor/lib64/c2.dolby.client.so',
            'vendor/lib64/c2.dolby.hevc.dec.so',
            'vendor/lib64/c2.dolby.hevc.sec.dec.so',
        ): blob_fixup()
            .add_needed('libcodec2_shim.so'),
        'vendor/lib64/libqcodec2_core.so': blob_fixup()
            .add_needed('libcodec2_shim.so'),
        "vendor/bin/system_dlkm_modprobe.sh": blob_fixup().regex_replace(
            r"\$\{dir\}/\*/", "${dir}/"),
    },
)

if __name__ == '__main__':
    ExtractUtils.device(module).run()
