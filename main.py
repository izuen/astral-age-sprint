"""Astral Age Sprint entrypoint (standard library only).

The video was made before entry by build_video.py in this repository; the
judging sheet keyframes.jpg was made from video.mp4 with the kit's exact
ffmpeg commands. This program just hands that sheet to the grader.
"""
import os
import shutil

out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keyframes.jpg")
shutil.copyfile(src, out)
print(out)
