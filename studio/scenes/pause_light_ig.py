"""Instagram-only cut of pause_light (7.5 s): starts the moment the laser fires, so the ONE matching frame comes at 1.27 s
(exactly light's real travel time), small gold share line at the top from frame 0, fail card + big share banner at 1.73 s
until the end, the cheese flood plays out longer (mice arrive), 1.4 s rewind, last 3 frames = frame 0. Deterministic."""
import sys
from flatkit import *
import pause_light as M

G0 = M.G_FIRE                 # frame 0 = laser on
F_FWD = 180
N = 225
DUR = (N + 0.5) / FPS
F_OK = M.F_OK - G0            # 38 -> 1.27 s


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


M.CFG.update(g_of=g_of, rewinding=rewinding, N=N, card=M.F_CARD - G0, ig=True, gmin=G0, gmax=2 * M.F_OK - G0)   # gauge: same speed on both sides
assert [f for f in range(N) if g_of(f) == M.F_OK] == [F_OK]

_ui = M.ui


def ui(c, f):
    _ui(c, f)
    shadow_text(c, "SHARE THIS WITH A FRIEND WHO CAN'T", W / 2, 128, font(TF_XB, 34), GOLD, 1, track=2)


M.ui = ui


def audio(path):
    A = Audio(DUR)
    A.pad(freqs=(65.41, 98, 130.81, 196), gain=0.06)
    beat = 0.5                                            # own 120 bpm groove with a sleigh-bell off-beat
    k = 0
    while k * beat < DUR - 0.1:
        A.thump(k * beat, 0.16, 52, dec=0.16)
        A.tick(k * beat + beat / 2, g=0.08, f=7200); A.tick(k * beat + beat * 0.75, g=0.05, f=7200)
        k += 1
    A.sweep(0, (M.F_MELT - G0) / FPS + 0.6, 180, 420, g=0.07, saw=True)
    M.audio_events(A, g_of, N)
    A.sweep((F_FWD + 1) / FPS, DUR, 300, 1900, g=0.08, saw=True)
    M.write_wav(A, N, 3.0, 0.70, path)


if __name__ == "__main__":
    if sys.argv[1] == "audio":
        audio(sys.argv[2])
    else:
        run(M.render, DUR, sys.argv)
