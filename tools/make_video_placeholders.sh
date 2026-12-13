#!/usr/bin/env bash
# Placeholder hero videos. Real footage: ffmpeg -i in.mp4 -an -c:v libx264 -crf 26 -preset slow -vf scale=-2:1080 -movflags +faststart assets/video/hero-wide.mp4
cd "$(dirname "$0")/.."
mk(){ [ -f "$1" ] || ffmpeg -y -loglevel error -f lavfi -i "gradients=s=$2:d=6:speed=0.012:c0=0x0f3a2b:c1=0x2f6b4f:c2=0xb4532e:c3=0xf3ead6:nb_colors=4:rate=24" -an -c:v libx264 -preset slow -crf 30 -pix_fmt yuv420p -movflags +faststart "$1"; }
mk assets/video/hero-wide.mp4 1280x720
mk assets/video/hero-tall.mp4 540x960
