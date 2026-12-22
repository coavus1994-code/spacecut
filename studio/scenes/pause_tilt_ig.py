"""Instagram-only cut of pause_tilt (7.5 s). Same scene and scoring (1 frame = 1° = 33 ms), but:
starts at 59° (asteroid still flying away) so the ONE matching frame comes at 1.2 s, a small gold share line sits at the top
from frame 0, the fail card + big share banner appear at 1.67 s and stay to the end, the summer-Christmas meltdown plays out
longer (Earth keeps tipping until it is upside down, Cosmo keeps spinning on the crank), and a 1.4 s rewind returns to
frame 0 (last 3 frames = frame 0). Deterministic: everything is a function of the frame."""
import sys
import numpy as np
from flatkit import *
import pause_tilt as M

G0 = M.F_OK - 36              # first scene frame (59°)
F_FWD = 180                   # last forward frame; slow rewind after it
N = 225
DUR = (N + 0.5) / FPS
F_OK = M.F_OK - G0            # 36 -> 1.2 s


def g_of(f):
    f = f % N
    if f <= F_FWD:
        return G0 + f
    if f >= N - 3:
        return G0
    gt = G0 + F_FWD
    g = int(round(gt - (gt - G0) * ss((f - F_FWD) / (N - 3 - F_FWD))))
    return M.F_OK - 4 if M.F_OK - 4 < g <= M.F_OK + 4 else g


def rewinding(f):
    return f % N > F_FWD and g_of(f) > G0


M.CFG.update(g_of=g_of, rewinding=rewinding, N=N, card=M.F_CARD - G0, ig=True, gmin=G0, gmax=G0 + F_FWD)
assert [f for f in range(N) if M.tilt(g_of(f)) == M.T_OK] == [F_OK]

_ui = M.ui


def ui(c, f):
    _ui(c, f)
    shadow_text(c, "SHARE THIS WITH A FRIEND WHO CAN'T", W / 2, 128, font(TF_XB, 34), GOLD, 1, track=2)


M.ui = ui


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(55, 82.41, 110, 164.81), gain=0.06)
    beat = 0.5                                            # own 120 bpm groove under the sound effects
    k = 0
    while k * beat < DUR - 0.1:
        A.thump(k * beat, 0.16, 52, dec=0.16)
        A.tick(k * beat + beat / 2, g=0.07, f=6000)
        k += 1
    M.audio_events(A, g_of, N)
    A.sweep((F_FWD + 1) / FPS, DUR, 300, 1900, g=0.08, saw=True)
    from scipy.io import wavfile
    o = A.out[:int(round(N / FPS * 44100))]
    o = o / np.max(np.abs(o))
    o = np.tanh(3.0 * o) / np.tanh(3.0) * 0.70
    wavfile.write(path, 44100, (o * 32767).astype(np.int16))


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(M.render, DUR, sys.argv)
