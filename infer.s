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
.incbin "iris.bin"
