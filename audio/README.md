# CC0 audio sources

| Cue | Recording | Trim from public high-quality preview |
| --- | --- | --- |
| Radio | [AM radio noise by LukaCafuka](https://freesound.org/people/LukaCafuka/sounds/759967/) | 0.190 s, 0.115 s long |
| Bell | [Ship Bell Single Ring by Sojan](https://freesound.org/people/Sojan/sounds/353233/) | 0.095 s, 0.510 s long |
| Horn | [Foghorn up close by richwise](https://freesound.org/people/richwise/sounds/806021/) | 6.020 s, 1.000 s long |

Each recording is released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The BRR files are mono 8 kHz excerpts with normalization, a high-pass filter and short fades. The normal build uses the checked-in BRR files. Run `python audio_prepare.py` with FFmpeg on PATH to download the previews and regenerate the samples. Run `python audio.py` to build the SPC700 program and assemble its sample directory and cue tables. The startup and outcome cues reuse the same recordings.

The 8 KiB SPC image fits in the unused tail of physical ROM block 98. The main CPU uploads it to SPC RAM at boot. The SNES DSP plays the BRR samples under SPC700 control. The offline browser player outputs the emulator's PCM stream.
