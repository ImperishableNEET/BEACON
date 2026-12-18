# BEACON · Night Watch

Read README.md for controls, conversation examples and build instructions. TESTS.md records validation. The only file required on an SA-1 capable flash cartridge is Beacon.sfc.

Preserve NTSC SNES operation with an SA-1 cartridge, controller 1, the exact rescue gate and the six-row dialogue area. The tilemap occupies $0400–$07FF. boot.s sets the software stack at $1E00 and hardware stack at $1FFF. The linker map shows the current low WRAM allocation. ROM is 128 physical 32 KiB blocks. Bank 1 holds neural weights and graphics. Banks 2 through 36 contain world.bin and 37 through 127 contain chat.bin. Send FREE CHAT for the new neural decoder and NIGHT WATCH for the game. Open Beacon.html for offline play.

For further development, prioritize clause-level scope for negation, contextual pronoun resolution and physical console testing. Test new dialogue via controller input and add deterministic host cases where useful.
