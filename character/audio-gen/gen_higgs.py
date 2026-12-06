"""Render game sounds with ByteDance Seed Audio 1.5 on Ark (ark.dewaweb.com, env var ARK_API_KEY, also read from the
Windows user environment). Saves higgs/<name>.wav. (Seed Audio 1.0 on Ark is listed as TTS and fails; the Higgsfield
CLI, `higgsfield generate create seed_audio`, made moo, screech, snap, rawr and roar.)

    python gen_higgs.py moo honk      # only these
    python gen_higgs.py boss          # a group: boss, monster or amb

Copy a chosen clip to raw/<name>.wav, then run pack_sfx.py.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SFX = "Sound effect only, no voice, no speech, no music: "
DRY = " About 2 seconds, close up, dry, fading out at the end."
AMB = "Ambient background sound only, no voice, no speech, no music: "
MUS = "Instrumental video game background music only, no voice, no vocals, no sound effects: "
MLOOP = " A seamless 30 second loop at a steady tempo, ending the way it began."
LOOP = " A calm, steady 20 second loop with no sudden sounds."
GROUPS = {
    "boss": {  # boss calls (LEVELS[n].boss.call)
        "moo":     SFX + "a big water buffalo gives one long deep angry moo." + DRY,
        "honk":    SFX + "an angry goose honks loudly twice and hisses." + DRY,
        "screech": SFX + "an angry river otter gives a sharp high screech and chatter." + DRY,
        "growl":   SFX + "a sun bear growls deep and loud, angry." + DRY,
        "hiss":    SFX + "a giant spider hisses and clicks its fangs, creepy." + DRY,
        "lizard":  SFX + "a big monitor lizard hisses loudly with a forked-tongue flick." + DRY,
        "caw":     SFX + "a big black crow caws loudly three times, harsh." + DRY,
"gurgle":  SFX + "a giant angry octopus gives a wet bubbling gurgle and a slimy tentacle slap." + DRY,
"beat":    SFX + "a huge silverback gorilla beats its chest fast with its fists, then roars loudly." + DRY,
"buzz":    SFX + "a giant angry queen bee buzzes loudly and menacingly, a deep swelling buzz." + DRY,
    },
    "monster": {  # small monsters, played when one is knocked out (named after the monster's atlas)
        "frog":       SFX + "a small frog gives one short surprised croak.",
"snake":      SFX + "a small snake gives one short sharp hiss.",
        "duckling":   SFX + "a duckling gives one short squeaky quack.",
        "crab":       SFX + "a small crab clicks its claws and makes a tiny bubbly squeak.",
        "monkey":     SFX + "a small monkey gives one short shriek.",
        "mudskipper": SFX + "a small fish flops on wet mud with a tiny squelch.",
        "bat":        SFX + "a small bat gives one high squeak with a wing flutter.",
        "hornet":     SFX + "a hornet buzzes angrily then stops suddenly.",
        "squirrel":   SFX + "a squirrel gives one short chattering squeak.",
        "rat":        SFX + "a rat gives one short sharp squeak.",
        "straycat":   SFX + "a stray cat gives one short angry yowl.",
    },
    "amb": {  # level ambience loops, one per level, under the music
        "amb1":  AMB + "rice paddy fields in Malaysia by day, crickets, frogs, light breeze, distant birds." + LOOP,
        "amb2":  AMB + "a quiet Malay village (kampung) by day, chickens, birds, leaves rustling." + LOOP,
        "amb3":  AMB + "a tropical beach, gentle waves, seagulls far away, soft wind." + LOOP,
        "amb4":  AMB + "a tropical rainforest, insects buzzing, exotic birds, distant hornbill calls." + LOOP,
        "amb5":  AMB + "a calm mangrove forest by the river, gentle water lapping on roots, insects, birds." + LOOP,
        "amb6":  AMB + "inside a deep cave, water drips echoing, low wind hum." + LOOP,
        "amb7":  AMB + "a jungle waterfall, steady rushing water, birds." + LOOP,
        "amb8":  AMB + "a rubber plantation in the afternoon, cicadas, wind in tall trees." + LOOP,
        "amb9":  AMB + "a busy Malaysian night market far away, crowd murmur, sizzling food stalls." + LOOP,
        "amb10": AMB + "an old town street at night, distant traffic, a dog barking far away, light wind." + LOOP,
    },
    "mus": {  # level music loops, one per level, instead of the chiptune
        "mus1":  MUS + "cheerful and bright, bamboo flute, light hand drums and plucked strings, a sunny morning in the rice fields." + MLOOP,
        "mus2":  MUS + "warm and friendly Malay village folk, acoustic guitar, small gongs and hand drums, relaxed but upbeat." + MLOOP,
        "mus3":  MUS + "breezy tropical beach, ukulele, steel drum and soft percussion, happy and relaxed." + MLOOP,
        "mus4":  MUS + "mysterious rainforest, tribal drums, sape lute and wooden flute, adventurous." + MLOOP,
        "mus5":  MUS + "slow and watery mangrove river, marimba and soft bass, calm with a hint of danger." + MLOOP,
        "mus6":  MUS + "dark echoing cave, low drones, sparse plucked notes and deep drums, tense." + MLOOP,
        "mus7":  MUS + "epic mountain waterfall adventure, driving drums, strings and brass, heroic and fast." + MLOOP,
        "mus8":  MUS + "warm golden afternoon on a plantation, slide guitar and light drums, mellow with a steady groove." + MLOOP,
        "mus9":  MUS + "lively Malaysian night market, funky bass, kompang drums and bright synth, busy and fun." + MLOOP,
        "mus10": MUS + "moody old town street at night, upright bass, brushed drums and muted trumpet, tense and cool, the final level." + MLOOP,
    },
}
CLIPS = {n: p for g in GROUPS.values() for n, p in g.items()}
OUT = Path(__file__).resolve().parent / "higgs"


ARK = "https://ark.dewaweb.com/v1/audio/generations"


def ark_key():
    key = os.environ.get("ARK_API_KEY")
    if not key and sys.platform == "win32":  # set with [Environment]::SetEnvironmentVariable(..., "User")
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            key = winreg.QueryValueEx(k, "ARK_API_KEY")[0]
    return key


def ark(path="", body=None):
    req = urllib.request.Request(ARK + path, data=json.dumps(body).encode() if body else None, headers={
        "Authorization": "Bearer " + ark_key(), "Content-Type": "application/json", "User-Agent": "curl/8.0"})
    return urllib.request.urlopen(req, timeout=180)


def render(name):
    try:
        job = json.load(ark(body={"model": "bytedance/seed-audio-1.5", "prompt": CLIPS[name]}))
        for _ in range(120):  # a job takes about 10-60 s
            if job["status"] in ("completed", "failed", "cancelled", "expired"):
                break
            time.sleep(5)
            job = json.load(ark("/" + job["id"]))
        if not job.get("content_available"):
            return f"{name}: FAILED {job['status']} {job.get('error')}"
        (OUT / f"{name}.wav").write_bytes(ark(f"/{job['id']}/content").read())
        return f"{name}: saved"
    except urllib.error.HTTPError as e:
        return f"{name}: FAILED HTTP {e.code} {e.read()[:200]}"


def main():
    names = [n for a in sys.argv[1:] for n in (GROUPS[a] if a in GROUPS else [a])]
    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(1) as pool:  # one at a time: Ark holds ~Rp19k per running job, so parallel jobs hit 402
        for line in pool.map(render, names):
            print(line, flush=True)


if __name__ == "__main__":
    main()
