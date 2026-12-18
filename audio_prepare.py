"""Convert the public Freesound previews into deterministic 8 kHz mono BRR excerpts."""
from pathlib import Path
from struct import iter_unpack
import subprocess
import tempfile
from urllib.request import urlretrieve

SOURCES = {
    "radio": ("759/759967_16236894", "0.190", "0.115"),
    "bell": ("353/353233_5477651", "0.095", "0.510"),
    "horn": ("806/806021_1481531", "6.020", "1.000"),
}

def encode_brr(samples):
    # Filter zero has no history between blocks. Use the smallest
    # shift that accommodates the signed four-bit samples in each block.
    samples = samples + [0] * (-len(samples) % 16)
    output = bytearray()
    for offset in range(0, len(samples), 16):
        block = samples[offset:offset+16]
        for shift in range(13):
            quantized = [round(value / (1 << shift)) for value in block]
            if all(-8 <= value <= 7 for value in quantized):
                break
        output.append((shift << 4) | (offset == len(samples)-16))
        for first, second in zip(quantized[::2], quantized[1::2]):
            output.append(((first & 15) << 4) | (second & 15))
    return output

def convert(name, source, start, duration):
    cached = Path("audio", name + ".mp3")
    with tempfile.TemporaryDirectory() as folder:
        if not cached.exists():
            cached = Path(folder, name + ".mp3")
            urlretrieve(f"https://cdn.freesound.org/previews/{source}-hq.mp3", cached)
        pcm = subprocess.check_output([
            "ffmpeg", "-v", "error", "-ss", start, "-i", str(cached),
            "-t", duration, "-af", "highpass=f=38", "-ac", "1",
            "-ar", "8000", "-f", "s16le", "-",
        ])
    values = [sample for sample, in iter_unpack("<h", pcm)]
    scale = 24000 / max(map(abs, values))
    tail = 480 if name != "radio" else 160
    windowed = [
        round(value * scale * min(1, i / 24, (len(values)-1-i) / tail))
        for i, value in enumerate(values)
    ]
    Path("audio", name + ".brr").write_bytes(encode_brr(windowed))

if __name__ == "__main__":
    Path("audio").mkdir(exist_ok=True)
    for name, settings in SOURCES.items():
        convert(name, *settings)
