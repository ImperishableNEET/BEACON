# SA-1 release validation

This cartridge requires SA-1 support. The main CPU runs the game and computes hidden activations. chat.s transfers activations and output row indices through shared I-RAM and waits for the cartridge CPU to complete its multiply-accumulate loop. No host language processing runs during play. Physical hardware remains untested.

## Keeper regression

The new topic adds 384 fitted values to the base model. The bsnes Mercury Accuracy topics test checked WHO IS THE KEEPER, MORE, IS HE DEAD and switching back to dogs. The offline Firefox player passed the Keeper and death-question checks. All seven verse and twelve general Free Chat outputs matched the host in verify.sh.

Using PROBE=1 bash check.sh with 2,000 consecutive AM I REAL lines from a fresh start produced byte-identical output for v1.0.3 and the Keeper build. Eight replies were exactly I AM A LANGUAGE MODEL. This deterministic sequence does not establish a probability across arbitrary conversations.

The follow-up regression checks the two common Keeper questions in Night Watch, the DIE wording in Free Chat, and whether IRIS keeps the referent through detours about missing or loving him. Switching to dogs clears the referent. The 2,000-line AM I REAL comparison also matched v1.0.4 byte for byte.

## Panorama

The beacon uses 64 angular steps and the boat uses 16 phases per revolution. The animation test checks the beacon during inference, cloud movement across the moon, a shooting star and the disappearance of its bright trail in bsnes Mercury Accuracy. The offline Firefox player passed the layout and audio checks.

## Generalization of the base model

The downloaded archive supplied 72,567 nonempty English messages. The preprocessing split yielded 87,796 short training sentence candidates and 5,179 held-out candidates. In-vocabulary external examples contributed 254,864 next-token targets alongside 17,450 local targets. The 3,072-token model contains 1,978,496 learned scalar values. The deployed chat bank allocation also includes the decoding graph, aliases, precombined embeddings, legacy text and unused capacity.

Of 5,179 held-out candidates, 1,059 distinct in-vocabulary sentences remained after excluding training duplicates. With the true prefix supplied, exported neural scores predicted 2,936 of 12,182 tokens correctly (24.1%). A most-frequent-next-token bigram baseline got 2,881 (23.6%). Excluding punctuation and stop symbols, the scores were 1,323 and 1,236 of 9,774 (13.5% and 12.6%). This selected subset does not establish broad conversational ability.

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
