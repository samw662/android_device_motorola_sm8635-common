#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.main import ExtractUtils, ExtractUtilsModule
from extract_utils.fixups_blob import blob_fixup

namespace_imports = [
    'device/motorola/sm8635-common',
    'hardware/motorola',
    'hardware/qcom-caf/sm8650',
    'vendor/qcom/opensource/commonsys-intf/display',
]

module = ExtractUtilsModule(
    'sm8635-common',
    'motorola',
    namespace_imports=namespace_imports,
    blob_fixups={
        "vendor/bin/system_dlkm_modprobe.sh": blob_fixup().regex_replace(
            r"\$\{dir\}/\*/", "${dir}/"),
    },
)

if __name__ == '__main__':
    ExtractUtils.device(module).run()
