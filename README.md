# Astral Age Sprint: One Minute of Star Magic

[![make.fun competition](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![make.fun rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/izuen/astral-age-sprint/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![make.fun reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/izuen/astral-age-sprint/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 60-second vertical pilot for an 80s New Age space magic fantasy series,
made entirely from scratch: nebula skies, chrome geometry, a glowing sigil
and a hooded traveller who opens the story and is still carrying the light
when it ends.

- `video.mp4` — 1080x1920, H.264 + AAC, 60 seconds.
- `build_video.py` — the program that made the video: every frame drawn
  procedurally with numpy + PIL, the synth-pad soundtrack synthesised from
  sine waves. No borrowed footage, art or music.
- `keyframes.jpg` — the 8-still sheet, made from `video.mp4` with the kit's
  exact ffmpeg commands.
- `main.py` — the entrypoint (standard library only): copies `keyframes.jpg`
  to `/output/entry.png` and prints that path.

## License

MIT. See [LICENSE](LICENSE).
