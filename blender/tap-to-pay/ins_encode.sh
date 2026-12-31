#!/bin/sh
# Encode one of the `ins` shots (faceid | vault | swipe) from its PNG frames to the mp4 the reel plays.
#   sh blender/tap-to-pay/ins_encode.sh vault
# Run from the repo root. The renders leave the empty background at about #030405; the lut lifts the blacks with a
# faint flat veil so that it lands on the reel's #0B0B0E and the shot cuts cleanly against the other scenes.
# Colour is tagged and converted as BT.709 so the browser shows the same amber the PNGs have.
set -e
shot="$1"
ffmpeg -y -v error -framerate 30 -i "studio/out/blender/$shot/%04d.png" \
  -vf "lutrgb=r='round(val+8*(255-val)/255)':g='round(val+7*(255-val)/255)':b='round(val+9*(255-val)/255)',scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -crf 15 -pix_fmt yuv420p -g 15 -movflags +faststart -an \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  "studio/public/tap-to-pay/shots/$shot.mp4"
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames,width,height,r_frame_rate,pix_fmt -of csv=p=0 "studio/public/tap-to-pay/shots/$shot.mp4"
