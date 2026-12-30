.p816
.export _makeHidden, _scoreBatch
.import _context, _cue
.segment "CODE"
.i8
.a8
; Model rows are 128 bytes. The pointer macro maps logical 32 KiB blocks
; into the cartridge's 64 KiB SA-1 ROM windows.
.macro pointer src, base, dest
 lda src+1
 clc
 adc #base
 lsr
 ora #$80
 sta dest+2
 lda src
 ror
 sta dest+1
 lda #0
 ror
 sta dest
.endmacro
_makeHidden:
 pointer _context, $a5, $21
 pointer _context+2, $b1, $24
 pointer _context+4, $bd, $27
 pointer _context+6, $c9, $2a
 pointer _cue, $e1, $2d
 ldy #127
loop:
 lda [$21],y
 clc
 adc [$24],y
 adc [$27],y
 adc [$2a],y
 adc [$2d],y
 sec
 sbc #124
 bcs positive
 lda #0
positive:
 lsr
 cmp #16
 bcc store
 lda #15
store:
 sta $3100,y
 dey
 bpl loop
 rts
; AX is the previous token. I-RAM $3200 holds up to 127 little-endian scores.
_scoreBatch:
 sta $3002
 stx $3003
 lda $0104
 bne failed
 lda $0102
 sta $35
 lda #1
 sta $3000
wait:
 lda $3000
 beq complete
 lda $0102
 sec
 sbc $35
 cmp #30
 bcc wait
 lda #$20
 sta $2200
 sta $0104
failed:
 lda #0
 rts
complete:
 lda #1
 rts
.export worker
worker:
 sei
 clc
 xce
 rep #$20
 .a16
 lda #$3000
 tcd
 sep #$30
 .a8
 .i8
 lda #$ff
 sta $222a
poll:
 lda $00
 beq poll
 lda $06
 cmp #2
 bne packedList
 jml f:gates
packedList:
 ; Packed 24-bit addresses, indexed by previous token or Keeper list.
 rep #$30
 .a16
 .i16
 lda $02
 asl
 clc
 adc $02
 tax
 lda f:$f28000,x
 sta $0c
 sep #$20
 .a8
 lda f:$f28002,x
gotPointer:
 sta $0e
 sep #$10
 .i8
 ldy $04
 lda [$0c],y
 sta $05
 sta $0f
 bne collectSetup
 jmp batchDone
collectSetup:
 ; Deep Chat uses dense GRU rows and never reads the sparse index.
 ldx #0
 lda $06
 cmp #2
 beq candidate
 ; Build an index of nonzero activations once for the whole batch.
 ldy #127
collect:
 lda $3100,y
 beq nextActivation
 tya
 sta $3400,x
 inx
nextActivation:
 dey
 bpl collect
 stx $14
 ldx #0
candidate:
 txa
 inc a
 inc a
 tay
 lda [$0c],y
 sta $10
 sta $3300,x
 iny
 lda [$0c],y
 sta $11
 sta $3301,x
 stx $13
 lda $06
 cmp #2
 bne checkWord
 jmp recurrent
checkWord:
 lda $11
 cmp #12
 bcc baseDot
 jmp recurrent
baseDot:
 pointer $10,$d5,$08
 lda #2
 sta $2250
 stx $13
 ldx $14
 beq storeScore
dot:
 dex
 ldy $3400,x
 lda $3100,y
 sta $2251
 stz $2252
 lda [$08],y
 sta $2253
 stz $2254
 cpx #0
 bne dot
storeScore:
 ldx $13
 rep #$20
 .a16
 lda $2306
 sta $3200,x
 sep #$20
 .a8
 lda $06
 beq nextScore
recurrent:
 jml f:scoreRecurrent
nextScore:
 inx
 inx
 dec $0f
 beq batchDone
 jmp candidate
batchDone:
 stz $00
 jmp poll

; Exact floor(dice / 3) without a software divide for every candidate.
.segment "DECODER"
.export _jitter
_jitter:
.repeat 256, roll
 .byte roll / 3
.endrepeat
.include "gates.s"
.include "listener.s"
