#!/bin/sh
# Clips for the combined post, cut from the living-layer tour recording (frame-exact, 780x1688 phone frames).
# usage: media.sh <seoul-scroll-alive dir>
set -e
A=${1:-$HOME/project/seoul-scroll-alive}
O=img/posts/20261210
F=$A/out/day/tour_phone_v3
clip() { # name start frames crop_y poster_time
  name=${1}; start=${2}; n=${3}; y=${4}; poster=${5}
  ffmpeg -v error -y -start_number "$start" -framerate 30 -i "$F/f%05d.jpg" -frames:v "$n" \
    -vf "crop=780:780:0:$y,scale=640:640:flags=lanczos,format=yuv420p" \
    -c:v libx264 -profile:v high -crf 27 -preset slow -movflags +faststart -an "$O/$name.mp4"
  ffmpeg -v error -y -ss "$poster" -i "$O/$name.mp4" -frames:v 1 -q:v 4 "$O/$name.jpg"
}
clip stepout 80 290 230 3.2
clip reunion 4230 300 330 9.5
