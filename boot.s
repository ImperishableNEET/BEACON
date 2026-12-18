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
 lda f:$01f500,x
 sta $2141
 txa
 sta $2140
apuack:
 cmp $2140
 bne apuack
 inx
 cpx #$0800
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
 ldx #0
copy:
 cpx #__DATA_SIZE__
 beq done
 lda __DATA_LOAD__,x
 sta __DATA_RUN__,x
 inx
 bra copy
done:
 lda #$10
 sta $2107
 lda #1
 sta $212c
 lda #$80
 sta $4200
 sep #$10
 .i8
 lda #$ff
 sta $2229
 stz $3000
 stz $3001
 lda #$20
 sta $2200
 lda #<worker
 sta $2203
 lda #>worker
 sta $2204
 stz $2200
 jsr _game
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
 and #7
 bne finished
 lda #$80
 sta $2115
 stz $2116
 lda #8
 sta $2117
 lda #1
 sta $4310
 lda #$18
 sta $4311
 stz $4312
 lda $0102
 and #$78
 ora #$80
 sta $4313
 lda #$fe
 sta $4314
 stz $4315
 lda #8
 sta $4316
 lda #2
 sta $420b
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

