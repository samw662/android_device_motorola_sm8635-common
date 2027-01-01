#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from hashlib import sha256
from pathlib import Path
from struct import pack_into, unpack_from

from extract_utils.elf_parser import ELFFile

from extract_utils.fixups_blob import blob_fixup
from extract_utils.fixups_lib import lib_fixups
from extract_utils.main import ExtractUtils, ExtractUtilsModule
from extract_utils.tools import patchelf_version_path_map
from extract_utils.utils import run_cmd

namespace_imports = [
    'device/motorola/sm8635-common',
    'hardware/motorola',
    'hardware/qcom-caf/sm8650',
    'hardware/qcom-caf/wlan',
    'hardware/qcom-caf/wlan/qcwcn',
    'vendor/qcom/opensource/commonsys-intf/display',
    'vendor/qcom/opensource/dataservices',
]


def ims_system_ext_lib(lib: str, partition: str):
    return f'{lib}_system_ext' if partition == 'system_ext' else None


def ctwo_bttpi_lib(lib: str, partition: str):
    # CTWO already imports this namespace; avoid a reciprocal namespace import.
    return f'//vendor/motorola/ctwo:{lib}' if partition == 'vendor' else None


def fix_binder_trace_imports(path, *elf_options):
    names = {
        b'_ZN7android6binder12atrace_beginEmPKc': b'_ZN7android6binder2os11trace_beginEmPKc',
        b'_ZN7android6binder10atrace_endEm': b'_ZN7android6binder2os9trace_endEm',
    }
    # Reserve strings with patchelf, then change only the undefined symbols'
    # name offsets. Reordering .dynsym invalidates Android packed relocations.
    command = [patchelf_version_path_map['0_18'], '--page-size', '4096']
    for name in names.values():
        command.extend(('--add-needed', name.decode()))
    run_cmd([*command, *elf_options, str(path)])
    run_cmd([
        patchelf_version_path_map['0_18'], '--page-size', '4096',
        *(arg for name in names.values() for arg in ('--remove-needed', name.decode())),
        str(path),
    ])

    data = bytearray(path.read_bytes())
    with path.open('rb') as stream:
        elf = ELFFile(stream)
        sections = list(elf.iter_sections())
        symbols = next(section for section in sections if section.sh_type == 11)  # SHT_DYNSYM
        strings = sections[symbols.sh_link]
        if elf.bits != 64 or symbols.sh_entsize != 24:
            raise ValueError('Unexpected dynamic symbol table format')
        start = strings.sh_offset
        table = bytes(data[start:start + strings.sh_size])
        renamed = set()
        for offset in range(symbols.sh_offset, symbols.sh_offset + symbols.sh_size, 24):
            name_offset = unpack_from('<I', data, offset)[0]
            name = table[name_offset:table.index(b'\0', name_offset)]
            if name not in names:
                continue
            if unpack_from('<H', data, offset + 6)[0] != 0 or name in renamed:
                raise ValueError(f'Expected one undefined import for {name!r}')
            replacement = table.index(b'\0' + names[name] + b'\0') + 1
            pack_into('<I', data, offset, replacement)
            renamed.add(name)
        if renamed != names.keys():
            raise ValueError('Missing binder trace imports')
    path.write_bytes(data)


def fix_ctwo_cne(_ctx, _file, file_path, **_kwargs):
    path = Path(file_path)
    before = 'dca072927b0c3991eb994b669c994f1af1a2d729c437f5a1b85199240364356a'
    after = '0e0b7ca281ec3f8fa7f6554329521bfb02440206146803b5dbfc3e4d45540d42'
    digest = sha256(path.read_bytes()).hexdigest()
    if digest == after:
        return
    if digest != before:
        raise ValueError('Unexpected libcne.so, check its ABI first')
    fix_binder_trace_imports(path)
    if sha256(path.read_bytes()).hexdigest() != after:
        raise ValueError('Unexpected output from ctwo CNE fixup')


def fix_ctwo_qms_binder(_ctx, _file, file_path, **_kwargs):
    path = Path(file_path)
    hashes = {
        'qms': (
            'be254b7b4b5bbcbe9ec1bc0b4444fa4a9454d8ad00478ccff02d9b73d3c5492e',
            '149f343f8ba8b22d9954822909c331b48a46bbb1af324e8079b1d07516f336c8',
        ),
        'libqms_client.so': (
            'd33b4e1a81720b639e15596ca7928741cbb4b262964232a9bd9f36ec9a60e7ea',
            'c4bae4aa595d3456ec1517d41172be658c3b133a8425fb04c4c6e232145546b2',
        ),
    }
    before, after = hashes[path.name]
    digest = sha256(path.read_bytes()).hexdigest()
    if digest == after:
        return
    if digest != before:
        raise ValueError(f'Unexpected {path.name}, check its ABI first')
    fix_binder_trace_imports(path)
    if sha256(path.read_bytes()).hexdigest() != after:
        raise ValueError(f'Unexpected output from {path.name} binder fixup')


def fix_ctwo_dpm(_ctx, _file, file_path, **_kwargs):
    path = Path(file_path)
    before = '95d2cf4403a667b89bc68c9d505460644920c32d9d8fac868d9de7e13b10741b'
    after = '7ea03e39ccc2398b8f29dca6fa11c1e29b02ed5366977592777d5e5afe2cf309'
    digest = sha256(path.read_bytes()).hexdigest()
    if digest == after:
        return
    if digest != before:
        raise ValueError('Unexpected vendor.libdpmframework.so, check its ABI first')
    # Lineage's HIDL compatibility library provides the legacy Parcel::setData.
    fix_binder_trace_imports(path, '--add-needed', 'libhidlbase_shim.so')
    if sha256(path.read_bytes()).hexdigest() != after:
        raise ValueError('Unexpected output from ctwo DPM fixup')


def fix_ctwo_gui(_ctx, _file, file_path, **_kwargs):
    # The camera helper allocates Android 14 BufferItems. The current
    # libgui_vendor uses a different size and different method signatures.
    path = Path(file_path)
    before = '98e2ea3121724115c6a0f3b26242f4ce34236c5882567418e9c0aa787bfb995d'
    after = 'ba7b628374609f391669f715e224cc705d84aadb0fe97c23e126d7c1190500d5'
    digest = sha256(path.read_bytes()).hexdigest()
    if digest == after:
        return
    if digest != before:
        raise ValueError('Unexpected ctwo libgui_vendor.so, check its ABI first')

    fix_binder_trace_imports(
        path, '--set-soname', 'libgui_ctwo.so',
        '--replace-needed', 'android.hardware.graphics.common-V4-ndk.so',
        'android.hardware.graphics.common-V7-ndk.so',
    )
    if sha256(path.read_bytes()).hexdigest() != after:
        raise ValueError('Unexpected output from ctwo GUI fixup')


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
        'vendor.qti.hardware.bttpi-V3-ndk': ctwo_bttpi_lib,
        (
            'vendor.qti.diaghal@1.0',
            'vendor.qti.imsrtpservice@3.0',
            'vendor.qti.imsrtpservice@3.1',
        ): ims_system_ext_lib,
    },
    blob_fixups={
        # Use the stock XMLDocument layout for the DPPS and STC parsers.
        (
            'vendor/lib64/libdpps.so',
            'vendor/lib64/libsnapdragoncolor-manager.so',
        ): blob_fixup().replace_needed(
            'libtinyxml2.so', 'libtinyxml2_1.so',
        ),
        # Private stock linker names keep source and stock install targets distinct.
        'vendor/bin/hw/android.hardware.wifi-service_stock': blob_fixup().replace_needed(
            'libwifi-hal.so', 'libwifi-hal_stock.so',
        ),
        (
            'vendor/lib64/btaudio_offload_if.so',
            'vendor/lib64/libbluetooth_audio_session_aidl_qti.so',
        ): blob_fixup().replace_needed(
            'android.hardware.bluetooth.audio-V3-ndk.so', 'android.hardware.bluetooth.audio-V3-ndk_stock.so',
        ).replace_needed(
            'vendor.qti.hardware.bluetooth.audio-V2-ndk.so', 'vendor.qti.hardware.bluetooth.audio-V2-ndk_stock.so',
        ),
        (
            'vendor/lib64/hw/android.hardware.bluetooth.audio-impl-qti.so',
            'vendor/lib64/hw/audio.bluetooth_qti.default.so',
            'vendor/lib64/vendor.qti.hardware.bluetooth.audio-V2-ndk_stock.so',
        ): blob_fixup().replace_needed(
            'android.hardware.bluetooth.audio-V3-ndk.so', 'android.hardware.bluetooth.audio-V3-ndk_stock.so',
        ),
        (
            'vendor/lib64/hw/vendor.qti.hardware.bluetooth_audio@2.0-impl.so',
            'vendor/lib64/libbluetooth_audio_session_qti.so',
            'vendor/lib64/vendor.qti.hardware.bluetooth_audio@2.1_stock.so',
        ): blob_fixup().replace_needed(
            'vendor.qti.hardware.bluetooth_audio@2.0.so', 'vendor.qti.hardware.bluetooth_audio@2.0_stock.so',
        ),
        (
            'vendor/lib64/hw/vendor.qti.hardware.bluetooth_audio@2.1-impl.so',
            'vendor/lib64/libbluetooth_audio_session_qti_2_1.so',
        ): blob_fixup().replace_needed(
            'vendor.qti.hardware.bluetooth_audio@2.0.so', 'vendor.qti.hardware.bluetooth_audio@2.0_stock.so',
        ).replace_needed(
            'vendor.qti.hardware.bluetooth_audio@2.1.so', 'vendor.qti.hardware.bluetooth_audio@2.1_stock.so',
        ),
        (
            'vendor/lib64/libVoiceSdk.so',
            'vendor/lib64/libcapiv2uvvendor.so',
            'vendor/lib64/liblistensoundmodel2vendor.so',
        ): blob_fixup().replace_needed(
            'libtensorflowlite_c.so', 'libtensorflowlite_c_stock.so',
        ),
        'vendor/etc/init/android.hardware.wifi-service_stock.rc': blob_fixup().regex_replace(
            r'(?m)^(service vendor\.wifi_hal_legacy /vendor/bin/hw/android\.hardware\.wifi-service)$',
            r'\g<1>_stock',
        ),
        'vendor/lib64/libcne.so': blob_fixup().call(fix_ctwo_cne),
        ('vendor/bin/qms', 'vendor/lib64/libqms_client.so'):
            blob_fixup().call(fix_ctwo_qms_binder),
        'vendor/lib64/vendor.libdpmframework.so': blob_fixup().call(fix_ctwo_dpm),
        'vendor/lib64/libgui_ctwo.so': blob_fixup().call(fix_ctwo_gui),
        # The stock bridge has vendor-only APIs and uses the Sensors V2 parcelables.
        'vendor/lib64/android.frameworks.sensorservice-V1-ndk_stock.so':
            blob_fixup().fix_soname(),
        'vendor/lib64/libsensorndkbridge_stock.so': blob_fixup()
            .fix_soname()
            .replace_needed(
                'android.frameworks.sensorservice-V1-ndk.so',
                'android.frameworks.sensorservice-V1-ndk_stock.so',
            ),
        'vendor/lib64/libgnss.so': blob_fixup().replace_needed(
            'libsensorndkbridge.so', 'libsensorndkbridge_stock.so',
        ),
        'vendor/lib64/libmdmcutback.so': blob_fixup().replace_needed(
            'libsensorndkbridge.so', 'libsensorndkbridge_stock.so',
        ),
        'vendor/lib64/hw/camera.qcom.so': blob_fixup()
            .replace_needed('libsensorndkbridge.so', 'libsensorndkbridge_stock.so')
            .replace_needed(
                'android.hardware.graphics.allocator-V1-ndk.so',
                'android.hardware.graphics.allocator-V2-ndk.so',
            ),
        # Match the camera dependency closure to the Allocator V2 client used by libui.
        (
            'vendor/lib64/camera/components/com.qti.node.aon.so',
            'vendor/lib64/camera/components/com.qti.node.depth.so',
            'vendor/lib64/camera/components/com.qti.node.depthprovider.so',
            'vendor/lib64/camera/components/com.qti.node.dewarp.so',
            'vendor/lib64/camera/components/com.qti.node.eisv2.so',
            'vendor/lib64/camera/components/com.qti.node.eisv3.so',
            'vendor/lib64/camera/components/com.qti.node.evadepth.so',
            'vendor/lib64/camera/components/com.qti.node.gme.so',
            'vendor/lib64/camera/components/com.qti.node.gyrornn.so',
            'vendor/lib64/camera/components/com.qti.node.hdr10pgen.so',
            'vendor/lib64/camera/components/com.qti.node.hdr10phist.so',
            'vendor/lib64/camera/components/com.qti.node.itofpreprocess.so',
            'vendor/lib64/camera/components/com.qti.node.ml.so',
            'vendor/lib64/camera/components/com.qti.node.mlinference.so',
            'vendor/lib64/camera/components/com.qti.node.ncsdata.so',
            'vendor/lib64/camera/components/com.qti.node.seg.so',
            'vendor/lib64/camera/components/com.qti.node.swec.so',
            'vendor/lib64/camera/components/com.qti.node.swregistration.so',
            'vendor/lib64/camera/components/com.qti.stats.cnndriver.so',
            'vendor/lib64/camera/components/com.vidhance.node.gme.so',
            'vendor/lib64/camera/components/com.vidhance.node.preview.so',
            'vendor/lib64/camera/components/com.vidhance.node.video.so',
            'vendor/lib64/camera/components/libcamxevainterface.so',
            'vendor/lib64/camera/components/libdepthmapwrapper_itof.so',
            'vendor/lib64/camera/components/libdepthmapwrapper_secure.so',
            'vendor/lib64/com.qti.camx.chiiqutils.so',
            'vendor/lib64/com.qti.chiusecaseselector.so',
            'vendor/lib64/com.qti.feature2.afbrckt.so',
            'vendor/lib64/com.qti.feature2.anchorsync.so',
            'vendor/lib64/com.qti.feature2.arcoffline.so',
            'vendor/lib64/com.qti.feature2.arcrawpro.so',
            'vendor/lib64/com.qti.feature2.demux.so',
            'vendor/lib64/com.qti.feature2.derivedoffline.so',
            'vendor/lib64/com.qti.feature2.fusion.so',
            'vendor/lib64/com.qti.feature2.generic.so',
            'vendor/lib64/com.qti.feature2.gs.sm8650.so',
            'vendor/lib64/com.qti.feature2.hdr.so',
            'vendor/lib64/com.qti.feature2.mcreprocrt.so',
            'vendor/lib64/com.qti.feature2.memcpy.so',
            'vendor/lib64/com.qti.feature2.metadataserializer.so',
            'vendor/lib64/com.qti.feature2.mfsr.so',
            'vendor/lib64/com.qti.feature2.ml.so',
            'vendor/lib64/com.qti.feature2.mux.so',
            'vendor/lib64/com.qti.feature2.qcfa.so',
            'vendor/lib64/com.qti.feature2.rawhdr.so',
            'vendor/lib64/com.qti.feature2.realtimeserializer.so',
            'vendor/lib64/com.qti.feature2.rt.so',
            'vendor/lib64/com.qti.feature2.rtmcx.so',
            'vendor/lib64/com.qti.feature2.serializer.so',
            'vendor/lib64/com.qti.feature2.statsregeneration.so',
            'vendor/lib64/com.qti.feature2.stub.so',
            'vendor/lib64/com.qti.feature2.swmf.so',
            'vendor/lib64/com.qti.qseeutils.so',
            'vendor/lib64/com.qualcomm.mcx.distortionmapper.so',
            'vendor/lib64/com.qualcomm.mcx.linearmapper.so',
            'vendor/lib64/com.qualcomm.mcx.nonlinearmapper.so',
            'vendor/lib64/com.qualcomm.mcx.policy.mfl.so',
            'vendor/lib64/com.qualcomm.qti.mcx.usecase.extension.so',
            'vendor/lib64/hw/camera.qcom.sm8650.so',
            'vendor/lib64/hw/com.qti.chi.offline.so',
            'vendor/lib64/libarccamerapostproc_aidl.so',
            'vendor/lib64/libcamerapostproc.so',
            'vendor/lib64/libcamxhwnodecontext.so',
            'vendor/lib64/libcamxifestriping.so',
            'vendor/lib64/libcamxncsdatafactory.so',
            'vendor/lib64/libcommonchiutils.so',
            'vendor/lib64/libipebpsstriping.so',
            'vendor/lib64/libipebpsstriping170.so',
            'vendor/lib64/libipebpsstriping480.so',
            'vendor/lib64/libisphwsetting.so',
            'vendor/lib64/libjpege.so',
            'vendor/lib64/libopestriping.so',
            'vendor/lib64/libtfestriping.so',
            'vendor/lib64/libubifocus.so',
            'vendor/lib64/vendor.qti.hardware.camera.aon-service-impl.so',
            'vendor/lib64/vendor.qti.hardware.camera.offlinecamera-service-impl.so',
            'vendor/lib64/vendor.qti.hardware.camera.postproc@1.0-service-impl.so',
        ): blob_fixup().replace_needed(
            'android.hardware.graphics.allocator-V1-ndk.so',
            'android.hardware.graphics.allocator-V2-ndk.so',
        ),
        # These stock camera clients already list both versions and use the legacy allocate call.
        (
            'vendor/lib64/hw/com.qti.chi.override.so',
            'vendor/lib64/libcamximageformatutils.so',
            'vendor/lib64/libchifeature2.so',
        ): blob_fixup().remove_needed('android.hardware.graphics.allocator-V1-ndk.so'),
        'vendor/lib64/libmot_chi_desktop_helper.so': blob_fixup()
            .replace_needed('libgui_vendor.so', 'libgui_ctwo.so'),
        # Gatekeeper uses the same verified kernel interfaces as KeyMint.
        'vendor/etc/init/android.hardware.gatekeeper-service-qti.rc': blob_fixup()
            .regex_replace(
                r'(?m)^on property:vendor\.gatekeeper\.is_security_level_spu=0\n'
                r'    enable vendor\.gatekeeper_default\n?', '',
            ),
        # Keep stock on-init removed: qseecom-start.sh queues KeyMint after
        # module/device checks, before waiting for QSEECom listeners.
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
