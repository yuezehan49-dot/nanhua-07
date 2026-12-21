"""Rebuild the sounds for Nanhua-07 with stock Python 3."""
from array import array
from math import exp, pi, sin, tanh
from pathlib import Path
import random
import sys
import wave

RATE = 44100
TAU = 2 * pi
DEST = Path(__file__).resolve().parents[1] / "game/assets/audio"
rng = random.Random(19981115)
DEST.mkdir(parents=True, exist_ok=True)


def blank(seconds):
    return [0.] * round(seconds * RATE)


def write(name, tracks, peak=.76, loop=False):
    n = len(tracks[0])
    gain = peak * 32767 / max(abs(v) for ch in tracks for v in ch)
    pcm = array('h')
    for i in range(n):
        fade = 1. if loop else min(1., i / 80, (n - i - 1) / 780)
        pcm.extend(round(ch[i] * gain * fade) for ch in tracks)
    if sys.byteorder != 'little':
        pcm.byteswap()
    with wave.open(str(DEST / (name + '.wav')), 'wb') as out:
        out.setparams((len(tracks), 2, RATE, 0, 'NONE', ''))
        out.writeframes(pcm.tobytes())
    print(name, n / RATE, 's', max(map(abs, pcm)))


def strike(buf, start, freq, decay, amp, sweep=0., attack=.001, noise=0):
    """Damped partial or filtered impulse. Wrap drops across the rain seam."""
    first = round(start * RATE)
    y = 0
    for i in range(round(8 * decay * RATE)):
        t = i / RATE
        if noise:
            y += noise * (rng.uniform(-1, 1) - y)
        else:
            y = sin(TAU * (freq * t + sweep * decay * (1 - exp(-t / decay))))
        buf[(first + i) % len(buf)] += amp * y * exp(-t / decay) * min(1., t / attack)


def rain():
    tracks = []
    for side in (0, 1):
        buf = blank(8)
        # Two passes through a periodic noise source give the IIR loops
        # identical state at each seam. Wind and gutters move independently.
        src = [rng.uniform(-1., 1.) for _ in buf]
        hi = low = wind = dc = 0.
        for _ in range(2):
            for i, s in enumerate(src):
                hi += .41 * (s - hi)
                low += .069 * (s - low)
                wind += .017 * (low - wind)
                dc += .006 * (wind - dc)
                t = TAU * i / len(buf)
                buf[i] = (.35*hi + .73*low) * (1 + .09*sin(3*t)) + (wind-dc) * (1.5 + .74*sin(t + .5*side))
        for _ in range(1920):
            strike(buf, rng.random()*8, 0, rng.uniform(.003, .013), rng.uniform(.03, .21), noise=.63)
        for k, start in enumerate((.08, 1.53, 1.77, 3.95, 5.23, 6.71, 7.98)):
            f = (443, 702, 560)[k % 3]
            strike(buf, start+side*.0003, f, .042, .165, -175)
            strike(buf, start+.006, f*2.1, .018, .068, -61)
            strike(buf, start+.103, f, .066, .037, -108)
        tracks.append(buf)
    write('rain_ambience', tracks, .64, True)


def door():
    buf = blank(1.65)
    phase = 0.
    for i in range(len(buf)):
        t = i/RATE
        freq = 151 + 37*sin(t*5) + 12*sin(t*17) + 5*sin(t*63) + rng.uniform(-7,7)
        phase += TAU * freq/RATE
        env = min(1.,t*13)*max(0,1-t/1.5)**.65*(.64+.27*sin(18*t)+.07*sin(112*t))
        buf[i] = env * tanh(.7*sin(phase)+.52*sin(phase*2.03)+.27*sin(phase*4)+.15*sin(phase*6.1))
    strike(buf, .012, 83, .12, .51, 26)
    strike(buf, 1.21, 0, .047, .73, noise=.17)
    strike(buf, 1.22, 92, .052, .35)
    write("door_creak", [buf])


def bell():
    buf = blank(3.8)
    for at, vol, tune in ((.01, 1., 1.), (.61, .58, .74), (.83, .22, .74),
                          (1.17, .14, .74), (1.51, .33, .74), (1.96, .09, .74)):
        for f, life, a in ((412,.24,1), (419,.19,.47), (831,.17,.3), (1188,.12,.32), (1971,.08,.18)):
            strike(buf, at, f*tune, life, vol*a, attack=.0025)
        strike(buf, at, 0, .016, vol, noise=.5)
    write('bell_echo', [buf])


def impacts():
    buf = blank(.45)
    for at, a in ((.005,1), (.11,.61)):
        strike(buf, at, 86, .04, a*.32, 51, .005)
        strike(buf, at, 0, .05, a*1.2, attack=.008, noise=.15)
        for _ in range(20):
            strike(buf, at+rng.random()*.077, 0, .007, a*.09, noise=.77)
    write('footstep_terrazzo', [buf], .65)
    buf = blank(.19)
    for at, f in ((.003,1650),(.047,890)):
        strike(buf, at, f, .01, .43, 320)
        strike(buf, at, 0, .008, 1., noise=.93)
        strike(buf, at, 321, .012, .4)
    write('click_switch', [buf])
    buf = blank(1.25)
    for at, f in ((.008,326),(.077,960),(.66,168),(.72,1378)):
        strike(buf, at, f, .041, .53, 25)
        strike(buf, at, 0, .024, 1., noise=.7)
    for i in range(68):
        strike(buf, .14+i*.0076, 0, .019, .3, noise=.08)
    strike(buf, .68, 104, .066, .6, 32)
    strike(buf, .72, 2055, .062, .19)
    write("unlock_mechanism", [buf])
    buf = blank(.85)
    for at, a in ((.005,1.), (.17,.68), (.26,.35)):
        strike(buf, at, 64, .068, a, 62)
        strike(buf, at, 254, .037, a*.42, -29)
        strike(buf, at, 0, .042, 1.7*a, noise=.25)
    write("error_clunk", [buf])


def apparitions():
    # One cardiac cycle at 80 BPM, played back at the current pulse.
    buf = blank(.75)
    for start, pitch, vol in ((.005, 57, 1.), (.183, 70, .7)):
        strike(buf, start, pitch, .053, vol, 36, .012)
        strike(buf, start, 0, .045, vol*2, attack=.009, noise=.019)
    write('heartbeat', [buf], .88, True)

    buf = blank(10)
    # Pentatonic portamento, vibrato, nasal harmonics and alley reflections.
    f = 220.
    phase = 0.
    for i in range(len(buf)):
        t = i/RATE
        f += (.00034 if t < 5 else .00019)*([220, 246.94, 329.63, 293.66, 220,
                                              196, 220, 293.66, 246.94, 196][int(t)] - f)
        phase += TAU*f*(1+.014*sin(31*t)+.006*sin(7*t))/RATE
        env = sin(pi*t/10)**2*(.55+.4*sin(t*2.9))
        voice = sum(a*sin(phase*k) for k,a in enumerate((0, .65, .45, .27, .1, .07, .12, .03)))
        buf[i] = voice*env + .08*sin(110*TAU*t)*sin(pi*t/10)
        for d,a in ((6091,.25),(12107,.19),(19435,.14)):
            if i >= d:
                buf[i] += a*buf[i-d]
    write('ghost_opera', [buf], .70)

    buf = blank(.83)
    strike(buf, .014, 67, .085, .67, 44, .006)
    for _ in range(82):
        t = rng.random()**2*.42
        strike(buf, t, 0, .014, .3, noise=.27)
        strike(buf, t, rng.uniform(270,1900), .009, .13, -240)
    write("ghost_wet_step", [buf])
    buf = blank(.65)
    for start in (.01,.15,.27,.49):
        for _ in range(28):
            strike(buf, start+rng.random()*.07, 0, .008, rng.random(), noise=.92)
        strike(buf, start, 1700, .014, .28, -480)
    write("paper_rustle", [buf], .63)


def events():
    buf = blank(2.7)
    for at in (.005,.088,.14):
        strike(buf, at, 0, .043, 2, noise=.52)
        strike(buf, at, 72, .21, .89, 40)
        strike(buf, at, 359, .24, .21)
    for k in range(1,7):
        strike(buf, .14, 27*k, .32, .56/k, 35*k)
    write('power_trip', [buf], .95)
    buf = blank(4)
    low = mid = 0.
    for i in range(len(buf)):
        t = i/RATE
        s = rng.uniform(-1,1)
        low += .085*(s-low)
        mid += .73*(s-mid)
        buf[i] = (mid-low)*(.49+.26*sin(19*t)+.1*sin(103*t))+.06*sin(TAU*100*t)
        buf[i] += .13*sin(TAU*1190*t+120*sin(5*t))*max(0,sin(6*t))**6
    for _ in range(61):
        strike(buf, rng.random()*4, 0, .007, .51, noise=.68)
    write('radio_static', [buf])
    buf = blank(1.27)
    phase = 0.
    for i in range(RATE):
        t = i/RATE
        phase += TAU*(87+44*t+7*sin(39*t)+rng.uniform(-9,9))/RATE
        buf[i] = (.41+.28*sin(26*t))*sin(t*pi)*tanh(2*sin(phase)+.8*sin(phase*3.96))
    strike(buf, .96, 92, .06, .94, 41)
    strike(buf, .99, 0, .04, 1.3, noise=.21)
    write('wardrobe_door', [buf])
    buf = blank(2.15)
    for t in (.01,.194,.35,1.02):
        strike(buf, t, 107, .119 if t>1 else .062, 1, 32)
        strike(buf, t, 237, .052, .6, -14)
        strike(buf, t, 0, .035, 1., noise=.08)
        strike(buf, t+.115, 104, .08, .22)
    write('door_knock', [buf])
    buf = blank(2.56)
    for f,a in ((36,1),(54,.81),(71,.66),(522,.32),(548,.32),(1047,.15)):
        strike(buf, .003, f, .304, a, 94, .014)
    strike(buf, .002, 0, .14, 2, noise=.32)
    write('jumpscare_sting', [buf], .94)
    buf = blank(2.9)
    strike(buf, .005, 0, .12, 2, attack=.07, noise=.41)
    for k,f in enumerate((330,494,659,988,1322,1990)):
        strike(buf, .086+.023*k, f, .34, .54, -23)
        strike(buf, .086+.023*k, f+4, .23, .31)
    write('talisman_banish', [buf], .87)


if __name__ == "__main__":
    rain()
    impacts()
    door()
    bell()
    apparitions()
    events()
