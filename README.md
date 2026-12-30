# BEACON · Night Watch

A distress call reaches the lighthouse. The boat’s name is lost in the static. IRIS remembers a light and a sound. You have one rescue cutter.

![A rotating lighthouse beam sweeps over the harbor as clouds drift past the moon and a fishing boat rocks on the water](Night-Watch.gif)

**[Download the offline player](https://github.com/ImperishableNEET/BEACON/releases/latest/download/Beacon.html)** · **[Download the SNES ROM](https://github.com/ImperishableNEET/BEACON/releases/latest/download/Beacon.sfc)** · [Latest release](https://github.com/ImperishableNEET/BEACON/releases/latest) · [Test results](TESTS.md)

BEACON is a Super Nintendo game by **ImperishableNEET** and a small museum of language AI, with designs from 1966 to 2014 running on 1990s hardware.

You can hear the difference by asking IRIS the same question on three channels. **Night Watch** follows rules and clues in the tradition of [ELIZA (1966)](https://doi.org/10.1145/365153.365168). **Free Chat** predicts the next word from a topic and the last four words, drawing on [feedforward language models (2003)](https://www.jmlr.org/papers/v3/bengio03a.html). **Deep Chat** carries a changing memory as it writes, using a [gated recurrent unit (2014)](https://aclanthology.org/D14-1179/).

Those dates mark the research behind each design. IRIS also learned through newer techniques such as distillation and quantization-aware training. The 4 MiB cartridge contains the game, language models, animated coast and recorded sounds. The SNES and the cartridge’s SA-1 chip do the work offline.

## Start playing

**In a browser**, download `Beacon.html` and open it in Firefox. Type a message or choose a quick message, then press **Enter** or click **Send**. The whole player fits in that one file.

**On a Super Nintendo**, use `Beacon.sfc` with an SA-1-capable flash cartridge, an NTSC console and a controller in port 1. An emulator with SA-1 support also works. Testing covers bsnes Mercury Accuracy and the offline Firefox player. Physical console testing is still pending.

### Your first rescue

1. Send `WHAT DID YOU SEE` and `WHAT DID YOU HEAR` to recover the two clues.
2. Send `SHOW FLEET` to compare the boats. Try `IS IT TERN` followed by `WHY` to hear which clues fit.
3. When you’re ready, send `RESCUE` followed by a space and the boat’s name. For example, `RESCUE TERN` commits the cutter to Tern. **You get one dispatch.** Both clues must be known and the command must match exactly, without punctuation.

The radio stays open after either ending. Ask about the crew or keep talking to IRIS. To start a fresh case, send `AGAIN` in Night Watch. On the controller, press **R**, then **Start**. The timing of your first transmission selects the boat in distress.

### Talk to IRIS

Use `DC` for Deep Chat, `FC` for Free Chat and `NW` for Night Watch.

Send `FREE CHAT` to open the channel. From a fresh boot, press and release **L twice**, then press **Start**. Send `NIGHT WATCH` to return to the rescue. For a single conversation topic during the watch, try `TALK ABOUT MUSIC`.

| Try | Then try |
| --- | --- |
| `DO YOU LIKE MUSIC` | `MORE` or `GO ON` |
| `TALK ABOUT DOGS` | `TALK MORE ABOUT SPACE` to change subjects |
| `WHO IS THE KEEPER` | `DO YOU MISS HIM` followed by `IS HE DEAD` |
| `WHAT DO YOU THINK OF ME` | `WHY AM I LONELY` |

Allow a second or two for a reply. The browser queues transmissions while IRIS is working. If the queue fills, the player keeps your draft and tells you when to try again.

## How much does the neural model contribute?

Choose **Deep chat** in Quick Messages and press **Send**, or type `DEEP CHAT`. IRIS writes short, often strange replies from a 4,096-unit vocabulary. Try `WHAT COLOR IS SILENCE` or `I FOUND A FLOWER` followed by `CAN YOU SEE IT`. Expect fragments, repetition and invented facts. Send `FREE CHAT` to return to the faster four-word decoder. Both run entirely on the cartridge.

[Compare 24 pairs of Deep Chat replies](DEEP-PAIRS.md) before seeing which is which. Deep Chat now listens for breaks between words. After joint training, IRIS matched 130 of 198 pairs of reversed roles, up from 106 in Undertow. With all 4,096 tokens competing and no word-selection rules, next-token accuracy rose from 17.40% to 17.79% on a separate set of replies containing word pieces. She still loses track of the subject. The cartridge keeps its word-selection rules for play. In v1.3.2, a trained memory gate raised the follow-up score from 35 to 49 of 66 pairs with those rules disabled. Role recognition held at 130 of 198. [Results and limitations](TESTS.md)

The writing carries much of IRIS’s voice. In an informal sample from an earlier build using prompts drawn from her own topic list, roughly **95%** of reply sentences were authored lines, synonym substitutions or templates with a noun filled in. That estimate applies to that sample alone.

On 1,059 held-out sentences the v1.1.0 Free Chat blend predicted **25.5%** of next tokens correctly. The original network scored **24.1%** and a bigram table scored **23.6%**.

| Correct predictions | v1.1.0 blend | v1.1.0 recurrent alone | Original | Bigram |
| --- | ---: | ---: | ---: | ---: |
| 12,182 tokens | 3,106 | 3,087 | 2,936 | 2,881 |
| 9,774 words only | 1,430 | 1,439 | 1,323 | 1,236 |

Each prediction starts with the correct prefix. We used this set to compare blend weights. In actual conversation the blend was slower and reused more authored lines. The recurrent decoder alone produced many new sentences, often incoherent. [Conversation results, limitations and timing](TESTS.md)

## Deep Chat in v1.3.5 · Hybrid

Type `DC` and tell IRIS about three different things. Ask her to remember the first one, then give her room to wander. This exchange came from the release ROM running in bsnes.

> **I FOUND A CLOCK** · I found the clock.
>
> **I SAW A FLOWER** · The fear came back.
>
> **I LOST A BOOK** · I wonder about the book.
>
> **WHAT DID I FIND** · The clock is still in the dark.
>
> **AND THEN** · I think I can almost touch the earth.
>
> **WHY** · Sometimes I am a light in the sky.
>
> **IS IT STILL THERE** · I think about the fog.

![IRIS remembers a clock after two distractions, then turns to the earth, sky and fog](Deep-Chat.gif)

IRIS keeps eight turns of memory. When she recognizes a direct question, Reverie’s retrieval system gives the remembered word a scoring bonus for one answer. For the next indirect follow-up, Afterimage’s eight-unit recurrent network draws on a compressed memory of the conversation. Its 1,216 bytes of learned weights fit alongside the word generator in the same 4 MiB cartridge.

| Deep Chat development test | v1.3.4 | v1.3.5 |
| --- | ---: | ---: |
| Direct answers naming the original object | 116/120 | 118/120 |
| Next three replies mentioning it again | 337/360 | 1/360 |
| Seven generated replies in the clock exchange | 329 frames | 450 frames |

Fewer repetitions can also mean IRIS lost the thread. On a separate set of 144 follow-ups, 41 replies included a related word, compared with 21 when we disabled the new network’s contribution. She still drifts, and some sentences fall apart. [Tests, comparisons and limitations](TESTS.md)

![IRIS answers that the clock is still in the dark](Deep-Chat.png)

![IRIS introduces herself on Night Watch](screen.png)

## Controls

![BEACON running in the offline player with a message field, QWERTY keyboard and radio presets](player-preview.png)

Each message holds **28 characters**. The cartridge supports uppercase letters, digits, spaces and printable ASCII punctuation. The browser converts lowercase letters to uppercase.

| Action | SNES controller | Browser |
| --- | --- | --- |
| Enter text | Move with the D-pad and press A | Type, paste or click the on-screen keys |
| Erase a character | B | Backspace |
| Space or question mark | X or Y | Space or `?` |
| Change keyboard page | L + R together | **123** or **ABC** |
| Cycle editable presets | L or R | Page Up or Page Down |
| Clear the draft | Select | Escape |
| Send | Start | Enter or **Send** |
| Recall sent messages | Send `HISTORY` to review exchanges | Up or Down to edit a previous message |

Press **Start** with an empty line for a hint. The browser supports cursor placement and text selection. Click or press a key to enable sound. To hear the startup radio clicks, use **Reset console** after interacting.

### More to try in Night Watch

Send each message separately, in order.

| Explore | Messages |
| --- | --- |
| Compare boats | `FINCH OR GULL` → `WHICH CLUE` → `SECOND` → `WHY` → `FIRST` |
| Test a theory | `WHAT IF BLUE` → `AND NOT HORN` → `ACTUAL SOS` |
| Check the recording | `WAS IT NOT RED` → `WHO IS LEFT` |
| Ask about the Keeper | `WHO IS THE KEEPER` → `MORE` |
| Remember a preference | `CALL ME JO` → `I LIKE THE SEA` → `BECAUSE IT IS VAST` → `REMEMBER` |
| Teach a fact | `TEACH MIRA IS MY CAT` → `WHO IS MIRA` |
| Look up a word | `WHAT IS GRAVITY` → `MORE` → `DEFINE VOLCANO` → `BACK` |
| Ask for verse | `POEM ABOUT RAIN` → `ANOTHER` → `NOW ABOUT NIGHT` |
| Do arithmetic | `17*23` or `100/3` |
| Review the radio log | `HISTORY` → `REPEAT` → `OLDER` |

Try `I MISS MY FATHER` in Free Chat, answer `HIS VOICE`, switch to `DC` and say `SOMETIMES`. Or try `I FOUND A CLOCK`, `NO IT WAS A RADIO`, then `WHAT DID I FIND` on another channel. Use `BACK TO RADIO` to quote the most recent matching statement. `WHAT DID YOU IMAGINE` recalls the beginning of the last ordinary Deep Chat reply. These are session memories. Some questions use written responses.

Use `MY NAME IS ROWAN` and `WHAT IS MY NAME` in any mode. IRIS remembers up to eight taught facts. HISTORY shows three exchanges. The three channels also share a rolling record of twelve recent statements. Teach the same subject again to correct it. `FORGET ME` clears personal details, taught facts and recent exchanges. Replay preserves personal details. Reset clears the session.

The dictionary contains 17,472 entries, mostly adapted from Princeton WordNet 3.0. Each entry uses one selected sense, sometimes shortened. The calculator handles one operation with unsigned operands of up to three digits. Products must fit in 16 bits. Division shows the remainder.

## Inside the cartridge

- **Night Watch** tracks each boat’s light and sound. Only revealed clues count against a boat. Hypothetical questions use a separate set of possibilities. [Game logic](game.c) · [Reasoning](reasoning.h)
- **Free Chat** uses the original 1,978,496-parameter four-word network and an 8,192-weight classifier for negation and who misses whom. The SA-1 scores batches of continuations from a 3,072-token vocabulary. In bsnes the 12 standard prompts averaged 35.4 frames per reply, down from 85.5 with the v1.1.0 blend. [Decoder](chat.h) · [SA-1](chat.s)
- **Deep Chat** runs a [32-unit gated recurrent network](gates.s) on the SA-1. An [eight-unit recurrent encoder](listener.s) reads up to four groups of character trigrams, preferring word boundaries. At each prediction the decoder uses gated attention over those groups. The previous reply’s final hidden state and a fading trace of earlier prompts help seed the next turn. A missing concrete noun from the prompt can enter the candidate list after a determiner. The sampler favors short lines and discourages repeated phrases. The training mix includes conversational text, literature and generated examples. Some replies reproduce training lines. See [Deep Chat measurements](TESTS.md).
- **Verse** uses a separate 163-token model. It ranks alternatives within 16 sentence frames across six themes. [Verse generator](iris.h) · [Inference](infer.s)
- **The coast** keeps moving while IRIS answers. A 64-step lighthouse sweep takes about 4.26 seconds. Two cloud layers move at different speeds. A separate fixed-seed generator varies the wind, village lights and shooting stars. Look for the first meteor about 30 seconds after boot. [Artwork](night.py) · [Animation and input](boot.s)
- **Sound** comes from CC0 recordings played by the SNES audio hardware. [Recordings and credits](audio/README.md)
- **The browser player** embeds the same ROM and a Snes9x WebAssembly core. It translates typing into controller combinations and displays the conversation above an editable keyboard. [Player source](web/player.html)

## Build and test

On Linux, install cc65 and Python 3. Run these commands from the repository root. The supplied model weights, dictionary and artwork are ready to use.

```sh
sha256sum -c SHA256SUMS
bash build.sh
python3 player.py
```

The outputs are `Beacon.sfc` and `Beacon.html`. To regenerate the artwork, install Pillow and DejaVu fonts and run `RENDER=1 bash build.sh`. Regenerating assets can change the ROM hash.

<details>
<summary>Run the emulator, host and browser tests</summary>

Install Pillow, the bsnes Mercury Accuracy libretro core, GCC with AddressSanitizer and UndefinedBehaviorSanitizer, and Playwright with Firefox. Adjust the core path for your system. `TEST_FIREFOX` can point to a Playwright Firefox executable.

```sh
core=/usr/lib/x86_64-linux-gnu/libretro/bsnes_mercury_accuracy_libretro.so
python3 test.py "$core"
python3 test.py "$core" world
python3 test.py "$core" topics
python3 test.py "$core" keeper
python3 test.py "$core" post
python3 browser_test.py post
bash cases.sh "$core"
bash check.sh
bash verify.sh "$core"
python3 animation_test.py "$core"
python3 browser_test.py
python3 player_check.py
```

The emulator tests drive controller 1 and inspect the rendered replies. `verify.sh` compares cartridge output with the host implementation. The animation and player checks regenerate the GIF and screenshots. [Detailed test results](TESTS.md)

</details>

<details>
<summary>Rebuild the dictionary or retrain the models</summary>

Run `python3 pack.py` to rebuild `world.bin` from the included `wordnet.zip` and `talk.txt`. [Original WordNet archive](https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip)

For training, use Python 3.11 and CPU PyTorch 2.5.1. `python3 train.py` replaces the verse weights in `iris.bin`. Only run `python3 fit_keeper.py` on an unpacked base before packing. This fits three 128-value cue vectors against the supplied decoder and regenerates `keeper.inc` and the topic’s transition lists. These lists tightly constrain the replies to three authored lines in `dialogues.txt`.

For full Free Chat training, download the [OpenAssistant OASST1 archive](https://huggingface.co/datasets/OpenAssistant/oasst1/resolve/main/2023-04-12_oasst_all.messages.jsonl.gz) as `corpus.gz`. Its SHA-256 is `2ff4aa8999c911ffec7972ddf70359f220b3da184b731f3649f68b1391e19341`. The archive contains uncurated material, including potentially offensive or inaccurate text.

```sh
python3 prepare.py
git show v1.0.5:chat.bin > pre-neural-chat.bin
# Use v1.1.1 as the packing base to preserve Free Chat and Keeper bytes.
git show v1.1.1:chat.bin > v111.bin
python3 train_deep.py
python3 voice.py
git show v1.2.5:chat.bin > v125.bin
python3 undertow.py
python3 fit_undertow.py
python3 fit_attention.py
python3 pack_undertow.py v125.bin undertow8.pt attention3.pt
# Start the joint run from the exact published Undertow weights.
git show 41630aa:chat.bin > undertow.bin
python3 train_joint.py
cp tide1.bin chat.bin
python3 benchmark_joint.py
python3 benchmark_deep.py
bash build.sh
python3 player.py
```

Run the commands in Bash from a Git checkout with tags. Work in a separate copy as training overwrites files. For evaluation alone, keep the supplied `chat.bin`, run `prepare.py`, extract `git show v1.0.5:chat.bin > pre-neural-chat.bin` and `git show v1.1.1:chat.bin > v111.bin`, extract `git show v1.2.5:chat.bin > v125.bin`, then run `python3 benchmark_deep.py`. For unrestricted scores, also run `git show 41630aa:chat.bin > undertow.bin` and `python3 benchmark_joint.py` with GCC available. The selected weights are the second checkpoint, counting from zero. GPU training can vary. The earlier `benchmark_recurrent.py` evaluates v1.1.1 bytes for the historical comparison.

The Deep Chat run used PyTorch 2.2.2 and CUDA offline. The trainer fetches five text files from Project Gutenberg if absent. Check `sha256sum -c literature.sha256` for edition changes. [Training sources](notices/PROVENANCE.txt) and [training-only examples](voice.py) document the inputs. The standard ROM build needs no corpus, checkpoints or GPU.

Preparation splits whole conversation trees before vocabulary selection, normalizes English turns and selects short sentences. Base training uses five passes over mixed examples and fourteen over local writing, with sampled softmax. Full training includes the Keeper fitting step. The legacy evaluate.py uses the base decoder with a neutral response mode and no sampling noise. Results can vary across environments.

After changing any assets, run `bash build.sh` and `python3 player.py` again.

</details>

## License

The original work by ImperishableNEET is available under the [MIT License](LICENSE). Third-party components retain their own terms. The bundled Snes9x browser player is for personal, noncommercial use. [Snes9x license](web/vendor/LICENSE) · [WordNet license](WORDNET-LICENSE.txt) · [OpenAssistant license](OASST-LICENSE) · [Full notices](Beacon-NOTICES.txt) · [Component sources](notices/PROVENANCE.txt)
