"""Generate the voice-over in several natural (neural) voices and pack them
into voices.js for the studio page.

    py make_voices.py            # generate missing clips + pack
    py make_voices.py --force    # regenerate everything
    py make_voices.py --pack     # only re-pack (after dropping in your own clips)

Your own recordings: put them in voices/Custom/<line key>.mp3 (or .wav) and
run --pack; "Custom" then shows up as a choice for that role.

Needs:  py -m pip install edge-tts   (uses Microsoft's online neural voices)
"""
import asyncio, base64, json, sys
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "voices"

# name shown in the picker -> (edge voice id, short description)
VOICES = {
    "her": {
        "Ava":      ("en-US-AvaMultilingualNeural",   "warm, expressive (most natural)"),
        "Emma":     ("en-US-EmmaMultilingualNeural",  "bright, chatty"),
        "Jenny":    ("en-US-JennyNeural",             "soft, friendly"),
        "Michelle": ("en-US-MichelleNeural",          "calm, sweet"),
        "Ana":      ("en-US-AnaNeural",               "cartoony, cute"),
    },
    "him": {
        "Andrew":   ("en-US-AndrewMultilingualNeural", "warm, natural (most natural)"),
        "Brian":    ("en-US-BrianMultilingualNeural",  "casual, laid-back"),
        "Guy":      ("en-US-GuyNeural",                "punchy, expressive"),
        "Roger":    ("en-US-RogerNeural",              "lively, older"),
        "Eric":     ("en-US-EricNeural",               "dry, deadpan"),
    },
    "narr": {
        "Christopher": ("en-US-ChristopherNeural", "deep movie-trailer"),
        "Steffan":     ("en-US-SteffanNeural",     "smooth documentary"),
        "Aria":        ("en-US-AriaNeural",        "female storyteller"),
    },
}

# line key -> (role, text, rate, pitch). Punctuation, ellipses and little words
# ("mm", "oh", "wait") shape the delivery so it sounds like real people talking.
LINES = {
    "e1_her_5min":      ("her",  "Babe! Give me five minutes, I'm almost ready!",   "-2%",  "+2Hz"),
    "e1_him_sure":      ("him",  "...Sure. Five minutes.",                          "-16%", "-4Hz"),
    "e1_narr_later":    ("narr", "Five minutes later...",                           "-20%", "-4Hz"),
    "e1_her_ready":     ("her",  "Okay! I'm ready. How do I look?",                 "-4%",  "+4Hz"),
    "e1_him_year":      ("him",  "...What year is it?",                             "-20%", "-6Hz"),
    "e1_her_ten":       ("her",  "Oh, stop it. It was, like, ten minutes.",         "-6%",  "+2Hz"),
    "e2_him_fries":     ("him",  "Hey, I'm getting fries. You want some?",          "-6%",  "+0Hz"),
    "e2_her_nothungry": ("her",  "Mm, no thanks. I'm not hungry.",                  "-10%", "+0Hz"),
    "e2_him_sure":      ("him",  "You sure?",                                       "-8%",  "+0Hz"),
    "e2_her_good":      ("her",  "Yeah. I'm good.",                                 "-10%", "+0Hz"),
    "e2_him_babe":      ("him",  "...Babe?",                                        "-18%", "-4Hz"),
    "e2_her_cold":      ("her",  "Oh, these are kinda cold, by the way.",           "-8%",  "+0Hz"),
    "e2_him_wow":       ("him",  "Wow.",                                            "-28%", "-8Hz"),
    "e3_her_notcold":   ("her",  "Mmm, goodnight... I'm not even cold, by the way.", "-14%", "-2Hz"),
    "e3_him_night":     ("him",  "Night, babe.",                                    "-10%", "+0Hz"),
    "e3_narr_3am":      ("narr", "Her... at 3 A.M.",                                "-18%", "-4Hz"),
    "e3_him_legs":      ("him",  "Babe... babe. I can't feel my legs.",             "-14%", "-4Hz"),
    "e3_her_warm":      ("her",  "Mmm... you're so warm...",                        "-22%", "-4Hz"),
    "e3_her_steal":     ("her",  "Wait... did you steal the blanket again?",        "-8%",  "+2Hz"),
    "e3_him_yes":       ("him",  "...Yes. Yes, I did.",                             "-22%", "-8Hz"),
    "e4_narr_rooms":    ("narr", "Me... three rooms away.",                         "-16%", "-4Hz"),
    "e4_him_hungry":    ("him",  "Man... I'm so hungry.",                           "-20%", "-6Hz"),
    "e4_her_ate":       ("her",  "You just ate.",                                   "-8%",  "+0Hz"),
    "e4_him_what":      ("him",  "...I didn't even say anything.",                  "-12%", "-4Hz"),
    "e4_her_fridge":    ("her",  "And close the fridge, babe.",                     "-6%",  "+0Hz"),
    "e4_him_how":       ("him",  "...How?",                                         "-20%", "-6Hz"),
    "e5_her_dishes":    ("her",  "Babe, you said you'd do the dishes.",             "-6%",  "+2Hz"),
    "e5_him_never":     ("him",  "Babe. I never said that.",                        "-8%",  "+0Hz"),
    "e5_her_really":    ("her",  "Oh, really?",                                     "-14%", "+0Hz"),
    "e5_her_date":      ("her",  "March fourth, twenty-nineteen. Six forty-two P.M.", "-10%", "+0Hz"),
    "e5_him_tomorrow":  ("him",  "Yeah, babe, I'll do them tomorrow.",              "-4%",  "+4Hz"),
    "e5_him_sponge":    ("him",  "...Where's the sponge?",                          "-18%", "-6Hz"),
    "e6_him_bandaid":   ("him",  "Ow! ...Babe, do you have a band-aid?",            "-6%",  "+0Hz"),
    "e6_her_sec":       ("her",  "Mm, one sec.",                                    "-10%", "+0Hz"),
    "e6_her_here":      ("her",  "Here you go!",                                    "-4%",  "+3Hz"),
    "e6_him_big":       ("him",  "...Babe, how big is that bag?",                   "-14%", "-4Hz"),
    "e6_her_normal":    ("her",  "It's a normal bag.",                              "-8%",  "+0Hz"),
    "e7_her_looking":   ("her",  "We're just looking, babe. Ten minutes, tops.",    "-4%",  "+2Hz"),
    "e7_him_ok":        ("him",  "...Okay. Just looking.",                          "-14%", "-4Hz"),
    "e7_narr_later":    ("narr", "Ten minutes later...",                            "-20%", "-4Hz"),
    "e7_her_nothing":   ("her",  "See? I didn't even buy anything.",                "-6%",  "+2Hz"),
    "e7_him_see":       ("him",  "...Babe. I can't see anything.",                  "-14%", "-6Hz"),
    "e7_her_onemore":   ("her",  "Ooh! One more store.",                            "-2%",  "+4Hz"),
    "e8_her_feet":      ("her",  "Babe... can I put my feet on you?",               "-12%", "+0Hz"),
    "e8_him_sure":      ("him",  "Yeah, of course.",                                "-8%",  "+0Hz"),
    "e8_him_penguins":  ("him",  "...Babe. Why are there penguins?",                "-14%", "-4Hz"),
    "e8_her_shh":       ("her",  "Shh. They're cold too.",                          "-14%", "-2Hz"),
    "e8_him_ofcourse":  ("him",  "...Of course, babe.",                             "-22%", "-6Hz"),
    "e9_her_onemore":   ("her",  "Okay, one more episode. Then bed.",               "-6%",  "+0Hz"),
    "e9_him_fine":      ("him",  "...Fine. One more.",                              "-14%", "-4Hz"),
    "e9_narr_later":    ("narr", "One more episode later...",                       "-20%", "-4Hz"),
    "e9_narr_still":    ("narr", "Are you still watching?",                         "-8%",  "+0Hz"),
    "e9_her_last":      ("her",  "...Okay. Last one.",                              "-16%", "-4Hz"),
    "e9_him_skeletons": ("him",  "...Babe. We're skeletons.",                       "-18%", "-6Hz"),
    "e10_him_mad":      ("him",  "Babe... are you mad?",                            "-10%", "-2Hz"),
    "e10_her_fine":     ("her",  "No. I'm fine.",                                   "-14%", "-4Hz"),
    "e10_narr_fine":    ("narr", "Her... being fine.",                              "-18%", "-4Hz"),
    "e10_him_sure":     ("him",  "...Are you sure?",                                "-14%", "-4Hz"),
    "e10_her_FINE":     ("her",  "I said... I'm FINE!",                             "-4%",  "+6Hz"),
    "e10_him_talk":     ("him",  "...Great talk, babe.",                            "-22%", "-8Hz"),
    "e11_her_back":     ("her",  "Okay, back up. You're good, keep going!",         "-4%",  "+2Hz"),
    "e11_him_close":    ("him",  "...You sure? I feel like I'm close.",             "-10%", "-2Hz"),
    "e11_her_fine":     ("her",  "You're fine! Keep going, keep going!",            "-2%",  "+3Hz"),
    "e11_her_more":     ("her",  "Keep going... keep going...",                     "-10%", "+0Hz"),
    "e11_her_left":     ("her",  "Okay... maybe a little to the left.",             "-10%", "+0Hz"),
    "e11_him_space":    ("him",  "...Babe. We're in space.",                        "-18%", "-6Hz"),
    "e12_him_burger":   ("him",  "Finally. The biggest burger in town.",            "-8%",  "+0Hz"),
    "e12_her_bite":     ("her",  "Ooh. Can I have one bite?",                       "-6%",  "+3Hz"),
    "e12_him_one":      ("him",  "...Fine. One bite.",                              "-14%", "-4Hz"),
    "e12_her_small":    ("her",  "Wow. It's so small.",                             "-8%",  "+0Hz"),
    "e12_him_whole":    ("him",  "...That was the whole burger.",                   "-18%", "-6Hz"),
    "e12_her_fry":      ("her",  "Mm. Can I have a fry?",                           "-6%",  "+3Hz"),
}


async def make_clip(sem, voice_id, text, rate, pitch, path, force):
    if path.exists() and path.stat().st_size > 1500 and not force:
        return
    import edge_tts
    async with sem:
        for attempt in range(8):
            try:
                tmp = path.with_suffix(".part")
                await edge_tts.Communicate(text, voice_id, rate=rate, pitch=pitch).save(str(tmp))
                tmp.replace(path)
                print("made", path.relative_to(HERE))
                return
            except Exception as err:  # network hiccup: retry
                print("retry", path.name, err)
                await asyncio.sleep(2 + attempt)
        raise RuntimeError(f"could not make {path}")


async def generate(force):
    sem = asyncio.Semaphore(6)
    jobs = []
    for key, (role, text, rate, pitch) in LINES.items():
        for name, (vid, _) in VOICES[role].items():
            d = OUT / name
            d.mkdir(parents=True, exist_ok=True)
            jobs.append(make_clip(sem, vid, text, rate, pitch, d / f"{key}.mp3", force))
    await asyncio.gather(*jobs)


def pack():
    clips, lst = {}, {r: [] for r in VOICES}
    roles_of = {k: v[0] for k, v in LINES.items()}
    for d in sorted(p for p in OUT.iterdir() if p.is_dir()):
        for f in sorted(d.iterdir()):
            if f.suffix.lower() not in (".mp3", ".wav") or f.stem not in LINES:
                continue
            mime = "audio/mpeg" if f.suffix.lower() == ".mp3" else "audio/wav"
            clips[f"{d.name}/{f.stem}"] = f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode()
            role = roles_of[f.stem]
            if d.name not in [v["name"] for v in lst[role]]:
                desc = VOICES[role].get(d.name, ("", "your recording"))[1]
                lst[role].append({"name": d.name, "desc": desc})
    js = "window.VOICE_LIST=" + json.dumps(lst) + ";\nwindow.VOICES=" + json.dumps(clips) + ";\n"
    (HERE / "voices.js").write_text(js, encoding="utf-8")
    print(f"packed {len(clips)} clips into voices.js ({len(js)/1e6:.1f} MB)")


if __name__ == "__main__":
    if "--pack" not in sys.argv:
        asyncio.run(generate("--force" in sys.argv))
    pack()
