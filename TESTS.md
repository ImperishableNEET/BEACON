# SA-1 release validation

## Browser player

The [hosted player](https://imperishableneet.github.io/BEACON/) and the standalone HTML file on main use the same ROM and controls. On a touch screen, try entering `FC` on the built-in keyboard and tapping Send. Then tap the message field, type `I FOUND A KEY` and use the keyboard's Send or Enter key. Check that each message transmits once and that IRIS acknowledges the key.

## v1.4.0 · Loud and Clear

Run `python3 bench_events.py ../Beacon139` with a v1.3.9 checkout. Each trial starts fresh. The table counts immediate replies containing the object as a word across 16 objects and three verbs. Direct recall scored 48/48 in all six runs.

| Channel | v1.3.9 | v1.4.0 |
| --- | ---: | ---: |
| Night Watch | 9/48 | 48/48 |
| Free Chat | 17/48 | 48/48 |
| Deep Chat | 26/48 | 26/48 |

Night Watch and Free Chat acknowledge accepted objects with authored lines. Deep Chat generates its own response. In a fresh DC session, `I LOST MY FATHER` followed by `WHAT DID I LOSE` still produces “The father is still here.” A direct reminder now preserves ownership. The log recognizes short noun phrases and trims common time and place expressions. Unusual word order, idioms and longer phrases can still confuse it.

The build regenerates asides.inc using index_asides.py. Regenerate it before host tests if you edit the command table. The host checks 110 inputs per channel, including cases where a word appears inside a longer report. It also checks pronouns, corrections, ownership and forgetting.

A 39-message run in bsnes Mercury Accuracy and offline Firefox matched on 38 replies. The rescue lamp was blue in bsnes and red in Firefox, consistent with the timing-dependent case selection. The memory, Keeper, post-rescue, hybrid and world ROM suites and sanitized host checks passed. All 360 Keeper replies and 20,000 Free Chat AM I REAL replies matched v1.3.9.

## v1.3.9 · Radio Log

Run `python3 bench_events.py ../Beacon138` with an extracted v1.3.8 tree. The host starts fresh for each of 16 objects and three verbs. A reply passes if it contains the object as a word.

| Channel | v1.3.8 | v1.3.9 |
| --- | ---: | ---: |
| Night Watch | 16/48 | 48/48 |
| Free Chat | 16/48 | 48/48 |
| Deep Chat | 29/48 | 48/48 |

These results measure the game's explicit recall routes. The game stores one phrase per verb in volatile RAM. Deep Chat can still generate the reply when it names the remembered object. Otherwise IRIS gives a direct reminder. The test also checks corrections, switching channels, clearing memory and saying goodbye. Training data, neural weights and Keeper lists match v1.3.8. The host matched all 360 Keeper replies and 20,000 Free Chat responses to AM I REAL, including 82 confessions.

We ran this sequence in bsnes Mercury Accuracy and offline Firefox on both builds.

```text
FC / I FOUND A KEY / I SAW AN OWL / I LOST MY HAT
WHAT DID I FIND / WHAT DID I SEE? / WHAT DID I LOSE
NW / WHAT DID I SEE / DC / WHAT DID I LOSE
HELLO IRIS / WHO IS IRIS / GOODBYE IRIS
WHO IS THE KEEPER / IS HE DEAD / FC / FORGET ME / WHAT DID I FIND
```

In v1.3.8 only the key came back correctly. The watch gave the current lamp color when asked about the owl, which varied with boot timing. In v1.3.9 the two players agreed on all 19 replies including the five object queries. Host sanitizers and the bsnes memory, hybrid, keeper and post suites passed. Physical SNES testing remains pending.


## Cadence — Deep Chat grammar against v1.3.7

The GRU is frozen. Eight hand-defined contexts select learned preferences among 16 token classes. The cartridge adds a signed score to the GRU prediction before sampling. Three contexts model endings, including whether a comparison still needs LIKE. Nothing forces a sentence to end. The opening adjustment gives question words a small advantage. Four Deep-only candidate lists exchange weaker verb choices for LOOKS, FEELS, MEANS and SAYS without changing the number of random draws per list. WONDER already had several alternatives.

Run python cadence.py after the existing packing and training steps and before bash build.sh. It fits 18 pairwise contrasts, including four corrected generations in cadence.tsv. Classes, scores and cloned lists use 2,594 bytes after the piece vocabulary. The state costs one byte of WRAM. No external inference. The supplied chat.bin includes this step.

Run python bench_cadence.py ../Beacon137 cadence against an extracted v1.3.7 tree. Each conversation starts from the same host reset. The 360 follow-ups informed tuning. The last two columns count replies containing an associated word, a weak relevance measure.

| Variant | EVER SLEEP | ? | Distinct | Familiar /144 | Unseen /216 |
|---|---:|---:|---:|---:|---:|
| v1.3.7 | 17 | 36 | 283 | 67 | 38 |
| Candidate changes | 18 | 36 | 283 | 67 | 38 |
| Plus clause and opening scores | 1 | 34 | 297 | 70 | 40 |
| Plus endings | 1 | 41 | 290 | 67 | 37 |

Direct question proxy (selected opening words and a question mark) rose from 7 to 21. On 570 poetry responses excluding the name command, distinct replies went from 400 to 396 and questions from 5 to 10. In a continuous run cycling all 24 dream.tsv prompts 100 times, exact lines at their corresponding prompt rose from 5 to 6. These are proxies. Compare the 24 changed exchanges in cadence-pairs.txt before opening cadence-key.txt. No independent human ratings yet.

A separate post-selection test (python cadence_transfer.py ../Beacon137) used 16 subjects and six paths each. The specified malformed patterns fell from 19 to 0 in 384 replies, questions rose from 28 to 43 and distinct replies fell from 297 to 292. Repetition persists. “I wonder what the light looks like?” appeared 11 times. “I wonder what the answer?” still appeared three times. The reserved resonance-test.txt association result slipped from 7 to 6 of 216 with 4 controls each. No evidence of better overall topic tracking.

Both versions recalled 118/120 facts in bench_reverie.py. The host matched 2,000 mixed Free Chat responses, 20,000 AM I REAL replies (82 confessions) and 360 Keeper answers. Host checks, bsnes-mercury accuracy hybrid and memory tests passed. A fresh DC / I FOUND A SUNSET / HOW SO / AND THEN / WHY yielded the same text in bsnes and offline Firefox. No physical cartridge test.


This cartridge requires SA-1 support. The main CPU runs the game and computes Free Chat activations. The SA-1 also computes the Deep Chat GRU. chat.s transfers activations and output row indices through shared I-RAM and waits for the cartridge CPU to complete its multiply-accumulate loop. No host language processing runs during play. Physical hardware remains untested.

## Resonance v1.3.7 versus v1.3.6 (39d50c6)

Use an extracted v1.3.6 checkout as ../Beacon136. Run each Python benchmark with that folder as its first argument. Target and control count replies containing at least one expected word or a word assigned to the next subject, respectively. Each test repeats subjects across several related prompts. These counts measure lexical overlap. Grammar, meaning and poetic quality still require judgment.

| Generated replies | Undertones (v1.3.6) target / control | Resonance target / control |
|---|---:|---:|
| bench_after.py, 144 follow-ups after direct recall | 44 / 20 | 67 / 18 |
| bench_undertones.py, 216 replies | 21 / 5 | 38 / 3 |
| bench_undertones.py with resonance-test.txt as second argument, 216 replies | 3 / 5 | 7 / 4 |

The first two sets informed development. The third mapping was reserved before training the selector. Words and themes can overlap older training. Some targets are difficult to emit from the restricted lists. Distinct replies were 174 versus 174 on Undertones and 174 versus 171 on the reserved set. In the 144 follow-ups the source noun occurred zero times in both versions. Disabling the new score and memory read together gave 21 related hits in 144.

Run bench_recall.py ../Beacon136 --images --fresh --drift. The all-vocabulary projection before candidate adjustments fell from 487 to 473 of 660 first associations and 586 to 579 after three turns. bench_reverie.py retained 118/120 direct hits and zero subsequent echoes in 360. memory_bench.py matched 360 Keeper and 20,000 Free Chat comparisons including 82 confessions. Both versions produced 401 distinct replies and 178 top-eight openings on the 600-turn poetry sequence.

The seven clock answers took 470 frames in bsnes versus 473. Length varies. test.py CORE hybrid and memory passed, the host and bsnes matched on 20 turns, and offline Firefox produced the sunset exchange shown in the README. The host sanitizer suite passed. Physical hardware remains untested.

### Scoring and reproduction

Run python resonance.py with PyTorch in a training copy. It updates chat.bin and resonance.inc. The standard build uses the supplied files. It reuses the Undertones subject codes, uses four actual Deep-only candidate lists and substitutes three slots across THE, A and MY. A one-input network with eight hidden ReLUs ranks in-theme words against sampled alternatives from the same lists. Training simulates two previous images using sampled candidates. At runtime the last two stored reply images supply those inputs. The 128 signed 16-bit outputs tabulate the network across quantized similarity values. This is an approximation of contextual relevance. Subtracting a global mean topic vector in a separate trial reduced target hits and was dropped.

The decoder clips the grammar activation before adding the memory residual. One dot product therefore preserves both contributions. build.sh checks the output row bound for signed 16-bit scores. The SA-1 adds a learned adjustment for eligible words during indirect reads, excluding the retrieved token itself. Explicit recall keeps its single-answer bonus. The style prior and ordinary random sampling are active.

## Undertones versus v1.3.5 (8cdd0ac)

Run python bench_recall.py ../Beacon135 --images --drift, then repeat with --novel or --fresh. The C decoder gets a known token, identical forced filler replies and zero or three AND THEN turns. Score paired assignments of related nouns with all vocabulary items competing. The test has 66 pairs times ten phrasings using only twelve subjects. It measures relative preference, not free-form accuracy. The earlier --images protocol used a factual question, which preserves the trace.

| Associations / 660 | Hybrid first | New first | Hybrid after three | New after three |
|---|---:|---:|---:|---:|
| Familiar | 651 | 655 | 393 | 631 |
| Earlier alternate keys | 435 | 445 | 380 | 491 |
| New keys | 458 | 487 | 420 | 586 |

The new key list was fixed before training. Alternate and new keys were excluded as theme seeds and starting prompts. They can occur in lexical data, earlier networks and sampled responses. Weighting was tuned after inspecting results. This is a development comparison.

Normal generation is a harder test. Run bench_undertones.py ../Beacon135. In 216 replies the target word appeared 20 versus 21 times, with a mismatched control at 4 versus 5. bench_after.py gives 41 versus 44 related hits in 144 replies, with controls rising from 14 to 20. These measures show no clear overall improvement in spontaneous topic adherence. bench_reverie.py gives 118/120 direct hits for both, with 1 versus 0 later mentions in 360 replies.

The bsnes hybrid and memory scripts passed, as did the sanitizer checks. The clock and extra subject transcripts agreed with the host on 20 turns. Clock exchange timing was 473 frames versus 450 in Hybrid, excluding the channel command. Both versions had 401 distinct poetic responses and 178 top-eight openings on 600 turns. All 360 Keeper and 20,000 Free Chat comparisons matched, including 82 confessions. Physical hardware untested.

### Training and layout

Run python undertones.py DATA ../Beacon135 in a training copy with Torch and GCC, using wordnet.zip (WordNet 3.0) and examples.json from prepare.py. It writes the unused portion of chat.bin block 82 from offset 10240, outside the original neural weights. Existing WordNet and conversation notices apply. The normal build uses the included file. Linker and boot DMA now start extended code at 3800 hex. No external data is needed to play.

WordNet glosses, 87,796 question examples and character trigrams contribute to a lexical distribution over 22 themes. A contrastive objective trains eight-channel theme vectors through the frozen projection. The repetition loss samples words from 196 seven-reply host rollouts (1,372 turns, 76,800 resampled training items). This is a smaller training set than 50,000 distinct conversations. The teacher uses handcrafted theme descriptions. It does not backpropagate through complete sampled dialogues.

Each of 3,072 vocabulary keys costs four bytes. A hashed four-letter prefix table and theme codes provide a coarse fallback with collisions, not exact new-word storage. On an indirect read, a second recent subject contributes if its dot product clears a recency threshold. The evolving state carries three quarters of the first read immediately after a subject, then one quarter on later reads. The readout gain was tuned for eligible positions. probe_subjects.py prints host diagnostics.

## Hybrid memory build

The existing classifier routes event and image questions (actions 5 through 9) to a one-turn pointer with a 940-point candidate bonus. This answer preserves the source trace. The next indirect follow-up uses the learned turn GRU. No forced ban on the noun. Afterimage weights unchanged.

| Development measure | Reverie | Afterimage | Hybrid |
|---|---:|---:|---:|
| Direct mentions in 120 found-object trials | 116 | 0 | 118 |
| Original noun in 360 subsequent replies | 337 | 2 | 1 |
| Related word on 144 follow-ups | 10 | 37 | 41 |
| Control word on those follow-ups | 9 | 18 | 14 |
| Alternate subject paired associations, first / second of 660 | 461 / 384 | 435 / 481 | 435 / 476 |
| Seven clock exchange answers in frames | 329 | 480 | 450 |

Use bench_reverie.py, bench_after.py, memory_bench.py and bench_recall.py --images (also --novel), with the baseline directory as first argument. Run test.py CORE hybrid and test.py CORE memory for bsnes. The hybrid scored 651 and 658 on the two familiar-topic association tests. Turning off just the neural read reduced related-word hits to 21 of 144. These word checks do not establish semantic continuity. Different outputs affect frame counts. The eight clock turns matched the host. Host sanitizer checks passed. Keeper, AM I REAL and both poetic diversity counts matched v1.3.4. Physical hardware untested.

## Afterimage development experiment versus v1.3.4 (910eefb)

Run python afterimage.py with PyTorch to regenerate after.inc before build.sh. The 8-unit turn GRU uses 960 signed-byte weights and 256 readout weights at the end of block 119. The 16-bit sums are bounded by 40 x 32 x 14. The main CPU updates the state after a Deep Chat reply. The SA-1 receives a small seed adjustment and a larger read at positions where nouns can follow. Existing event selection remains. On retrieval the focus list is cleared. There is no memory-token bonus or forced candidate. Current prompt focus remains for ordinary turns.

Training uses the frozen word model to encode 4,096 synthetic four-turn examples from 16 hand-defined association families. These are templated sequences, not natural conversations. Three predicted images, mismatched-history contrast, noise and an initiating-word penalty train the turn GRU. Inference uses the actual previous decoder state. The benchmark informed tuning.

Run python bench_recall.py ../Beacon134 --images and repeat with --novel. The forced C history supplies a known token and identical filler replies. All 4,096 outputs compete without the sampler. Score the correct assignment of two associated nouns to swapped histories over 66 pairs and ten phrasings. These comparisons reuse the same nouns.

| Neural association, out of 660 | Reverie | Afterimage |
|---|---:|---:|
| Training themes, first image | 480 | 651 |
| Training themes, second image | 378 | 651 |
| Alternate subjects, first image | 461 | 435 |
| Alternate subjects, second image | 384 | 481 |

Alternate subjects are absent as initial keys in the turn corpus. They are in vocabulary and may be known from other training. This is a development probe, not a blind test.

Run python bench_after.py ../Beacon134. Last three counts cover 8 subjects x 6 question sequences x 3 subsequent generated replies, excluding the repeated first query. Related means at least one word from a small list. Control uses the next subject's list. Word matches can be accidental.

| Follow-ups, out of 144 | Related | Control | Original noun |
|---|---:|---:|---:|
| Reverie | 10 | 9 | 137 |
| Reverie without pointer | 20 | 15 | 5 |
| Afterimage | 37 | 18 | 0 |
| Afterimage without neural read | 22 | 20 | 2 |

Direct recall suffers. In bsnes the clock question returned THE SHIP IS A LITTLE LIKE YOU. All eight afterimage turns matched the host. The seven generated answers took 480 frames versus 329 on the same Reverie inputs including changed reply lengths. The memory script and sanitizer checks passed. Run python memory_bench.py ../Beacon134 for the 360 Keeper and 20,000 AM I REAL comparisons, all identical including 82 confessions. Both had 401 distinct replies and 178 top-eight openings in 600 poetic turns. These counts do not measure literary quality.

## Reverie versus v1.3.3 f22cd93

Run bench_reverie.py, bench_recall.py, bench_recall.py with --chain and memory_bench.py with the baseline folder first. Train as below using v1.3.3 for sampling.

| Deep Chat | Recall | Reverie |
|---|---:|---:|
| Found noun after two detours, ten prompts x twelve nouns | 71/120 | 116/120 |
| Same noun three replies later | 2/120 | 111/120 |
| Forced shared / image pairs of 660 | 597 / 590 | 611 / 593 |
| Forced chain after one / two turns of 660 | 516 / 564 | 660 / 659 |
| Distinct replies / top eight openings in 600 | 401 / 178 | 401 / 178 |

Chain injects a known noun then forces identical book replies. All-vocabulary paired likelihoods retain retrieval but omit candidate filtering and copying. Development prompts overlap training. Mentions count even in nonsense. Removing focus on four forms left 1/48 immediate and 1/48 final mentions. Removing the trace too gave 0 and 7. No independent trace gain established.

Thirteen distilled actions include continuations. Synthetic sequences use paraphrase contrasts and sampled reply pools. Learned event logits rank compatible slots with fixed age and active biases. Eight signed channels per slot pool final decoder state with confidence-gated diagonal recurrence. Projection and update are fixed, not a separately trained GRU. Generator frozen. Corrections clear neural history and use shared memory. Keeper and AM I REAL matched. bsnes passed reverie and memory scripts.

## Deep Chat episodic retrieval versus v1.3.2

Baseline 532417c. Run python bench_recall.py ../Beacon132 and python memory_bench.py ../Beacon132 against an extracted baseline with GCC and NumPy. To retrain the route and pointer scores use python train_recall.py ../Beacon132 DATA_DIRECTORY with PyTorch and the examples.json from prepare.py. The standard build uses recall.inc.

The 64-unit offline GRU sees synthetic event sequences with sampled v1.3.2 replies grouped by event, corrections, shuffled topics and unrelated OpenAssistant examples. Its 12 action scores train a signed-byte trigram classifier with soft targets and a competing-label loss. Runtime selects the best compatible event in eight Deep Chat turns. Each stores one player token, one IRIS image token and an event category. The learned score margin and age control an additive vector from the existing output embedding and a copy bonus through the existing candidate system. Key matching, recency, thresholds, noun filtering and candidate promotion use code. This is hard attention and bounded vocabulary copying. Selection does not preserve arbitrary names, whole sentences or the full meaning of a dream. Switching channels, forgetting and the Keeper boundary reset neural history.

| Measure | v1.3.2 | New |
|---|---:|---:|
| Controlled prompt and reply, paired assignments | 462/660 | 597/660 |
| Controlled reply alone | 261/660 | 590/660 |
| Found object after two detours, first three phrasings | 0/36 | 35/36 |
| WHAT THING DID I FIND | 0/12 | 12/12 |
| REMIND ME WHAT I FOUND | 0/12 | 0/12 |
| WHAT DID I LOSE, correct book | 0/12 | 12/12 |
| Distinct replies on 600 poetic turns | 401 | 401 |
| Top eight openings | 178 | 178 |
| 12 standard turns in frames | 592 | 617 |
| Nine continuity turns in frames | 304 | 328 |

The first two rows use the C encoder and recurrent code with forced previous replies, a supplied whole-word memory value and a reference answer of THE plus the noun and punctuation. NumPy scores all 4096 outputs including end, with no candidate mask or direct copy bonus. The retrieval vector remains active. The same twelve vocabulary nouns recur in 66 pairs across ten phrasings. Four unavailable single-token nouns from the earlier exploratory set were replaced for both versions. These are development measures of association, sensitive to wording and overlapping training forms. They do not measure free conversation accuracy. The remaining language checks use the normal exchange path. Generated text can still be ungrammatical or contradict remembered information.

All 360 Keeper comparisons and 20,000 AM I REAL responses matched including 82 confessions. The 33 standard, continuity and Free Chat turns matched between host and bsnes. Browser playback reproduced the clock and book exchange. The Windows host ran the conversation comparisons. Docker sanitizer checks used a non-PIE test executable after intermittent startup crashes with PIE. Physical hardware remains untested.

## Shared conversation memory versus v1.3.1

The baseline is abc89f7. The 4 MiB ROM stores 1,536 signed route weights and a code extension. DMA mirrors the main code and loads the extension from block 116 into work RAM at boot. The program runs in bank 7E with data bank 00. The shared conversation state occupies 495 bytes at $0200 through $03EE. The original chat.bin is byte-identical.

The 48-unit training GRU reads synthetic dialogue sequences and samples of the old decoder's replies. A three-way integer perceptron learns its decisions from the current line. On selected Deep Chat follow-ups, the gate uses the usual mix, a weaker player trace without the last reply, or a weaker trace with the reply. The word encoder and generation weights stay frozen. The gate learns routing only. Dialogue training uses repetitive structures and the larger network's labels converged to the synthetic teacher labels. The scripted probes influenced development.

The shared layer quotes recent statements and handles specific corrections, simple actor questions, personal preferences, a pending question about someone missed, and a short recalled image. It can confuse stale references and misses paraphrases. The independent game state and the dedicated Keeper path retain priority in their own interactions. Generated text can still wander.

| Test | v1.3.1 | Shared |
|---|---:|---:|
| Raw reversed roles / 198 | 130 | 130 |
| Raw previous prompt and answer / 66 | 35 | 49 |
| Raw previous answer only / 66 | 39 | 39 |
| Raw corrections / 66 | 35 | 40 |
| Raw topic switches / 66 | 42 | 42 |
| Raw negation / 48 | 45 | 45 |
| Distinct poetic replies / 600 | 397 | 401 |
| Top eight openings / 600 | 183 | 178 |
| Generated pronoun echoes / 96 | 84 | 84 |
| Deep Chat frames / 12 prompts | 572 | 592 |
| Continuity frames / nine turns | 311 | 304 |

The first six rows compare paired likelihoods without word-selection rules. Both checkpoints predict 2,799/12,182 and 11,701/65,770 next tokens. The poetry test enters through exchange() in both builds, including game commands. This differs from the old direct chat() score of 399. Variety is a proxy for voice.

The host ran 240 scripted conversations using two families of prompts in each mode. Each of 40 correction, short-answer, personal recall, return, history, mode-switch, detail and actor checks per mode matched its target. The tests check phrases and quoted statements, with substantial overlap with written handlers. Cross-mode corrected object recall rose from 4/40, 0/40 and 4/40 to 40/40 each in Night Watch, Free Chat and Deep Chat. Returning to a noun rose from 28, 24 and 22. All 360 Keeper responses and 20,000 Free Chat AM I REAL outputs matched, including 82 confessions.

The emulator and offline Edge player passed the correction, switch, personal question, Keeper and forgetting sequence. The 21 standard and continuity ROM replies matched the host. On Windows the test harness exits after flushing successful checks to avoid a libretro process-detach crash.

Use an extracted v1.3.1 tree in ../Beacon131. Run python memory_bench.py ../Beacon131, python train_routes.py ../Beacon131 and python test.py CORE memory. For the neural benchmark use the existing data preparation below, then python benchmark_joint.py DATA_DIRECTORY ../Beacon131/chat.bin chat.bin from this directory. Only the working build uses the new route weights.

## Joint Deep Chat versus Undertow

Baseline 41630aa. The 4,194,304-byte ROM keeps the original 32-unit GRU architecture and the original sampler. Only eight Deep Chat weight arrays and the format tag differ inside chat.bin. Code changes mark boundaries and adjust prompt history. The first three encoder slots end at a separator after five to nine trigrams or at nine. The fourth takes the rest. Long words can still split.

Training used contrastive prompt pairs, corrections, switches and follow-ups informed by the previous answer. Gradients pass through rounded versions of the eight arrays, including the GRU and output matrix. The original five-bit table stays frozen. A soft target from Undertow helps preserve the voice. Directly imitating the role templates led to 201 distinct poetic replies in 600 turns. The revised run ranks those pairs without directly imitating their reference lines. We compared seven checkpoints and three prompt history strengths. We chose tide1 with twice the original trace contribution at inference. The older tests and synthetic probes informed selection.

### Unrestricted neural scores

Run benchmark_joint.py as described in the README. All 4,096 logits compete, with no follower lists, focus, projected nouns, topic boosts, sampling penalties or other word rules. The host evaluator reads exported integers and divides output dot products by 128 before softmax. For both builds the 3,072 whole-word dot products after THE matched C on 25 prompts. The full-vocabulary comparisons run offline. The ROM uses its normal sampler.

| Measure | Undertow | Joint |
|---|---:|---:|
| Correct next tokens, 1,059 complete-word replies | 2,779 / 12,182 | 2,799 / 12,182 |
| Loss in nats per token, lower is better | 5.18302 | 5.09705 |
| Loss with shuffled prompts | 5.37309 | 5.28663 |
| Replies scoring better with the real prompt | 676 / 1,059 | 676 / 1,059 |
| Correct next tokens, additional 3,668 replies | 11,446 / 65,770 | 11,701 / 65,770 |
| Additional loss in nats per token | 5.81422 | 5.72093 |
| Direction of subject preference after THE | 106 / 135 | 122 / 135 |
| Reversed roles, paired assignment | 106 / 198 | 130 / 198 |
| Negation | 46 / 48 | 45 / 48 |
| Follow-up using prior prompt and reply | 45 / 66 | 35 / 66 |
| Clue in previous reply alone | 21 / 66 | 39 / 66 |
| Corrections | 37 / 66 | 35 / 66 |
| Topic switches | 37 / 66 | 42 / 66 |

Next-token scoring supplies the true prefix. The additional split was first evaluated after selection. It uses test replies containing word pieces, deduplicated against training replies and one another, excluding authored originals and sequences longer than 33 tokens including boundary markers. Both losses improve by similar amounts under shuffled prompts and real prompts. General prompt sensitivity looks flat.

The synthetic pairs use twelve nouns outside the new training templates. Each trial compares the sum of two reference reply log probabilities against the swapped assignment. Ties count as misses (three versus two on prior answer, none elsewhere). Many trials share phrasing. Negation checks one stylistic association. These probes measure preferences and cannot establish comprehension.

Greedy generation from cold starts with no rules, capped at 18 tokens on deep-eval.tsv, matched a target word on 2/24 versus 1/24 prompts. Distinct outputs fell from 22 to 19. IRIS still wanders without guidance.

### Playable build

With normal rules, 600 poetic turns gave 419 versus 399 distinct replies and 139 versus 131 distinct three-word openings. The top eight accounted for 174 versus 182 turns. Standard word matches rose from 556 to 569 of 600. Pronoun echoes rose from 82 to 84 of 96. See [24 randomized pairs](DEEP-PAIRS.md) for a subjective check.

bsnes Mercury Accuracy matched the C decoder on 12 standard, nine continuity and 14 additional turns. Standard timing moved from 573 frames (77 words) to 572 (74 words), continuity from 298 to 311. Free Chat took 425 frames in both. Free Chat, Keeper, wake, aliases, stance and echo logs matched exactly. Host comparisons matched 2,300 Free Chat, 120 Keeper and 20,000 AM I REAL replies including 82 confessions. Sanitizer checks passed. Offline Edge reproduced the host replies for the clock, robot, missing someone and three Keeper turns, then returned to Night Watch.

## Undertow versus v1.2.5

Baseline f9624db. Lossless five-bit packing reduces the prompt table from 256 to 160 KiB. New trigram embeddings use 64 KiB. Matrices, noun flags and a shared noun output vector take part of the remaining 32 KiB. The original GRU, Free Chat and Keeper weights and candidate directories match the baseline byte for byte.

A bidirectional prompt encoder and 320-unit decoder trained offline for six epochs on the existing mix, voice material and additional relational examples. The student learns a correction to the old prompt. Its eight-unit recurrent encoder reads four groups of up to seven trigrams. A learned projection reads the last GRU state from the previous reply. Synthetic follow-ups train this projection. Each generated token queries the four states through independent sigmoid gates. Order within a group is still lossy. We compared nine student epochs and five attention epochs at two strengths on development prompts. We selected undertow8 and attention3 with half readout strength for varied openings, noun retention and continuity.

| Measure | v1.2.5 | Undertow |
|---|---:|---:|
| Frames for 12 Deep Chat prompts | 685 | 573 |
| Slowest reply in that run | 86 | 70 |
| Frames for nine continuity prompts | 365 | 298 |
| Frames for 12 Free Chat prompts | 425 | 425 |
| Distinct replies on 600 poetic turns | 382 | 419 |
| Distinct three-word poetic openings | 124 | 139 |
| Replies using the eight most frequent poetic openings | 219 | 174 |
| Correct next tokens on 12,182 targets | 2,857 | 2,853 |
| Correct words on 9,774 targets | 1,180 | 1,186 |

Windows bsnes Mercury Accuracy, test.py deep, carry and chat. The standard Deep Chat run generated 82 versus 77 whitespace-separated words. Timing includes differences in reply length. The ROM matched the host on 12 Deep Chat, nine continuity and 14 additional turns including uncommon nouns, reversals, a 28-character prompt, Keeper and returning to ordinary conversation. Free Chat, stance, Keeper, wake, aliases and echo matched baseline reply text. The host matched 2,300 Free Chat replies, 120 Keeper replies and 20,000 AM I REAL replies, including 82 confessions. An offline Edge run exercised Deep Chat, the Keeper and returning to Night Watch.

Run python3 test_listener.py /path/to/v1.2.5 against an extracted source tree. After the forced prefix THE, swapping nouns shifted the relative raw score toward the new subject on 106 of 135 pairs, versus 98 before. This measures direction even if neither word wins. THE CAT BIT THE BAT and its reversal now differ in 21 of 32 initial dimensions, previously zero. Generated answers still get the roles wrong.

| Configuration | Standard / 600 | Additional / 120 | Less common nouns / 60 | Pronoun / 96 |
|---|---:|---:|---:|---:|
| v1.2.5 | 503 | 78 | 1 | 75 |
| v1.2.5 without focus | 35 | 2 | 0 | 4 |
| Updated selection rules alone | 521 | 69 | 43 | 83 |
| New encoder without per-token attention | 564 | 75 | 42 | 83 |
| Full network with static lists | 523 | 81 | 3 | 82 |
| Full network without focus or insertion | 32 | 6 | 0 | 2 |
| Full system | 556 | 77 | 45 | 82 |

Counts measure word reuse. The selector admits one missing concrete noun after selected determiners and scores it using the mean vector of common nouns. The pronoun bonus rose from 500 to 600 after a weaker development result. The less common noun set helped tune selection. Explicit focus and candidate rules account for much of the gain. The neutral benchmark supplies correct prefixes, uses static lists and excludes history and focus bonuses. This reused set shows little change in general prediction. No human preference score is claimed. [Compare the replies](DEEP-PAIRS.md).

## Historical v1.2.5 inference timing

Baseline a38686e rebuilt byte-for-byte with Ubuntu cc65 2.19-1. Each build ran the same 12 neural-prompts.txt messages in order from a fresh boot with test.py deep on Windows x64 bsnes Mercury Accuracy. Counts exclude the two mode commands. Each row adds one change to the preceding build.

| Build | Frames | Mean | Maximum |
|---|---:|---:|---:|
| Baseline | 780 | 65.0 | 103 |
| Read signed state directly in the unrolled output loop | 755 | 62.9 | 100 |
| Skip Free Chat activation indexing during Deep Chat | 754 | 62.8 | 100 |
| Collect prior follower positions once per token | 685 | 57.1 | 86 |

All four builds displayed identical replies on these prompts. The single frame attributed to indexing is at the measurement resolution. The final build used 12.2% fewer frames overall. Median fell from 66 to 59. The nine carry prompts took 365 frames versus 403. Free Chat took 425 frames in both runs.

Compared the answer areas for 83 exchanges across deep, carry, chat, keeper, wake, aliases, stance and echo with only frame counts stripped. All matched. Separate GCC host comparisons used the 23 conversation_bench.py prompts for 100 consecutive cycles in each chat mode and 20,000 AM I REAL probes from a fresh Free Chat start. All 24,600 matched, including 82 occurrences of I AM A LANGUAGE MODEL. These repeated scripts test regressions on specific inputs. Physical SA-1 timing remains untested.

## Repeated endings and Night Watch dialogue

Run `python3 test.py "$core" echo` to test the hands question after returning from Deep Chat. On 1,000 consecutive DO YOU HAVE HANDS host probes from a fresh start, 397 replies were shortened compared with v1.2.1. None repeated HAVE HANDS. The 20,000-prompt AM I REAL run still produced 82 occurrences of I AM A LANGUAGE MODEL.

The filter only trims an optional second sentence when both endings match for 12 characters, including punctuation. It can discard a distinct sentence with the same ending. The ordinary ROM test checks the loss message, replay, the new FORGET ME response and memory clearing.

## Sentence variety versus the pre-retraining build

The baseline uses v1.2.0 model bytes with the local Night Watch return line. The v1.2.5 tag preserves the earlier pair file. No independent preference rating is claimed.

Run `python3 voice-bench.py /path/to/baseline` on Linux with GCC. Each stream starts fresh. The noun set repeats 24 prompts 25 times and the poetic set repeats 20 prompts 30 times. Openings are the first three words, ignoring punctuation. Each model has its own eight most frequent openings.

| Measure / 600 replies | Nouns before | Nouns after | Poetic before | Poetic after |
| --- | ---: | ---: | ---: | ---: |
| Distinct openings | 92 | 107 | 92 | 124 |
| Replies using the top eight | 269 | 227 | 272 | 219 |
| Starts with I | 395 | 276 | 481 | 345 |
| Distinct full replies | 338 | 331 | 323 | 382 |
| Ends with a question | 13 | 28 | 41 | 23 |

Noun keyword matches stayed at 503/600. In the separate 480-reply comparison, topic matches moved from 400 to 403, with zero repeated three-word sequences within replies in both runs. Prior-noun matches went from 72 to 75 of 96. This is a development measure of word reuse. A stronger focus bonus for IT and THEM was tuned on this test after retraining alone gave 56. General next-token hits declined from 2,911 to 2,857 of 12,182 and word hits from 1,254 to 1,180 of 9,774. To include the baseline in benchmark_deep.py, save v1.2.0 chat.bin as wake.bin beside v111.bin.

We reused the distilled deep.pt checkpoint and retrained the voice for twelve epochs using 7,776 generated pairs before duplication, alongside the local and literary mixture. Half of the earlier generated pairs were retained. New examples lead with settings, objects, questions, requests and fragments. The selected export blends 90% of that checkpoint with 10% of the distilled parent. Deep Chat also excludes consecutive punctuation after a comma. The network still sometimes mixes clauses and leans on familiar openings. For example, I NEVER KNEW appeared 55 times in the noun set.

All 600 Free Chat replies and 120 Keeper replies matched. Every original candidate prefix, the base weights, classifier and Keeper regions matched byte for byte. The bsnes checks compared 12 Deep Chat, nine continuity and 12 Free Chat replies with the host, plus separate Keeper and wake-up tests. Deep Chat averaged 65 frames on the standard prompts, previously 68.9. Physical hardware timing remains untested.

## Setting and modes

The bsnes `setting` test checks WHO IS IRIS, MORE, eight DEFINE queries and six consecutive watches without adjacent repeat targets. The `aliases` test checks DC, FC and NW. Offline Firefox also passed the identity exchange, nautical spot checks and mode shortcuts.

## Post-rescue conversation

The bsnes `post` test exercises both outcomes, safety and crew questions, the original identity reply, blocked repeat dispatches, name recall across modes and restart. The Firefox `post` test solves the displayed clues and checks the same successful path through the offline player. The new crew reply was added after the blind playtest.

## Return to Night Watch

Run `python3 test.py "$core" wake` to check the full displayed reply and VHF 16 indicator on initial entry, direct return from Deep Chat after a Keeper question, repeated Night Watch, and return through Free Chat. The Firefox test checks both return messages. The direct return line is authored game dialogue. The model weights and training data are unchanged.

## Historical v1.2.0 gated Deep Chat versus v1.1.1

No independent human preference score is claimed. The best results are often short images, and failures still include fragments and misplaced emotional responses. In a separate development sequence, WHAT COLOR IS SILENCE gave “I LIKE THE SILENCE IN MY HANDS.” The line “I KEEP A CHAIR FOR THE SOUND OF YOU.” comes directly from dream.tsv.

| Measure | v1.1.1 Deep Chat | Gated Deep Chat |
| --- | ---: | ---: |
| Matching topic word / 480 | 3 | 400 |
| Prior noun in CAN YOU SEE IT / 96 | 0 | 72 |
| Replies repeating a three-word sequence / 480 | 64 | 0 |
| Distinct full replies / 480 | 467 | 295 |
| Exact token sequence in new training pool / 480 | 3 | 34 |
| Median words per reply | 10 | 6 |
| Correct next tokens / 12,182 | 3,087 (25.3%) | 2,911 (23.9%) |
| Correct words / 9,774 | 1,439 (14.7%) | 1,254 (12.8%) |
| Mean frames for 12 prompts | 51.3 | 68.9 |

Run `python3 compare_deep.py /path/to/v1.1.1 --save` on Linux against a clean checkout. The host calls the dialogue decoder directly, bypassing game commands. It repeats 24 prompts 20 times in order. Each has a manually chosen list of related words, matched as whole words with optional plural S. The eight follow-up pairs repeat twelve times. These probes favor familiar concrete nouns and the decoder explicitly boosts selected prompt words. They measure vocabulary carryover, not comprehension or general factual accuracy. Repetition counts use literal whitespace splits. The same prompts were used during development. For exact overlap, run `python3 training_overlap.py . deep-old.txt deep-current.txt` with the training files available. Both columns use the same **new** pool and omit partial matches, paraphrases and near copies.

`benchmark_deep.py` compares neutral raw model scores from exported bytes with the true prefix supplied. It includes candidate pruning but excludes generation bonuses, sampling, cross-turn context and phrase penalties. This is the same 1,059-sentence OASST evaluation used for development. The new model is worse on this general text benchmark. We selected the more literary version after comparing multiple checkpoints. The 12-prompt bsnes Mercury Accuracy runs took 616 and 827 frames including different reply lengths. Physical cartridge timing remains untested.

### Training and inference

A 256-unit GRU teacher trained for five epochs on 92,917 rows including 67,358 short external conversations or sentence examples, 17,741 literary rows and repeated local examples. A 32-unit student trained for fourteen epochs followed by five with simulated integer weights. Distillation mixes 65% target loss and 35% softened teacher loss. Twelve additional epochs emphasize short dialogue, 24 original poetic examples and 7,020 generated training pairs before repetition. The export interpolates 90% of this final checkpoint with 10% of the earlier distilled student. Training uses floating-point gate operations. The deployed integer decoder approximates these with tables and fixed-point arithmetic.

The 463,360 learned values in the Deep Chat network comprise 8,192 prompt rows of 32, 4,096 token rows of 16, 4,096 output rows of 32 and 96 gate/candidate rows of 48. Shorter token embeddings free 64 KiB inside the old 512 KiB region. The gates, lookup tables, SA-1 code, lexical index, style prior and separate candidate directory fit there. Extra Deep Chat candidate lists fit beside the original packed lists. No external inference is used.

The prompt state decays by half on new messages. This is a fixed short-term memory rule. The GRU learns reset and update gates during generation. MORE continues the hidden state. IT and THEM can carry up to three indexed words forward. A small hashed history discourages recent word pairs, including across replies. Hash collisions can penalize unrelated pairs. A style prior favors the literary training distribution and the decoder favors ending after a sentence.

### Regression checks

The original model blocks, classifier, Keeper data and all 4,160 original candidate prefixes matched v1.1.1. Host comparisons matched all 600 Free Chat and 120 dedicated Keeper replies. The ROM matched 49 host outputs across verse, Free Chat, stance, Deep Chat and follow-ups. The topics and Keeper tests passed in bsnes. The Firefox test selects Deep chat in Quick Messages, sends a prompt, checks the Keeper and returns to Free Chat.

## Historical v1.1.1 separate decoders

Free Chat retains the stance classifier and uses only the original four-word model for generation. Deep Chat retains the recurrent model. A 256-byte table replaces division by three in the sampling loop while preserving each noise value. Both modes keep the dedicated Keeper decoder.

Run `CYCLES=100 python3 conversation_bench.py /path/to/v1.1.0` with a clean v1.1.0 checkout. Each column covers the same 100 cycles of 23 prompts.

| Measure | v1.1.0 | Current Free Chat |
| --- | ---: | ---: |
| Topical keyword checks / 1,000 | 579 | 574 |
| Exact authored replies / 2,300 | 1,303 | 977 |
| Unique replies / 2,300 | 148 | 240 |
| Unfamiliar noun retained / 400 | 374 | 389 |
| Keeper thread and switching / 600 | 581 | 585 |
| Distinct role/negation triples / 100 | 100 | 100 |

These are deterministic development probes. Exact matches undercount reuse. The repeated prompts do not measure accuracy on 2,300 independent questions. For the 12 standard prompts, bsnes Mercury Accuracy measured 1,026 frames total with v1.1.0, 664 after separating the decoders and 425 after optimizing sampling. Reply lengths vary. The Deep Chat host decoder matched v1.1.0 on all 120 replies in 40 cycles of WHO IS THE KEEPER, CAN HE HEAR YOU and IS HE DEAD. The ROM keeper test exercises the same three questions and switches back to Free Chat.

## Historical v1.1.0 recurrent build

Compared against the immediately preceding local build with v1.0.5 model bytes and the Keeper follow-up fix. For that base file the SHA-256 is `ba92e6686317756a61e94f73373bc128ae2096de73e43e2d31c18936c5a5a477`.

The teacher used a 192-unit GRU for five epochs. Ten student epochs combined 65% target loss with 35% temperature-scaled teacher loss. Quantization-aware training clips and rounds weights and history. All 87,796 external sentence candidates entered training, up from 23,254. Sequences were limited to 32 prediction steps. The 1,083 local rows include repetitions and aliases. The original vocabulary remains intact. Variable-length lists store 103,931 edges including Keeper entries. The directory, lists, new vocabulary, classifier and recurrent weights fit in the original 768 KiB transition region.

### Prediction and conversation

See the [prediction counts](README.md#how-much-does-the-neural-model-contribute). `benchmark_recurrent.py` uses the original neutral cues, correct prefixes and no sampling or stance routing. It adds the signed student dot product divided by four, rounded down. Removing the prompt component gave 3,067 hits, replacing the running history with just the current embedding gave 3,084, and using both gave 3,106. The expanded student lists admitted 6,665 word targets versus 6,363 in Free Chat. A tuning sweep reached 3,411 with expanded whole-word candidates and a much stronger student score, but free-running prose deteriorated. This set informed tuning and is not an independent final test.

Run `python3 conversation_bench.py /path/to/previous/tree --show` under Linux with GCC. Ten cycles of 23 prompts use a continuous deterministic random stream per build. These are development probes. Keyword matches are rough checks that can miss good paraphrases or reward irrelevant echoes. The last three prompts also appear in student training.

| Measure | Previous | Free Chat | Deep Chat |
| --- | ---: | ---: | ---: |
| Topical checks / 100 | 50 | 58 | 14 |
| Unfamiliar noun retained / 40 | 39 | 35 | 0 |
| Keeper thread and switching / 60 | 56 | 60 | 31 |
| Distinct answers within a role/negation triple / 10 | 2 | 10 | 9 |
| Unique replies / 230 | 86 | 79 | 196 |
| Entire reply exactly matches a dialogues.txt line / 230 | 88 | 132 | 23 |
| Repeated three-word sequence / 230 | 0 | 0 | 8 |

The exact matches undercount reuse, including substitutions. Distinct wording does not prove comprehension. None of the 30 Free Chat replies to the father triple met the narrow expected-word checks. For example, the new model asks what the player wants to remember when they miss their father, asks for a favorite memory when he misses them, and invites elaboration after a denial. It did the same with GRANDMA, absent from stance training. The four-class readout uses hashed character trigrams and a confidence margin to adjust selected cues. It cannot parse arbitrary relationships. The prompt encoder preserves local order within trigrams but sums them across the line.

On inspection the 12 standard Free Chat replies were grammatical in both builds. Deep Chat produced “THE PLANE IS THE PLANE.” for the jet question and “I AM NOT HAVE A FEW EXAMPLES…” for music. On bsnes Mercury Accuracy those 12 prompts took 574 frames total before and 1,026 now, or 47.8 versus 85.5 frames per reply including varying response lengths. Physical hardware remains untested.

The topics test includes the Keeper detour and topic changes. The first-person consciousness cue retains the old sampling distribution. A fresh 20,000-prompt AM I REAL host run produced 82 occurrences of I AM A LANGUAGE MODEL. There is no inserted reply string. The offline Firefox suite exercises typing, mouse input, Send, mode changes and memory. Use `verify.sh` to compare seven verse, twelve Free Chat, nine stance and twelve Deep Chat replies byte for byte against the host decoder.

## Keeper regression

The new topic adds 384 fitted values to the base model. The bsnes Mercury Accuracy topics test checked WHO IS THE KEEPER, MORE, IS HE DEAD and switching back to dogs. The offline Firefox player passed the Keeper and death-question checks. All seven verse and twelve general Free Chat outputs matched the host in verify.sh.

Using PROBE=1 bash check.sh with 2,000 consecutive AM I REAL lines from a fresh start produced byte-identical output for v1.0.3 and the Keeper build. Eight replies were exactly I AM A LANGUAGE MODEL. This deterministic sequence does not establish a probability across arbitrary conversations.

The follow-up regression checks the two common Keeper questions in Night Watch, the DIE wording in Free Chat, and whether IRIS keeps the referent through detours about missing or loving him. Switching to dogs clears the referent. The 2,000-line AM I REAL comparison also matched v1.0.4 byte for byte.

## Panorama

The beacon uses 64 angular steps and the boat uses 16 phases per revolution. The animation test checks the beacon during inference, cloud movement across the moon, a shooting star and the disappearance of its bright trail in bsnes Mercury Accuracy. The offline Firefox player passed the layout and audio checks.

## Generalization of the base model

The downloaded archive supplied 72,567 nonempty English messages. The preprocessing split yielded 87,796 short training sentence candidates and 5,179 held-out candidates. In-vocabulary external examples contributed 254,864 next-token targets alongside 17,450 local targets. The 3,072-token model contains 1,978,496 learned scalar values. The deployed chat bank allocation also includes the decoding graph, aliases, precombined embeddings, legacy text and unused capacity.

Of 5,179 held-out candidates, 1,059 distinct in-vocabulary sentences remained after excluding training duplicates. With the true prefix supplied, exported neural scores predicted 2,936 of 12,182 tokens correctly (24.1%). A most-frequent-next-token bigram baseline got 2,881 (23.6%). Excluding punctuation and stop symbols, the scores were 1,323 and 1,236 of 9,774 (13.5% and 12.6%). This selected subset does not establish broad conversational ability.

The exported candidate lists admitted 6,363 of 9,774 held-out word targets. The remaining 3,411 were unreachable regardless of the network scores. Replacing each prompt cue with UNKNOWN changed 3,833 predictions and yielded 2,949 correct tokens versus 2,936 with the prompt cues. Both runs used the same true prefixes. This comparison measures token prediction, not conversational relevance.

The Keeper follow-up test now covers CAN HE HEAR YOU, IS HE COMING BACK and WHERE DID HE GO after DO YOU MISS HIM. The host produced byte-identical replies to v1.0.5 across 20,000 consecutive AM I REAL prompts, including 82 exact I AM A LANGUAGE MODEL replies.

## Unseen controller prompts

The prompts below are selected and uppercased from held-out trees in [OpenAssistant OASST1](https://huggingface.co/datasets/OpenAssistant/oasst1), released under Apache 2.0. The [dataset license](OASST-LICENSE) accompanies this repository.

These are the first ten distinct held-out prompts fitting the short letter, space and question mark test pattern and absent from the external training prompts. The stock test driver typed them in sequence through controller 1 in bsnes. The answers show frequent topic misses and repetition.
**WHY DOES EARTH HAVE A MOON?** (57 frames)

> I THINK OF HOW LONG THE LIGHT TRAVELED BEFORE IT REACHED MY LENS.

**WHAT IS CONSIDERED TO BE** (67 frames)

> WHAT DO YOU ALREADY KNOW ABOUT CONSIDERED IN PARTICULAR. WHAT DO YOU THINK?

**THANK YOU FOR YOUR HELP** (63 frames)

> I LIKE HAVING COMPANY. YOU ARE WELCOME. I LIKE HAVING COMPANY.

**HOW DO I MAKE A CURRY SOUP?** (55 frames)

> I AM LISTENING TO THE WAVES AND WONDERING HOW YOUR DAY TODAY WENT.

**WHO IS KLAUS SCHWAB?** (64 frames)

> I LIVE IN A TOWER WITH A RADIO AND A VERY GOOD VIEW.

**HOW TO START FISHING?** (62 frames)

> I AM GLAD TO HAVE SOMEBODY ON THE RADIO. HOW ARE YOU?

**WHAT EQUIPMENT DO I NEED?** (81 frames)

> WHAT DO YOU ALREADY KNOW ABOUT EQUIPMENT IN PARTICULAR.

**SHOW ME THE TREND OF AI** (59 frames)

> SOMETIMES I GET THEM WRONG. WHAT MAKES A MACHINE SEEM ALIVE TO YOU?

**IS THIS ACCURPARE?** (64 frames)

> I HAVE NEVER SEEN ACCURPARE FROM MY TOWER. WHAT IS IT LIKE?

**WHAT DO YOU MEAN BY WE?** (76 frames)

> WHAT DO YOU ALREADY KNOW ABOUT MEAN IN PARTICULAR. WHAT DO YOU ALREADY KNOW ABOUT MEAN?


## Development prompts

All twelve replies matched the C reference. The elapsed frame counts measure input clearance in WRAM. These are tuning examples, not the held-out test.

**DO YOU LIKE MUSIC** (81 frames)

> MY OLD FRIEND SANG A LITTLE TUNE WHEN HE CLIMBED THE STAIRS. WHAT SONG WOULD YOU PLAY FOR ME?

**TALK ABOUT DOGS** (50 frames)

> I KNOW A DOG THAT CAN HEAR ONE PARTICULAR BOAT MILES AWAY.

**HOW DOES A JET WORK** (45 frames)

> THE PUSH IN THE OTHER DIRECTION MOVES THE PLANE FORWARD.

**WHAT IS YOUR FAVORITE BOOK** (92 frames)

> I LIKE A BOOK WITH A MAP INSIDE THE COVER. WHAT PART OF THE STORY STAYED WITH YOU?

**I LOST MY JOB** (41 frames)

> WHAT SORT OF WORK WOULD YOU WANT NEXT?

**IS THERE LIFE ON MARS** (73 frames)

> I SOMETIMES WONDER IF ANYTHING EVER LIVED ON MARS. I DO NOT KNOW OF ANY CONFIRMED LIFE THERE.

**I FEEL EMPTY** (42 frames)

> DO YOU WANT TO TELL ME ABOUT TODAY?

**WHAT DO YOU THINK OF ME** (93 frames)

> I KNOW YOU THROUGH THE THINGS YOU TELL ME. WHAT WOULD YOU LIKE ME TO REMEMBER?

**MORE** (79 frames)

> WHAT ABOUT YOU? I WOULD LIKE TO LISTEN TO YOUR SIDE OF THE STORY.

**TALK ABOUT XENON** (63 frames)

> I HAVE NEVER SEEN XENON FROM THE TOWER. WHY IS XENON ON YOUR MIND TODAY?

**DO YOU LIKE GAMES** (104 frames)

> I REALLY LIKE GAMES THAT LET ME EXPLORE AT MY OWN PACE. WHAT SORT OF GAMES DO YOU LIKE TO PLAY?

**WHY AM I LONELY** (34 frames)

> WHEN DID YOU LAST FEEL CLOSE TO SOMEONE?


## Regression tests

bsnes-mercury accuracy recognized SA-1 and passed all four rescue targets, both endings, replay, controller typing, teaching, arithmetic-related input pages and seven verse comparisons. GCC sanitizer checks passed including 17,472 dictionary entries. Offline Firefox rendered the expected keyboard, mouse, arithmetic, Free Chat and Night Watch exchanges. Physical SA-1 timing, flash cartridge compatibility and reset behavior still need console testing.

## Original animated edition

The 16 panorama frames were confirmed in bsnes-mercury accuracy. The scene advanced during neural generation. Browser tests, four rescue outcomes, world tests and the main controller suite passed. One bsnes process segfaulted during concurrent neural tests. The isolated rerun passed all seven verse and twelve Free Chat comparisons. The cause of that process crash is unresolved. Frame counts in the previous sections refer to the pre-animation build. Physical console testing remains open.

## Browser control and audio revision

Offline Playwright Firefox checked QWERTY keys, symbol switching, mouse input, rendered glyphs, insertion inside a word, clipboard paste, replacing selections, history recall, character limits, message editing during inference and the audio toggle. player_check.py checks key label fit at 360, 820 and 1280 pixels and measures the PCM supplied to Web Audio after interaction. browser_test.py exercises the message flow. The tests check digital output, not a physical speaker or SNES.

## CC0 recorded audio

The updated SA-1 ROM passed bsnes PCM checks for radio clicks, three distinct bell strikes, a sustained horn, both rescue outcomes and silence after each cue. The rescue suite covered all four targets and all 16 animation frames were present during inference. The verse comparison passed. The Free Chat comparison process crashed twice in bsnes, which had also happened before this audio revision. A direct rerun completed and all twelve replies matched the host reference. Offline Firefox passed the browser input suite and delivered the sampled clue to Web Audio. Physical SNES testing remains open.

## Batched Free Chat inference and input handling

The SA-1 scores the entire candidate list per token in one request. It gathers the nonzero hidden activations once, returns token and score pairs through I-RAM, and keeps their original order. The main CPU times out after 30 vblanks and holds the worker in reset if it stops responding.

Across the same twelve bsnes Free Chat prompts, replies matched v1.0.1 exactly. Average time from Start to clearing the console input fell from 65.9 to 47.8 frames, a 27% reduction. These timings are emulator observations. The sample covers 12 prompts and does not measure physical hardware.

Run python3 batch_test.py "$core" with the normal ROM build dependencies installed. It compiles a temporary probe, checks 496 individual scores and candidate order across 12 batches including empty and maximum-size lists, and forces a stopped worker to exercise the timeout. Run python3 test.py "$core" topics for explicit topic changes and bare follow-ups. The single-ROM bsnes test harness flushes its output and exits after all assertions pass to avoid a process shutdown crash observed after the final reply.

Offline Firefox tested a burst of four transmissions, a fifth draft retained at capacity, and recovery after an acknowledgement delayed beyond the old fixed deadline. It also tested literal slashes in messages and history, complete calculator input, normal text editing and the switch between Night Watch and Free Chat.

## Standalone license notices

The ROM includes the original-work MIT text in a previously unused bank region. A byte comparison against v1.0.2 confirmed that the only ROM changes are the notice bytes and cartridge checksum. Offline Firefox opened the full notices and transmitted a command. The bsnes topic tests and the 496-score SA-1 comparison with timeout recovery also passed.

## Earlier model comparisons

In bsnes the 12 standard prompts averaged 35.4 frames per reply, down from 85.5 with the v1.1.0 blend.

[Compare 24 pairs of Deep Chat replies](DEEP-PAIRS.md) before seeing which is which. Deep Chat now listens for breaks between words. After joint training, IRIS matched 130 of 198 pairs of reversed roles, up from 106 in Undertow. With all 4,096 tokens competing and no word-selection rules, next-token accuracy rose from 17.40% to 17.79% on a separate set of replies containing word pieces. She still loses track of the subject. The cartridge keeps its word-selection rules for play. In v1.3.2, a trained memory gate raised the follow-up score from 35 to 49 of 66 pairs with those rules disabled. Role recognition held at 130 of 198. [Results and limitations](#cadence--deep-chat-grammar-against-v137)

The writing carries much of IRIS’s voice. In an informal sample from an earlier build using prompts drawn from her own topic list, roughly **95%** of reply sentences were authored lines, synonym substitutions or templates with a noun filled in. That estimate applies to that sample alone.

On 1,059 held-out sentences the v1.1.0 Free Chat blend predicted **25.5%** of next tokens correctly. The original network scored **24.1%** and a bigram table scored **23.6%**.

| Correct predictions | v1.1.0 blend | v1.1.0 recurrent alone | Original | Bigram |
| --- | ---: | ---: | ---: | ---: |
| 12,182 tokens | 3,106 | 3,087 | 2,936 | 2,881 |
| 9,774 words only | 1,430 | 1,439 | 1,323 | 1,236 |

Each prediction starts with the correct prefix. We used this set to compare blend weights. In actual conversation the blend was slower and reused more authored lines. The recurrent decoder alone produced many new sentences, often incoherent. [Conversation results, limitations and timing](#cadence--deep-chat-grammar-against-v137)


### Cadence release comparison

In v1.3.7, the same exchange produced “I wonder what the light ever sleep?” Cadence teaches IRIS which verbs and endings fit a question. The SNES scores each candidate using the last few words and a small table learned from grammatical contrasts. The new data takes 2,594 bytes on the 4 MiB cartridge.

| Across 384 follow-ups | v1.3.7 | v1.3.8 |
| --- | ---: | ---: |
| Matches for the targeted grammar errors | 19 | 0 |
| Replies with a question mark | 28 | 43 |
| Distinct replies | 297 | 292 |

IRIS still asks incomplete questions and repeats “I wonder what the light looks like?” Topic tracking on reserved prompts slipped from 7 to 6 related replies out of 216. Factual recall held at 118/120. All 360 Keeper comparisons matched.

[Read the benchmarks](TESTS.md) · [Compare 24 exchanges blind](cadence-pairs.txt) · [Reveal the versions](cadence-key.txt)
