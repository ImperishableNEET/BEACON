.p816
.export _readModel, _feed, _rank, _hidden
.segment "BSS"
_hidden: .res 32
ptr16: .res 2
acc: .res 2
tmp: .res 2
.segment "CODE"
.a8
.i8
_readModel:
 sta ptr16
 stx ptr16+1
 rep #$10
 .i16
 ldx ptr16
 lda f:$018000,x
 sep #$10
 .i8
 ldx #0
 rts

; A = token id. Rows contain 32 unsigned features.
row:
 ldx #0
 stx ptr16+1
 .repeat 5
 asl
 rol ptr16+1
 .endrepeat
 sta ptr16
 rts

; h <- round((7h + E[token])/8)
_feed:
 jsr row
 rep #$30
 .a16
 .i16
 ldx ptr16
 ldy #0
loopE:
 lda _hidden,y
 and #255
 sta tmp
 asl
 asl
 asl
 sec
 sbc tmp
 sta tmp
 lda f:$018000,x
 and #255
 clc
 adc tmp
 adc #4
 lsr
 lsr
 lsr
 sep #$20
 .a8
 sta _hidden,y
 rep #$20
 .a16
 inx
 iny
 cpy #32
 bne loopE
 sep #$30
 .a8
 .i8
 rts

; Dot product via the stock CPU's 8x8 multiplier. The constant weight
; offset adds the same value to every candidate. Max sum 62496.
_rank:
 jsr row
 stz acc
 stz acc+1
 rep #$10
 .i16
 ldx ptr16
 ldy #0
loopW:
 lda _hidden,y
 sta $4202
 lda f:$01a000,x
 sta $4203
 inx
 iny
 rep #$20
 .a16
 lda acc
 clc
 adc $4216
 sta acc
 sep #$20
 .a8
 cpy #32
 bne loopW
 sep #$10
 .i8
 lda acc
 ldx acc+1
 rts
.segment "MODEL"
modelStart:
.incbin "iris.bin",0,$7ec0
; Bank 1 padding. Called once during forced blank with 16-bit X.
.a8
.i16
 ; Run with PBR=$7e, DBR=$00. Mirror near calls and keep hardware
 ; and constants visible through the original data bank.
 .import __EXTENDED_SIZE__
 ; DMA to WRAM port during forced blank.
 stz $4300
 lda #$80
 sta $4301
 ldx #$8000
 stx $2181
 stz $2183
 stx $4302
 stz $4304
 stx $4305
 lda #1
 sta $420b
 ldx #$4000
 stx $2181
 stz $2183
 stx $4302
 lda #$fa
 sta $4304
 ldx #__EXTENDED_SIZE__
 stx $4305
 lda #1
 sta $420b
 ; Load the decoder extension from the gap following the pointer table.
 .import __DECODER_SIZE__
 ldx #0
copyDecoder:
 lda f:$f2b100,x
 sta $1100,x
 sta f:$7e1100,x
 inx
 cpx #__DECODER_SIZE__
 bne copyDecoder
 ldx #$3000
 stx $2116
 ldx #0
rescueTiles:
 lda f:$fff000,x
 sta $2118
 inx
 lda f:$fff000,x
 sta $2119
 inx
 cpx #2256
 bne rescueTiles
 lda #$30
 sta $210a
 lda #$32
 sta $210c
 stz $2113
 stz $2113
 stz $2114
 stz $2114
 lda #97
 sta $2121
 lda #$07
 sta $2122
 lda #$3d
 sta $2122
 lda #$d0
 sta $2122
 lda #$31
 sta $2122
 rtl
.res $8000-(*-modelStart),0
