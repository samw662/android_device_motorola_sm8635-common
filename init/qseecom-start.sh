#!/vendor/bin/sh
# SPDX-License-Identifier: Apache-2.0

# Init continues past a failed wait. Verify the kernel character devices
# before asking init to start either QSEECom service.
for node in /dev/smcinvoke /dev/dma_heap/qcom,qseecom /dev/dma_heap/qcom,qseecom-ta; do
    if [ ! -c "$node" ]; then
        /vendor/bin/log -t qseecom-start -p e "Missing kernel interface: $node"
        exit 1
    fi
done

setprop ctl.start vendor.qseecomd && setprop ctl.start vendor.qseecom-service
