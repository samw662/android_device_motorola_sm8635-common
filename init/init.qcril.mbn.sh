#!/vendor/bin/sh
# SPDX-License-Identifier: Apache-2.0

set -eu

firmware=/vendor/firmware_mnt
modem_pr="$firmware/image/modem_pr"
configs="$modem_pr/mcfg/configs"
version="$firmware/verinfo/ver_info.txt"
dest=/data/vendor/modem_config
pending="$dest/.qcril-mbn-pending"

if [ ! -s "$version" ] || [ ! -d "$configs/mcfg_hw" ] || [ ! -d "$configs/mcfg_sw" ]; then
    exit 1
fi

if [ ! -d "$dest/mcfg_hw" ] || [ ! -d "$dest/mcfg_sw" ] ||
    [ ! -s "$dest/ver_info.txt" ] || [ "$(cat "$version")" != "$(cat "$dest/ver_info.txt")" ]; then
    if [ -d "$pending" ]; then
        chmod -R g+w "$pending"
        rm -rf "$pending"
    fi
    mkdir "$pending"
    cp -dR --preserve=m "$configs/mcfg_hw" "$configs/mcfg_sw" "$pending/"
    if [ -f "$modem_pr/mbn_ota.txt" ]; then
        cp -d --preserve=m "$modem_pr/mbn_ota.txt" "$pending/"
    fi
    cp -d --preserve=m "$version" "$pending/"
    chown -hR radio:root "$pending"/*

    # Publish the version marker last so an interrupted copy is retried.
    rm -f "$dest/ver_info.txt" "$dest/mbn_ota.txt"
    for dir in "$dest/mcfg_hw" "$dest/mcfg_sw"; do
        if [ -d "$dir" ]; then
            chmod -R g+w "$dir"
        fi
    done
    rm -rf "$dest/mcfg_hw" "$dest/mcfg_sw"
    mv "$pending/mcfg_hw" "$pending/mcfg_sw" "$dest/"
    if [ -f "$pending/mbn_ota.txt" ]; then
        mv "$pending/mbn_ota.txt" "$dest/"
    fi
    mv "$pending/ver_info.txt" "$dest/"
    rmdir "$pending"
fi

setprop ro.vendor.ril.mbn_copy_completed 1
