; Deep Chat prompt adapter. Direct page $3000, DBR zero.
; $3100 feature IDs, $3140 chunk, $3160 state, $3180 pool, $31a0 next.
; $3200 sums are reused for candidate staging after the prompt.
; $3780 survives between turns. $3042 controls whether history is valid.
.segment "GATES"
.a16
.i16
.macro startSum
 sep #$20
 .a8
 lda #2
 sta $2250
 rep #$20
 .a16
.endmacro
.macro listenerDot vector,weights,count
 startSum
 .repeat count,i
  lda vector+2*i
  sta $2251
  lda f:weights+2*i,x
  sta $2253
 .endrepeat
 txa
 clc
 adc #2*count
 tax
.endmacro
.macro clipState
 .local minus,done
 cmp #$8000
 bcs minus
 cmp #33
 bcc done
 lda #32
 bra done
minus:
 cmp #$ffe0
 bcs done
 lda #$ffe0
done:
.endmacro

listen:
 lda $07
 and #255
 asl
 sta $44
 stz $46
 stz $58
 ldx #62
clearSums:
 stz $3200,x
 stz $31c0,x
 lda $42
 and #255
 beq clearBoth
 cmp #2
 bne keepMemory
 bra clearReply
clearBoth:
 stz $3780,x
clearReply:
 stz $3660,x
keepMemory:
 dex
 dex
 bpl clearSums
 ldx #0
 ldy #0
remember:
 listenerDot $3660,$fa0000,32
 lda $2307
 lookup $fba600
 sta $3160,y
 lda #0
 sta $3180,y
 iny
 iny
 cpy #16
 beq chunkStart
 jmp remember
chunkStart:
 ldx #14
clearChunk:
 stz $3140,x
 dex
 dex
 bpl clearChunk
 lda #9
 sta $48
featureLoop:
 ldx $46
 lda $3100,x
 sta $5c
 and #$1fff
 inx
 inx
 stx $46
 asl
 asl
 sta $4a
 asl
 tax
 .repeat 8,i
  lda f:$f90000+i,x
  and #255
  eor #128
  sec
  sbc #128
  clc
  adc $3140+2*i
  sta $3140+2*i
 .endrepeat
 ; 20 bytes per row. Form a 24-bit pointer into the linear SA-1 window.
 lda #$f6
 sta $0a
 lda $4a
 asl
 asl
 bcc :+
 inc $0a
:
 clc
 adc $4a
 bcc :+
 inc $0a
:
 clc
 adc #$8000
 bcc :+
 inc $0a
:
 sta $08
 .repeat 32,i
  ldy #(5*i/8)
  lda [$08],y
  .repeat ((5*i) .mod 8)
   lsr
  .endrepeat
  and #31
  sec
  sbc #16
  clc
  adc $3200+2*i
  sta $3200+2*i
 .endrepeat
 lda $46
 cmp $44
 beq fold
 ; Prefer boundaries after 5..9 features. Slot four takes the tail.
 lda $58
 cmp #48
 bcs continueChunk
 lda $48
 cmp #6
 bcs decrementChunk
 lda $5c
 bmi fold
decrementChunk:
 dec $48
 beq fold
continueChunk:
 jmp featureLoop
fold:
 ldx #0
 ldy #0
stateRow:
 listenerDot $3160,$fa0200,8
 lda $3140,y
 .repeat 5
  asl
 .endrepeat
 ; Add the signed chunk in the 40-bit accumulator before flooring.
 sta $2251
 lda #1
 sta $2253
 nop
 nop
 lda $2307
 lookup $fba600
 sta $31a0,y
 iny
 iny
 cpy #16
 beq attendChunk
 jmp stateRow
attendChunk:
 ldy $58
 .repeat 8,i
  lda $31a0+2*i
  sta $31c0,y
  iny
  iny
 .endrepeat
 sty $58
 lda $31ae
 lookup $fba400
 sta $4c
 stz $2250
 ldx #14
poolChunk:
 lda $31a0,x
 sta $3160,x
 sta $2251
 lda $4c
 sta $2253
 nop
 nop
 lda $2306
 clc
 adc #$4000
 .repeat 5
  lsr
 .endrepeat
 sec
 sbc #512
 clc
 adc $3180,x
 sta $3180,x
 dex
 dex
 bpl poolChunk
 lda $46
 cmp $44
 beq project
 jmp chunkStart
project:
 ldx #0
 ldy #0
outputRow:
 listenerDot $3180,$fa0280,8
 ; Arithmetic shift of the wide signed accumulator by six.
 lda $2306
 xba
 asl
 lda $2307
 rol
 sta $4e
 lda $2306
 xba
 asl
 asl
 lda $4e
 rol
 sta $50
 lda $3200,y
 clipState
 sta $52
 lda $42
 and #255
 cmp #2
 lda $3780,y
 bcc normalGain
 clc
 adc #128
 lsr
 sec
 sbc #64
normalGain:
 clc
 adc #128
 lsr
 sec
 sbc #64
 clc
 adc $52
 clc
 adc $50
 sta $54
 lda $30a0,y
 .repeat 3
  cmp #$8000
  ror
 .endrepeat
 clc
 adc $54
 clipState
 sta $3660,y
 lda $3780,y
 clc
 adc $52
 clc
 adc #128
 lsr
 sec
 sbc #64
 sta $3780,y
 iny
 iny
 cpy #64
 beq encoded
 jmp outputRow
encoded:
 sep #$20
 .a8
 stz $07
 jml f:gates



; $31c0 holds four prompt keys/values. Recompute the four gates with
; the first eight GRU channels as query. Leave recurrent state intact.
.a16
.i16
readAttention:
 ldx #14
clearReadout:
 stz $3180,x
 dex
 dex
 bpl clearReadout
 ldx #0
slotLoop:
 startSum
 .repeat 8,i
  lda $3660+2*i
  sta $2251
  lda $31c0+2*i,x
  sta $2253
 .endrepeat
 nop
 nop
 lda $2307
 lookup $fba400
 sta $5a
 stz $2250
 .repeat 8,i
  lda $31c0+2*i,x
  sta $2251
  lda $5a
  sta $2253
  nop
  nop
  lda $2306
  clc
  adc $3180+2*i
  sta $3180+2*i
 .endrepeat
 txa
 clc
 adc #16
 tax
 cpx #64
 beq pooled
 jmp slotLoop
pooled:
 ldx #14
scalePool:
 lda $3180,x
 clc
 adc #$4000
 .repeat 5
  lsr
 .endrepeat
 sec
 sbc #512
 sta $3180,x
 dex
 dex
 bpl scalePool
 ldx #0
 ldy #0
readRow:
 listenerDot $3180,$fa0500,8
 lda $2307
 clc
 adc $3660,y
 clipState
 sta $54
 stx $5a
 ldx $02
 lda f:$fa2000,x
 and #255
 beq noImage
 lda $30a0,y
 asl
 clc
 adc $30a0,y
noImage:
 ldx $5a
 clc
 adc $54
 sta $3700,y
 iny
 iny
 cpy #64
 beq readDone
 jmp readRow
readDone:
 jmp selectCandidates
