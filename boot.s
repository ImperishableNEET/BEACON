.p816
.export __STARTUP__ : absolute = 1
.importzp sp
.import _game,__DATA_LOAD__,__DATA_RUN__,__DATA_SIZE__
.export _frame,_pad
_pad=$100
.segment "STARTUP"
reset:
 sei
 clc
 xce
 cld
 rep #$30
 .a16
 .i16
 ldx #$1fff
 txs
 lda #0
 tcd
 ldx #$1ffe
clear:
 sta 0,x
 dex
 dex
 bpl clear
 lda #$1e00
 sta sp
 sep #$20
 .a8
 lda #$80
 sta $2100
 stz $4200
 stz $420c
 ; Transfer the SPC700 image through the standard APU IPL handshake.
 ldx #$0200
 stx $2142
apuboot:
 ldx $2140
 cpx #$bbaa
 bne apuboot
 lda #1
 sta $2141
 lda #$cc
 sta $2140
apuready:
 cmp $2140
 bne apuready
 ldx #0
apubyte:
 lda f:$f16000,x
 sta $2141
 txa
 sta $2140
apuack:
 cmp $2140
 bne apuack
 inx
 cpx #$2000
 bne apubyte
 ldx #$0200
 stx $2142
 stz $2141
 lda #2
 sta $2140
 ldx #$32
zero:
 stz $2101,x
 dex
 bpl zero
 stz $210d
 stz $210d
 stz $210e
 stz $210e
 lda #$80
 sta $2115
 stz $2116
 stz $2117
 ldx #0
tiles:
 lda f:$01e000,x
 sta $2118
 inx
 lda f:$01e000,x
 sta $2119
 inx
 cpx #4096
 bne tiles
 ; Static coast tiles follow the 24 beam and 32 water tiles.
 ldx #$09c0
 stx $2116
 ldx #0
fixedCoast:
 lda f:$01f440,x
 sta $2118
 inx
 lda f:$01f440,x
 sta $2119
 inx
 cpx #1152
 bne fixedCoast
 ldx #$1000
 stx $2116
 ldx #0
attr:
 stz $2118
 lda f:$01f000,x
 sta $2119
 inx
 cpx #1024
 bne attr
 stz $2121
 ldx #0
pal:
 lda f:$01f400,x
 sta $2122
 inx
 cpx #64
 bne pal
 ; Two sparse Mode 0 maps. BG2 crosses the moon, BG3 sits behind it.
 ldx #$1800
 stx $2116
 ldx #2048
clearSky:
 stz $2118
 stz $2119
 dex
 bne clearSky
 ldx #$1840
 stx $2116
 rep #$20
 .a16
 lda #$2001
frontMap:
 sta $2118
 inc a
 cmp #$2041
 bne frontMap
 ldx #$1c40
 stx $2116
backMap:
 sta $2118
 inc a
 cmp #$2081
 bne backMap
 sep #$20
 .a8
 ldx #$2000
 stx $2116
 ldx #0
skyChars:
 lda f:$ff3000,x
 sta $2118
 inx
 lda f:$ff3000,x
 sta $2119
 inx
 cpx #2064
 bne skyChars
 lda #33
 sta $2121
 lda #$05
 sta $2122
 lda #$35
 sta $2122
 lda #65
 sta $2121
 lda #$a3
 sta $2122
 lda #$24
 sta $2122
 lda #$18
 sta $2108
 lda #$1c
 sta $2109
 lda #$20
 sta $210b
 lda #2
 sta $210c
 stz $2110
 stz $2110
 stz $2112
 stz $2112
 ldx #0
copy:
 cpx #__DATA_SIZE__
 beq done
 lda __DATA_LOAD__,x
 sta __DATA_RUN__,x
 inx
 bra copy
done:
 ; Dedicated scenery state in cleared WRAM. No calls into the chat RNG.
 ldx #$ace1
 stx $0107
 ldx #1
 stx $0109
 ldx #$0380
 stx $010b
 ldx #$fe40
 stx $010d
 lda #$10
 sta $2107
 jsl $01fec0
 lda #7
 sta $212c
 lda #$80
 sta $4200
 sep #$10
 .i8
 lda #$ff
 sta $2229
 stz $3000
 stz $3001
 stz $3007
 lda #$20
 sta $2200
 lda #<worker
 sta $2203
 lda #>worker
 sta $2204
 stz $2200
 jml $7e0000+_game
halt: bra halt
_frame:
 stz $2115
 stz $4300
 lda #$18
 sta $4301
 stz $4302
 lda #4
 sta $4303
 stz $4304
 stz $4305
 sta $4306
 lda #1
 sta $0103
waitframe:
 lda $0103
 bne waitframe
 rts
irq: rti
.export _farRead
; Offset is passed in AX. Bank is the high byte of a direct page pointer.
_farRead:
 sta $1c
 lda $1e
 lsr
 ora #$80
 sta $21
 txa
 bcc lowhalf
 ora #$80
lowhalf:
 sta $20
 lda $1c
 sta $1f
 lda [$1f]
 ldx #0
 rts
.import worker
.segment "HEADER"
.byte "BEACON   NIGHT WATCH "
.byte $23,$34,12,0,1,$33,0
.word $ffff,0
.repeat 5
.word irq
.endrepeat
.word coast
.repeat 8
.word irq
.endrepeat
.word reset,irq
.segment "STARTUP"
; Keep the scene moving even when the decoder is waiting on the SA-1.
; Use channel 1 independently of the dialogue tilemap on channel 0.
coast:
 rep #$20
 .a16
 pha
 sep #$20
 .a8
 lda $4210
 lda $0102
 inc $0102
 and #3
 beq updateCoast
 jmp finished
updateCoast:
 lda $0115
 ora #7
 sta $212c
 lda #$80
 sta $2115
 stz $2116
 lda #8
 sta $2117
 lda #1
 sta $4310
 lda #$18
 sta $4311
 lda #$fe
 sta $4314
 ; 64 phases, 384 bytes each. Multiply the aligned tick by 96.
 rep #$20
 .a16
 lda $0115
 and #$00ff
 beq turning
 lda #4
 bra phaseReady
turning:
 lda $0102
phaseReady:
 and #$00fc
 asl
 asl
 asl
 asl
 asl
 sta $4312
 asl
 clc
 adc $4312
 ora #$8000
 sta $4312
 lda #384
 sta $4315
 sep #$20
 .a8
 lda #2
 sta $420b
 ; The boat and ripples advance every fourth beacon phase.
 lda $0102
 and #$0c
 bne coastDone
 lda #$c0
 sta $2116
 lda #8
 sta $2117
 stz $4312
 lda $0102
 and #$f0
 lsr
 lsr
 lsr
 ora #$e0
 sta $4313
 stz $4315
 lda #2
 sta $4316
 sta $420b
coastDone:
 ; Independent sky clock, advanced once every four video frames.
 rep #$20
 .a16
 inc $0105
 ; 16-bit Galois LFSR. Sample the wind every 64 scenery ticks.
 lda $0107
 lsr
 bcc randomReady
 eor #$b400
randomReady:
 sta $0107
 lda $0105
 and #63
 cmp #1
 bne village
 lda $0107
 sta $0113
village:
 dec $0109
 bne mast
 lda $0107
 and #127
 clc
 adc #112
 sta $0109
 ; Toggle one of three windows. State is already scaled by 128 bytes.
 lda $0107
 and #$0300
 beq lowWindow
 cmp #$0300
 bne toggleWindow
lowWindow:
 lda #$0080
toggleWindow:
 eor $010b
 sta $010b
 clc
 adc #$3900
 sta $4312
 lda #$0a40
 sta $2116
 sep #$20
 .a8
 lda #$ff
 sta $4314
 jsr skyTransfer
mast:
 sep #$20
 .a8
 lda #27
 sta $2121
 ; Fold a 64-tick cycle around its midpoint for a gradual red pulse.
 lda $0105
 and #63
 cmp #32
 bcc rising
 eor #63
rising:
 lsr
 clc
 adc #$85
 sta $2122
 lda #$10
 sta $2122
 rep #$20
 .a16
 ; Accumulate fractional pixels. Wind changes never reset position.
 lda $0113
 and #31
 clc
 adc #48
 clc
 adc $010f
 sta $010f
 lda $0114
 and #15
 clc
 adc #24
 clc
 adc $0111
 sta $0111
 sep #$20
 .a8
 lda $0110
 eor #$ff
 sta $210f
 stz $210f
 lda $0112
 eor #$ff
 sta $2111
 stz $2111
 rep #$20
 .a16
meteorCheck:
 ; Negative countdown, then eleven meteor frames and a clear frame.
 inc $010d
 lda $010d
 bmi skyDone
 cmp #12
 bcc showMeteor
 lda $0107
 and #$03ff
 sec
 sbc #1664
 sta $010d
 bra skyDone
showMeteor:
 xba
 lsr
 clc
 adc #$f8c0
 sta $4312
 lda #$0a00
 sta $2116
 sep #$20
 .a8
 lda #1
 sta $4314
 jsr skyTransfer
skyDone:
 sep #$20
 .a8
 stz $2115
finished:
 lda $0103
 beq restore
 stz $2116
 lda #$10
 sta $2117
 lda #1
 sta $420b
 lda #15
 sta $2100
 lda #1
 sta $4016
 stz $4016
 stz _pad+1
 sta _pad
shiftpad:
 lda $4016
 lsr
 rol _pad
 rol _pad+1
 bcc shiftpad
 stz $0103
restore:
 rep #$20
 .a16
 pla
 rti


.a8
skyTransfer:
 lda #$80
 sta $4315
 stz $4316
 lda #2
 sta $420b
 rts
