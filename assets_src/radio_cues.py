"""Create redistributable, nonverbal AM cues for the subtitled radio scenes."""
import math, random, wave
from array import array
from pathlib import Path

out = Path(__file__).resolve().parents[1] / "game/assets/voice"
out.mkdir(exist_ok=True)
for name, seconds, base in [('broadcast', 12, 310), ('sos', 7, 510), ('tape', 15, 230)]:
    rng = random.Random(name)
    samples = array('h')
    for i in range(44100 * seconds):
        t = i / 44100
        env = min(1, 10*t, 10*(seconds-t))
        tone = math.sin(2*math.pi*base*t + 2*math.sin(11*t))
        pulse = max(0, math.sin(5*t))**8
        samples.append(round(env*(900*rng.uniform(-1,1)+1250*pulse*tone)))
    with wave.open(str(out / (name + '.wav')), 'wb') as w:
        w.setparams((1, 2, 44100, 0, 'NONE', 'NONE'))
        w.writeframes(samples.tobytes())
