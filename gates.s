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
 lda $07
 beq resumeGates
 rep #$30
 .a16
 .i16
 jml f:listen
resumeGates:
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
copyHidden:
 lda $3700,y
 sta $3660,y
 iny
 iny
 cpy #64
 bne copyHidden
 jmp readAttention
selectCandidates:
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
 sta $0e
 rep #$20
 .a16
 stz $56
 lda $42
 and #$ff00
 bne allowPointer
 ldx $40
 lda f:$fa1000,x
 and #255
 beq ordinaryList
allowPointer:
 ldx $02
 lda f:$fa2000,x
 and #255
 beq ordinaryList
 ; Stage the row in the unused score buffer, preserving every original
 ; candidate in order unless the list is full and the noun is absent.
 ldy #0
 lda [$0c],y
 sta $3200
 xba
 and #255
 asl
 sta $54
 beq appendFocus
copyList:
 iny
 iny
 lda [$0c],y
 cmp $40
 beq ordinaryList
 sta $3200,y
 cpy $54
 bcc copyList
appendFocus:
 cpy #254
 beq replaceTail
 iny
 iny
 sep #$20
 .a8
 inc $3201
 rep #$20
 .a16
replaceTail:
 lda $40
 sta $56
 sta $3200,y
 lda #$3200
 sta $0c
 stz $0e
ordinaryList:
 sep #$20
 .a8
 lda $0e
 jml f:gotPointer


; Score the attention readout at $3700. The raw GRU state stays at $3660.
.a8
.i8
scoreRecurrent:
 ; Signed 32-element dot product at $FC8000 + 32 * token.
 rep #$20
 .a16
 lda $56
 beq ordinaryOutput
 cmp $10
 bne ordinaryOutput
 ; The inserted noun shares the mean output vector of common nouns.
 lda #$3000
 sta $08
 sep #$20
 .a8
 lda #$fa
 bra outputBank
ordinaryOutput:
 .a16
 lda $10
 clc
 adc #1024
 sta $15
 asl
 asl
 asl
 asl
 asl
 sta $08
 lda $15
 xba
 and #$001f
 lsr
 lsr
 lsr
 sep #$20
 .a8
 clc
 adc #$fc
outputBank:
 sta $0a
 lda #2
 sta $2250
 ldy #0
 rep #$20
 .a16
 .repeat 32,i
  lda $3700+2*i
  sta $2251
  lda [$08],y
  and #$00ff
  cmp #128
  bcc :+
  ora #$ff00
:
  sta $2253
  iny
 .endrepeat
 ldx $13
 lda $2306
 sta $3500,x
 ; Score the learned image residual only where a noun can follow.
 lda $70
 beq imageDone
 cmp $10
 beq imageDone
 lda $10
 cmp #6
 bcc imageDone
 cmp #3072
 bcs imageDone
 rep #$10
 .i16
 ldx $02
 lda f:$fa2000,x
 and #255
 bne imageScore
 sep #$10
 .i8
imageDone:
 ldx $13
 sep #$20
 .a8
 jml f:nextScore

; Packed Q3 word codes. $60 holds the recency-adjusted query.
.a16
.i16
imageScore:
 lda $10
 asl
 asl
 tax
 sep #$20
 .a8
 lda #2
 sta $2250
 rep #$20
 .a16
 .repeat 8,i
  lda $60+2*i
  sta $2251
  lda f:$fba800+(i/2),x
  .if i .mod 2
   .repeat 4
    lsr
   .endrepeat
  .endif
  and #15
  eor #8
  sec
  sbc #8
  sta $2253
 .endrepeat
 nop
 nop
 lda $2306
 clc
 adc #512
 bmi imageLow
 cmp #2048
 bcc imageIndex
 lda #2047
 bra imageIndex
imageLow:
 lda #0
imageIndex:
 lsr
 lsr
 lsr
 and #254
 tax
 lda f:imageCurve,x
 sep #$10
 .i8
 ldx $13
 clc
 adc $3500,x
 sta $3500,x
 sep #$20
 .a8
 jml f:nextScore
imageCurve:
 .incbin "curve.bin"
