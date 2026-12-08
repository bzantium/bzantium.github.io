#!/bin/sh
# Clips and the secrets still for the combined post, from the living-layer project's curated set
# (out/blog_material/index.txt there: tour frames, H.264, 540 px wide, seamless loops). Posters are
# one frame of each clip. usage: media.sh <seoul-scroll-alive dir>
set -e
A=${1:-$HOME/project/seoul-scroll-alive}
M=$A/out/blog_material
O=img/posts/20261210
cp "$M/01_day_tour_poster_stepout_loop.mp4" "$O/stepout.mp4"
cp "$M/04_occluder_bin_pole_bag_loop.mp4" "$O/reunion.mp4"
cp "$M/07_secrets_pair.jpg" "$O/secrets.jpg"
ffmpeg -v error -y -ss 3.5 -i "$O/stepout.mp4" -frames:v 1 -q:v 4 "$O/stepout.jpg"
ffmpeg -v error -y -ss 5.5 -i "$O/reunion.mp4" -frames:v 1 -q:v 4 "$O/reunion.jpg"
