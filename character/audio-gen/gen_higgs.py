"""Render game sounds with Higgsfield Seed Audio 1.0 through the `higgsfield` CLI (logged in). Saves higgs/<name>.wav.

    python gen_higgs.py moo honk      # only these
    python gen_higgs.py boss          # a group: boss, monster or amb

Copy a chosen clip to raw/<name>.wav, then run pack_sfx.py.
"""
import json
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SFX = "Sound effect only, no voice, no speech, no music: "
DRY = " About 2 seconds, close up, dry, fading out at the end."
AMB = "Ambient background sound only, no voice, no speech, no music: "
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
    },
    "monster": {  # small monsters, played when one is knocked out (named after the monster's atlas)
        "frog":       SFX + "a small frog gives one short surprised croak.",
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
        "amb5":  AMB + "a mangrove swamp, water lapping, insects, mud bubbling softly." + LOOP,
        "amb6":  AMB + "inside a deep cave, water drips echoing, low wind hum." + LOOP,
        "amb7":  AMB + "a jungle waterfall, steady rushing water, birds." + LOOP,
        "amb8":  AMB + "a rubber plantation in the afternoon, cicadas, wind in tall trees." + LOOP,
        "amb9":  AMB + "a busy Malaysian night market far away, crowd murmur, sizzling food stalls." + LOOP,
        "amb10": AMB + "an old town street at night, distant traffic, a dog barking far away, light wind." + LOOP,
    },
}
CLIPS = {n: p for g in GROUPS.values() for n, p in g.items()}
OUT = Path(__file__).resolve().parent / "higgs"


def render(name):
    r = subprocess.run(["higgsfield", "generate", "create", "seed_audio", "--prompt", CLIPS[name], "--format", "wav",
                        "--sample_rate", "44100", "--wait", "--json"], capture_output=True, text=True, shell=sys.platform == "win32")
    try:
        url = json.loads(r.stdout)[0]["result_url"]
    except (ValueError, LookupError, TypeError):
        return f"{name}: FAILED {r.stdout[-300:]} {r.stderr[-300:]}"
    dl = urllib.request.Request(url, headers={"User-Agent": "curl/8.0"})
    (OUT / f"{name}.wav").write_bytes(urllib.request.urlopen(dl, timeout=300).read())
    return f"{name}: saved"


def main():
    names = [n for a in sys.argv[1:] for n in (GROUPS[a] if a in GROUPS else [a])]
    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        for line in pool.map(render, names):
            print(line, flush=True)


if __name__ == "__main__":
    main()
