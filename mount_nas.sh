#!/bin/bash

MOUNT_POINT="/home/simpel/QC_PIPELINE/eval_pipeline_v3/nas_mount"
CONFIG_FILE="/home/simpel/QC_PIPELINE/eval_pipeline_v3/rclone.conf"
REMOTE_PATH="simpel_nas:/xp-capture/xp-capture/from_bucket/uploads"

# Unmount if already mounted
fusermount -u $MOUNT_POINT 2>/dev/null

echo "Mounting NAS to $MOUNT_POINT..."
rclone mount $REMOTE_PATH $MOUNT_POINT \
    --config $CONFIG_FILE \
    --vfs-cache-mode full \
    --vfs-read-chunk-size 128M \
    --vfs-read-chunk-size-limit off \
    --daemon

echo "Verifying mount..."
sleep 2
if ls $MOUNT_POINT >/dev/null 2>&1; then
    echo "Mount successful!"
    ls -l $MOUNT_POINT | head -n 5
else
    echo "Mount failed! Please check logs."
    exit 1
fi
