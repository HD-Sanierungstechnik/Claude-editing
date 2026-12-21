#!/bin/bash
# Upscale 704x1280 -> 1080x1920 and apply one shared filmic grade to every shot.
for f in /home/user/gen/anim/s??.mp4; do
  id=$(basename $f .mp4)
  ffmpeg -v error -y -i $f -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:5:5:0.0,eq=contrast=1.05:saturation=0.96:gamma=0.98,curves=all='0/0.025 0.5/0.49 1/0.97'" \
    -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -an /home/user/claude-editing/remotion/public/tns/clips/$id.mp4
  echo graded $id
done
