.p816
.export _makeHidden, _logit
.import _context, _cue
.segment "BSS"
activation: .res 128
score: .res 2
.segment "CODE"
.i8
.a8
; Rows are 128 bytes, 256 per LoROM bank. Scratch DP begins after cc65's runtime.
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
_logit:
 sta $3002
 stx $3003
 lda #1
 sta $3000
wait:
 lda $3000
 bne wait
 lda $3004
 ldx $3005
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
 pointer $02,$d5,$08
 lda #2
 sta $2250
 ldy #127
dot:
 lda $3100,y
 beq skip
 sta $2251
 stz $2252
 lda [$08],y
 sta $2253
 stz $2254
skip:
 dey
 bpl dot
 lda $2306
 sta $04
 lda $2307
 sta $05
 stz $00
 bra poll
