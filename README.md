# Beacon · Night Watch

An original Super Nintendo lighthouse rescue game by **ImperishableNEET**. Talk to IRIS, match the distress signals, and send the cutter. The 4 MiB cartridge uses the SA-1 coprocessor for neural inference. No network connection is required.

[Download the offline browser player](https://github.com/ImperishableNEET/BEACON/releases/latest/download/Beacon.html) · [Download the ROM](https://github.com/ImperishableNEET/BEACON/releases/latest/download/Beacon.sfc) · [Test results](TESTS.md)

**How much does the network contribute?** Given the correct preceding words, IRIS predicted **24.1%** of held-out tokens correctly versus **23.6%** for a bigram table that always chose the most frequent continuation of the previous token. That amounts to 55 extra correct predictions in 12,182 attempts. Counting words only, the scores were 13.5% and 12.6%. The [base-model evaluation](TESTS.md) covers 1,059 distinct in-vocabulary sentences and measures next-token prediction. It cannot tell us whether a reply makes sense.

The writing carries much of the conversation. In an informal sample using prompts drawn from IRIS's own topics, roughly 95% of reply sentences matched an authored line, a synonym substitution or a template with a noun filled in. That estimate applies to that sample alone.

![BEACON browser player with QWERTY keyboard](player-preview.png)

## SA-1 Free Chat edition

Open Beacon.html offline in Firefox. Click Free chat and Send, or type FREE CHAT and press Enter. On a controller, press L three times from boot and Start. Send NIGHT WATCH to return to the rescue. TALK ABOUT followed by a topic also invokes the new decoder from Night Watch. Try DO YOU LIKE MUSIC, I LOST MY JOB, WHAT DO YOU THINK OF ME, MORE and TALK ABOUT XENON. Allow a second or two after sending. The browser queues input while the cartridge is working.

The send button reports a full queue and keeps the current draft available for later. Say MORE or GO ON to follow the last topic. Include a new subject, as in TALK MORE ABOUT SPACE, to switch topics.

In Free Chat ordinary messages go through a quantized feedforward neural language model. HISTORY, REPEAT, OLDER, FORGET ME and channel changes remain commands. The rescue game, taught facts, calculator, dictionary and separate verse generator are available in Night Watch. No host inference runs during play.

### Inside the chat model

* learn_chat.py trains a four-word neural language model with 128 hidden units. The base model learns 1,978,496 scalar parameters, including topic and response-mode embeddings. A hand-coded parser maps 407 aliases to 95 cues, recognizes a few phrases and selects a response mode. It can copy a word from the message into a predicted placeholder. Follow-ups carry a cue, not the entire transcript.
* The exporter combines the mode and topic embeddings and quantizes the weights. chat.s adds five vectors, clips the activations and computes sparse dot products with the SNES hardware multiplier. chat.h scores allowed next tokens, including punctuation and end of sequence. The 3,072-token vocabulary includes control tokens. A learned bigram adjacency list excludes transitions absent from training. Some turns run a second decoding pass for a follow-up question.
* The training material is small. The model can reproduce entire examples, mix up subjects or answer a different question. A generated reply is not a reliable factual source. See TESTS.md for exact matches and timing. In Night Watch use DEFINE for explicit dictionary queries.
* The normal build uses the supplied chat.bin and chat_ids.h. After the corpus preparation below, optional retraining with python learn_chat.py uses Python and PyTorch (tested with 2.5.1 CPU), dialogues.txt, variants.txt and talk.txt. The same script packs legacy Night Watch follow-ups from stories.txt in unused space. training-lines.txt records training responses for overlap checks. Do not expect identical retraining across environments.


## 4 MiB edition

IRIS now has an indexed vocabulary of 17,472 entries, mostly adapted from Princeton WordNet 3.0. Definitions use a single selected sense, sometimes shortened. Some words and names have multiple meanings or outdated descriptions. Try a specific noun or a short noun phrase. The dictionary is broad, while actual conversation, explanations and reasoning remain limited. There is no web access or cross-reset learning.

* WHAT IS GRAVITY, then MORE. Try TELL ME ABOUT SPACE and BACK.
* DEFINE VOLCANO, then MORE to follow a related term when available.
* TEACH MIRA IS MY CAT, then WHO IS MIRA. Teach the same subject again to correct it. Up to eight facts survive until reset or FORGET ME.
* I WANT TO FLY, then BECAUSE I LOVE BIRDS, then WHAT IS MY GOAL.
* 17*23 or 100/3. One unsigned integer operation per message, up to three digits per operand. Products must fit in 16 bits. Division shows the remainder.

Use L and R together on a controller or 123 and ABC in the browser to switch pages. Input covers the 69 printable ASCII characters left after excluding lowercase. Browser lowercase folds to uppercase. For direct entry the browser also uses Up or Down to select a symbol page. One message fits 28 characters. The rescue command still requires an exact match after uppercase conversion.

The first bank contains executable code and the header. The second holds the neural model and art. The next 35 banks each contain 256 hash buckets. The last 91 banks (2,912 KiB) hold the chat model, decoding tables and legacy follow-ups. world.h compares complete keys to resolve collisions. boot.s reads using 24-bit addresses. build.sh combines these assets into the final ROM after linking. Use python3 pack.py to rebuild world.bin from wordnet.zip and talk.txt. The original archive is from https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip and the license is in WORDNET-LICENSE.txt and embedded in the ROM. No download is required.


## Play offline

Open Beacon.html in Firefox. No server or installation is needed. Click in the message field to place the cursor. You can type, select, paste or tap the QWERTY keys. The counter shows the 28-character limit. Longer pastes and unsupported characters are rejected. Enter or Send transmits. Escape clears the draft. Up and Down recall your own sent messages. Page Up and Page Down cycle presets. Quick messages fill the draft for editing. Reset clears the session.

The browser shows the conversation area and replaces the cartridge's alphabet grid with an editable field. It sends standard controller combinations to the same ROM. No browser code writes game memory or generates IRIS's answers. The standalone cartridge retains its original controller keyboard.

Browser sound starts after a click or keystroke. The Sound button mutes or restores the game's audio. The startup radio clicks can pass before audio is enabled. Use Reset console after interacting to hear it. Try WHAT DID YOU HEAR for bell or horn sounds.

The standalone page embeds the same cartridge, the SnesBase wrapper and the existing Snes9x WebAssembly core. The page only displays frames and sends controller input. Direct character entry uses Select + L plus the five bits B, Y, A, X and R in ascending order. The regular D-pad and button controls work unchanged. The emulator is for personal, noncommercial use. See web/vendor/LICENSE.

## Night Watch verse model

Ask POEM ABOUT RAIN, ANOTHER, NOW ABOUT NIGHT or DESCRIBE THE SEA. Try CHEER ME UP or WHAT DO YOU THINK ABOUT LOVE. For a personal callback, send I LIKE RAIN and then WRITE ABOUT MY FAVORITE.

IRIS generates short reflective replies with a 163-token vocabulary including a reserved entry. Six topic cues and 16 sentence frames constrain generation. A pseudorandom choice selects the frame. Fixed words come from that frame. At variable positions the model ranks six alternatives based on preceding words, with a small randomized adjustment. Repetition and unexpected imagery are possible. Case facts, rescue orders and most other dialogue remain rule-driven.

train.py builds 2,304 synthetic training examples and learns two matrices of 163 by 32 values. The recurrence uses a fixed seven-eighths decay. infer.s runs the quantized update and dot products using stock SNES multiplication registers. iris.h handles topic selection, theme reinforcement and sampling. Bank 01 holds both matrices, strings and grammar. No model files are needed outside the ROM.


Copy Beacon.sfc to an SA-1 compatible flash cartridge and boot it on an NTSC Super Nintendo with a controller in port 1. A compatible SNES emulator works too. This is a headerless 4 MiB SA-1 image without persistent saves. The SPC700 plays [CC0 recordings](audio/README.md) for radio transmissions, clues and rescue outcomes.

A radio call has lost its boat name. Ask IRIS what she saw and heard. Compare the two signals with the fleet log. Send the one available cutter by transmitting RESCUE followed by a space and the boat name. The first transmission's timing selects the boat. After either ending use R and Start to replay.

| Button | Action |
| --- | --- |
| D-pad | Move on the keyboard |
| A / B | Type / erase one character |
| X / Y | Space / question mark |
| Select | Clear input |
| L / R | Cycle through editable presets |
| Start | Transmit, or request a hint on an empty line |

Try CALL ME SAM, I LIKE RAIN, WHAT DO YOU DREAM ABOUT, WHO ARE YOU, WHY, IS IT TERN, SHOW FLEET, or HELP. Input is limited to 28 characters. Use the exact rescue command without punctuation to commit. Names and preferences last until reset.

## On the radio

Press L once from the opening screen and Start for CHAT. R cycles through 28 editable messages. The first twelve retain their original order. Start on a blank line gives a hint.

| Try these in order | What happens |
| --- | --- |
| IS IT TERN → WHY → ITS SOUND | IRIS checks the boat against the evidence and shows dashes for unknown clues. |
| FINCH OR GULL → WHICH CLUE → SECOND → WHY → FIRST | Compare boats in the order you named them. THE OTHER switches between them. |
| WHAT IF BLUE → AND NOT HORN → AND RED → ACTUAL SOS | Narrow a hypothetical set to Tern, then an impossible combination, then return to real evidence. |
| WAS IT NOT RED → WHO IS LEFT | Check a claim against the recording and see the remaining candidates. Checking reveals the relevant clue. |
| CALL ME JO → I LIKE THE SEA → BECAUSE IT IS VAST → REMEMBER | Store a name, preference and reason. I DON'T LIKE THE SEA withdraws the preference. |
| MUSIC → MORE → GO ON → STORM → BACK | Explore a thread and return to an earlier topic. |
| LIGTH → YES | Confirm a proposed spelling. Only selected single words qualify. |
| HISTORY → REPEAT → OLDER | Review up to three recent questions and replies. Only the dialogue area rewinds. The SOS status remains live. |

FORGET ME clears the personal details and recent exchanges. Replay clears the case and exchanges, preserving personal details. Reset clears everything.

## How IRIS works

The main CPU handles the game and hidden activations. The SA-1 worker computes every Free Chat candidate dot product in shared I-RAM. game.c indexes words, scores topics and routes requests. reasoning.h uses two bits per boat and a four-bit set of possibilities. Only revealed bits count against a boat. A separate set handles hypothetical filtering. memory.h manages personal details, history.h stores three rendered exchanges, dialogue.h supplies deeper follow-ups and repair.h checks bounded spelling edits. The program combines authored language and computed answers. Free Chat uses the separate chat decoder described above.

Prefer one request per transmission. Mixed AND/OR, nested negatives, ambiguous pronouns and unfamiliar phrases can be misread. Names allow 12 characters, likes and dislikes 15 each, reasons 19. Spelling suggestions never execute orders. The only dispatch path requires both clues and an exact unpunctuated RESCUE command with one valid name.

## Build and verify on Linux

Install cc65 and Python 3. The included tile and palette files are used by default. Optional art regeneration with RENDER=1 bash build.sh requires Pillow and DejaVu fonts and can change the ROM hash. The emulator test additionally needs Pillow and bsnes-mercury accuracy. The host checks use GCC with AddressSanitizer and UndefinedBehaviorSanitizer.

    sha256sum -c SHA256SUMS
    bash build.sh
    sha256sum Beacon.sfc
    core=/usr/lib/x86_64-linux-gnu/libretro/bsnes_mercury_accuracy_libretro.so
    python3 test.py "$core"
    python3 test.py "$core" world
    bash cases.sh "$core"
    bash check.sh

cases.sh runs eight independent emulator processes. test.py observes WRAM and drives controller 1. check.sh builds an instrumented host copy with a mock tilemap for extra coverage. None of these tools runs on the cartridge.

## Additional development tests

    bash verify.sh "$core"
    SAMPLES=1 bash check.sh | python3 diversity.py
    python3 player.py
    python3 browser_test.py

The browser test uses Pillow and Playwright Firefox. TEST_FIREFOX can point to an installed Playwright Firefox executable. player.py bundles the page locally. Use the included iris.bin for reproducible builds. Optional retraining with python3 train.py requires PyTorch (tested on CPU with 2.5.1) and replaces iris.bin. Rebuild the ROM and HTML afterward.

## The Keeper

Try WHO IS THE KEEPER, MORE and IS HE DEAD in Free Chat. Night Watch says he retired in May and still calls on Sundays.

## SA-1 training and evaluation

The last row of dialogues.txt supplies three authored Keeper lines for introduction, memory and questions about his fate. Running `python fit_keeper.py` on the supplied model retrains only three 128-value cue vectors and regenerates keeper.inc and the Keeper transition lists in chat.bin. The lists occupy the upper half of block 89 within chat.bin. They tightly constrain the decoder to those lines. The base vocabulary, weights and candidate order remain frozen. Rebuild the ROM and player afterward. Full training with learn_chat.py runs this step automatically. evaluate.py measures the base decoder without the Keeper extension.

Use Python 3.11 with CPU PyTorch 2.5.1. The provided weight files are sufficient for a normal build. For optional retraining, download the original uncurated OASST1 archive from https://huggingface.co/datasets/OpenAssistant/oasst1/resolve/main/2023-04-12_oasst_all.messages.jsonl.gz as corpus.gz (SHA256 2ff4aa8999c911ffec7972ddf70359f220b3da184b731f3649f68b1391e19341). OpenAssistant contributors, Apache 2.0, see OASST-LICENSE. The training transformation extracts English turns, normalizes case and punctuation, selects short sentences and restricts vocabulary. There is no added topic or profanity filter. The source can contain offensive or inaccurate text. The raw corpus and derived training lines are omitted from the distribution.

    python prepare.py
    python learn_chat.py
    python evaluate.py
    bash build.sh
    python player.py
    bash verify.sh "$core"
    python test.py "$core" unseen

prepare.py separates whole conversation trees using SHA256 before vocabulary selection. Training uses five passes over mixed examples then fourteen passes on the local voice examples. Registration of the topic vocabulary is still manual. The model sees one topic and one mode per training response, not a full transcript. Training loss uses sampled softmax. evaluate.py checks exported integer scores on eligible held-out text with the correct previous four tokens given at each step. It uses a full-prompt topic extraction approximation and neutral mode, with no decoding noise. It is not a measure of answer relevance.

## Animated night watch

night.py projects a rotating cone of light over the coast. One revolution takes about 4.26 seconds on NTSC hardware. The vertical blank handler updates 384 bytes of lantern tiles every four video frames and 512 bytes of water and boat tiles every sixteen. sea.bin occupies 32 KiB at ROM offset 0x3E8000. coast.bin supplies 1,152 static bytes in bank 1 and coast.inc maps tiles to the screen. Two full-width cloud layers scroll across the sky at different speeds. clouds.bin uses 2,064 bytes of spare cue space and meteor.bin uses 1,536 bytes of bank 1 padding. A dedicated fixed-seed 16-bit pseudorandom generator varies the scenery independently of chat. Every 7.5 to 16 seconds, one village window and its reflection change. The two cloud layers accumulate fractional pixel offsets as the wind varies. The first shooting star appears around 30 seconds after boot, with subsequent gaps of about 43 to 112 seconds. Resetting the cartridge restarts the sequence. Animation continues during inference. Controller polling and tilemap uploads share the same interrupt. No browser rendering code supplies the scenery. Run python3 animation_test.py "$core" to capture Night-Watch.gif and check animation. The supplied assets are sufficient to rebuild the ROM.

## License

The original work by ImperishableNEET in this repository is available under the [MIT License](LICENSE). Third-party components and data retain their own licenses. See the notices for [Snes9x](web/vendor/LICENSE), [WordNet](WORDNET-LICENSE.txt) and [OpenAssistant](OASST-LICENSE). The bundled Snes9x browser player is for personal, noncommercial use. See [Beacon-NOTICES.txt](Beacon-NOTICES.txt) for the full release notices and [the provenance notes](notices/PROVENANCE.txt) for component sources. The publisher declares MIT for the wasm-gaming adapter in its v0.3.1 package manifest.
