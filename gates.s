; SA-1. Entry via JML, direct page $3000, DBR zero, no shared stack.
.segment "GATES"
.a8
.i8
; Input and hidden are signed Q5. Weights Q6. Read accumulator
; bytes 1 and 2 to obtain signed Q3 with floor rounding.
.macro dot first,count
 sep #$20
 .a8
 lda #2
 sta $2250
 rep #$20
 .a16
 .repeat count,i
  lda $3640+2*(first+i)
  sta $2251
  lda f:$fb8000+2*i,x
  sta $2253
 .endrepeat
 txa
 clc
 adc #2*count
 tax
 lda $2307
.endmacro
.macro lookup table
 .local negative,ready
 cmp #$8000
 bcs negative
 cmp #128
 bcc ready
 lda #127
 bra ready
negative:
 cmp #$ff80
 bcs ready
 lda #$ff80
ready:
 and #255
 sta $38
 stx $3a
 asl
 tax
 lda f:table,x
 ldx $3a
.endmacro
; Macro-local labels in lookup.
gates:
 rep #$30
 .a16
 .i16
 lda $02
 asl
 asl
 asl
 asl
 tax
 ldy #0
loadEmbedding:
 lda f:$fa8000,x
 and #255
 cmp #128
 bcc signDone
 ora #$ff00
signDone:
 sta $3640,y
 inx
 iny
 iny
 cpy #32
 bne loadEmbedding
 ldx #0
 ldy #0
gateRow:
 dot 0,48
 lookup $fba400
 sta $3700,y
 iny
 iny
 cpy #128
 beq gatesDone
 jmp gateRow
gatesDone:
 ldy #0
candidateRow:
 dot 0,16
 sta $30
 dot 16,32
 ; reset after hidden multiplication as in PyTorch GRU
 stz $2250
 sta $2251
 lda $3700,y
 sta $2253
 nop
 nop
 lda $2306
 clc
 adc #$4010
 .repeat 5
 lsr
 .endrepeat
 sec
 sbc #512
 clc
 adc $30
 lookup $fba600
 sta $30
 ; new = n + round(z * (old - n) / 32)
 stz $2250
 lda $3660,y
 sec
 sbc $30
 sta $2251
 lda $3740,y
 sta $2253
 nop
 nop
 lda $2306
 clc
 adc #$4010
 .repeat 5
 lsr
 .endrepeat
 sec
 sbc #512
 clc
 adc $30
 sta $3700,y
 iny
 iny
 cpy #64
 beq finishedRows
 jmp candidateRow
finishedRows:
 ldy #0
 ldx #0
copyHidden:
 lda $3700,y
 sta $3660,y
 sep #$20
 .a8
 sta $3600,x
 rep #$20
 .a16
 iny
 iny
 inx
 cpx #32
 bne copyHidden
 sep #$30
 .a8
 .i8
 rep #$30
 .a16
 .i16
 lda $02
 asl
 clc
 adc $02
 tax
 lda f:$fc5000,x
 sta $0c
 sep #$20
 .a8
 lda f:$fc5002,x
 jml f:gotPointer
