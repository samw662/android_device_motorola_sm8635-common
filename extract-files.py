#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.main import ExtractUtils, ExtractUtilsModule
from extract_utils.fixups_blob import blob_fixup
from extract_utils.fixups_lib import lib_fixups

namespace_imports = [
    'device/motorola/sm8635-common',
    'hardware/motorola',
    'hardware/qcom-caf/sm8650',
    'vendor/qcom/opensource/commonsys-intf/display',
]


def stock_audio_lib(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_stock' if partition == 'vendor' else None


module = ExtractUtilsModule(
    'sm8635-common',
    'motorola',
    namespace_imports=namespace_imports,
    lib_fixups={
        **lib_fixups,
        (
            'android.hardware.bluetooth.audio-V3-ndk',
            'libtensorflowlite_c',
            'vendor.qti.hardware.bluetooth.audio-V2-ndk',
            'vendor.qti.hardware.bluetooth_audio@2.0',
            'vendor.qti.hardware.bluetooth_audio@2.1',
        ): stock_audio_lib,
    },
    blob_fixups={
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
