"""Assemble the license text for the standalone BEACON artifacts."""
from pathlib import Path


def text(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return "\n".join(line.rstrip() for line in lines).strip()


def distribution_notices():
    mit = text("LICENSE")
    adapter_terms = mit[mit.index("Permission is hereby granted"):]
    sections = [
        text("notices/PROVENANCE.txt"),
        "BEACON original work\n\n" + mit,
        "Snes9x emulator\n\n" + text("web/vendor/LICENSE"),
        "wasm-gaming browser adapter\n\n"
        "MIT License as declared in the snes9x-wasm v0.3.1 package manifest.\n"
        "See notices/snes9x-wasm-package.json in the source distribution.\n\n"
        + adapter_terms,
        "Princeton WordNet 3.0\n\n" + text("WORDNET-LICENSE.txt"),
        "OpenAssistant OASST1 dataset\n\n" + text("OASST-LICENSE"),
        "DejaVu fonts\n\n" + text("notices/DejaVu-LICENSE.txt"),
        "cc65 runtime\n\n" + text("notices/cc65-LICENSE.txt"),
    ]
    return "\n\n".join(sections) + "\n"


def cartridge_notice():
    return (
        "BEACON - Night Watch\n"
        "Original work by ImperishableNEET\n"
        "Third-party materials retain their own terms.\n"
        "See Beacon-NOTICES.txt in the release files.\n\n"
        + text("LICENSE") + "\n"
    ).encode("utf-8")
