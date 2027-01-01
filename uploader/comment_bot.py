"""YouTube auto-reply bot for The Space Cut.

Every run: list recent comment threads on the channel, and reply once to each new top-level
comment that the channel has not answered yet. Rule-based English replies, varied per comment.

Secrets (scope https://www.googleapis.com/auth/youtube.force-ssl):
  YTC_CLIENT_ID, YTC_CLIENT_SECRET, YTC_REFRESH_TOKEN
Env:
  DRY_RUN=1        -> print what would be posted, post nothing
  MAX_REPLIES=8    -> cap per run (comments.insert costs 50 quota units; daily quota 10,000)
"""
import hashlib, json, os, random, re, sys, time
from datetime import datetime, timedelta, timezone
import requests

CHANNEL = 'UCfTcsgpm_wo-op9tyklblYA'
API = 'https://www.googleapis.com/youtube/v3'
MAX_REPLIES = int(os.environ.get('MAX_REPLIES', '8'))
MAX_AGE_DAYS = 14
DRY = os.environ.get('DRY_RUN') == '1'


def token():
    r = requests.post('https://oauth2.googleapis.com/token', data={
        'client_id': os.environ['YTC_CLIENT_ID'], 'client_secret': os.environ['YTC_CLIENT_SECRET'],
        'refresh_token': os.environ['YTC_REFRESH_TOKEN'], 'grant_type': 'refresh_token'}, timeout=30)
    r.raise_for_status()
    return r.json()['access_token']


def pick(options, key):
    h = int(hashlib.sha1(key.encode()).hexdigest(), 16)
    return options[h % len(options)]


CONGRATS_0MS = [
    "No way, 0 ms?! 🏆 You just saved Earth. Cosmo is proud of you 🐱🚀",
    "PERFECT! 0 ms is one single frame — legendary reflexes ⚡🌍",
    "You actually hit 0 ms?! 🏆 Now send this to a friend and make them try 😼",
    "0 ms club 🏆 Only the sharpest reflexes get in. Welcome! 🐱🚀",
    "Earth: saved ✅ Asteroid: stopped ✅ You: legend 🏆",
    "ONE frame and you caught it?! ⚡ Cosmo is cheering for you 🐱🎉",
]
SO_CLOSE = [
    "So close! {t} 😮 One more try and Earth is safe 🌍",
    "{t} — that's a near miss! ☄️ Can you get it to 0 ms?",
    "Ooh {t}! Only a few frames off 👀 Try again!",
]
DID_IT = [
    "Let's go!! 🏆 Was it exactly 0 ms? Cosmo needs proof 😼",
    "Earth thanks you 🌍🙏 What was your time?",
    "Hero move! ☄️🛡️ Can you do it twice in a row?",
    "Nice!! 🎉 Now try our next challenge — it's even harder 😼",
]
TRIES = [
    "{n} try?! That's elite 😤🏆 Cosmo salutes you 🐱🫡",
    "Got it on the {n} try — persistence wins 🏆🌍",
]
LAG = [
    "Phone lag is the real asteroid 😂🐢 Try again — Earth believes in you 🌍",
    "Blame the phone, not the reflexes 😼📱 One more try!",
]
MOON_PERFECT = [
    "CONTACT LIGHT! 🏆 Perfect landing — Cosmo is cheering 🐱🚀",
    "0.0 m?! 🌕 Now send this to a friend and make them try 😏🏆",
    "Certified Moon lander 🌕🐱 Welcome to the 0.0 m club",
]
MOON_CLOSE = [
    "{v} m... SO close. One frame earlier! 😱",
    "{v} m — the probe almost touched. Run it back 👇",
]
MOON_EARLY = [
    "Still floating up there 🌕 The Moon is waiting!",
    "Early! Cosmo believes in you — try again 🐱",
]
MOON_LATE = [
    "TOO LATE 💥 Cosmo felt that one 😵",
    "Crash landing counts as landing... right? 😅",
]
MOON_LAG = [
    "Houston, we have a lag problem 📱😂",
    "The lag is part of the mission 😏 Try again!",
]
HOW_SEND = [
    "YouTube comments can't hold pictures 😅 Just type your time — we trust you 😼🏆",
]
PAUSE_GENERIC = [
    "What time did you get? 👀 Drop your ms below!",
    "Did you manage to stop it before impact? ☄️🌍",
    "Hint: 0 ms is just ONE frame 😼 Good luck!",
]
QUESTION = [
    "Great question! 🤔 We might turn this into a video soon — stay tuned 🚀",
    "Love this question 🌌 Adding it to our video idea list!",
    "Good one! 🪐 Space is wild — more answers coming in future videos 🚀",
]
PRAISE = [
    "Thank you so much! 🙏🚀 More space videos every day!",
    "Glad you enjoyed it! 🌍✨ New one tomorrow 👀",
    "Thanks for watching! 🪐 What should we do next?",
]
GENERIC = [
    "Thanks for watching! 🚀 What should we cover next?",
    "Space never stops being crazy 🌌 Thanks for the comment!",
    "Appreciate you being here 🪐 New video every day!",
    "🙌🚀 Thanks! Got a space question? Drop it below!",
]
SKIP = re.compile(r'(https?://|www\.|t\.me/|whatsapp|telegram|sub4sub|check my channel)', re.I)


def compose(text, video_title, cid):
    t = text.lower().replace('milliseconds', 'ms').replace('millisecond', 'ms')
    vt = video_title.lower()
    if 'alive and dead' in vt and re.search(r"\bmy\b.{0,20}\b(cat|kitty|kitten|pet|dog)\b.*\b(dead|died|passed|gone)\b|\b(rip|miss) my\b", t):
        return "So sorry to hear that 🤍 Thank you for sharing."
    if 'alive and dead' in vt and len(t) < 40 and not re.search(r"\bmy\b|\bi\b.*\bdead\b.*\binside\b", t):
        al, de = re.search(r'\balive\b', t), re.search(r'\bdead\b|\bghost\b', t)
        if al and de or re.search(r'\bboth\b', t):
            return pick(["BOTH?! You opened two boxes 📦📦😼", "Schrödinger would be proud 🐱👻"], cid)
        if al:
            return pick(["ALIVE! Cosmo owes you one 😼🎉", "ALIVE! Cosmo says thanks for looking 🐱📦"], cid)
        if de:
            return pick(["DEAD! Ghost Cosmo says boo 👻 Open it again?", "DEAD! At least the halo looks good on him 👻😼"], cid)
    if 'tuna thief' in vt:                                    # 3 / 2 / 1 winning frames: EASY / HARD / IMPOSSIBLE
        if re.search(r'\b(lag|laggy|phone)\b|🐢', t):
            return pick(["The alien blames lag too 👽📱 Run it back!", "Lag stole the tuna 😂 One more swing"], cid)
        miss = re.search(r"\b(can'?t|cannot|couldn'?t|didn'?t|never|not|miss(ed)?|too late|too (fast|hard)|lost|fail(ed)?|no way)\b|😭", t)
        if len(t) < 90 and '?' not in t:
            if miss:
                return pick(["TOO LATE 😭 The tuna is gone. Swing again!", "He got away with it 👽🥫 Cosmo wants a rematch"], cid)
            if re.search(r'\bimpossible\b|\ball (3|three|of them)\b', t):
                return pick(["IMPOSSIBLE?! That's ONE frame 🏆 The tuna is safe with you", "You hit IMPOSSIBLE 🔨 Cosmo is handing you the hammer 😼"], cid)
            if re.search(r'\bhard\b', t):
                return pick(["HARD! Only two frames wide 🔨 Now go for IMPOSSIBLE", "HARD is done. IMPOSSIBLE is one single frame 👀"], cid)
            if re.search(r'\beasy\b', t):
                return pick(["EASY down, two to go 🔨😼", "One bonk! HARD is next 👀"], cid)
            if re.search(r'\bbonk|got (him|it)|did it|🎉|🏆|🔨', t):
                return pick(["BONK! 🔨 Which level was it?", "Tuna saved 🥫🏆 Can you get him on IMPOSSIBLE?"], cid)
            return pick(["Cosmo is still guarding that tuna 🥫😼 Which level can you hit?", "Bonk him for Cosmo 🔨 EASY, HARD or IMPOSSIBLE?"], cid)
    if 'color is the sun' in vt and len(t) < 90:              # one-frame secret: the Sun is white. Scores "3 off · 99 ms early/late"
        q = t.replace(',', ''); fo = re.search(r'(\d{1,3})\s*(?:frames?\s*)?off\b', q); mo = re.search(r'(\d{1,4})\s*ms\b', q)
        n = int(fo.group(1)) if fo else (round(int(mo.group(1)) / 33) if mo else None)
        late, early = re.search(r'\blate\b', q), re.search(r'\bearly\b', q)
        if re.search(r'\b(lag|laggy|phone)\b|🐢', q):
            return pick(["The lag got sunburned 😎📱 One more try!", "Your phone blinked first 😂 Try again"], cid)
        if n == 0 or n is None and re.search(r'\bwhite\b|\bperfect\b|🏆', q) and not (late or early):
            return pick(["PERFECT! You caught the real color ☀️🏆", "0 OFF! The Sun is white and you're a legend 😎", "1 frame, all yours 🏆 Who are you sharing it with?"], cid)
        if n is not None and n <= 3:
            return pick(["SO CLOSE! {n} off, a blink too late 👀 Run it back", "{n} OFF LATE! The glare got Cosmo again 😹"] if late else ["SO CLOSE! {n} off, a blink too early 👀 Run it back", "{n} OFF EARLY! Wait one more blink ☀️"], cid).format(n=n)
        if n is not None:
            return pick(["{n} off! The lens got away 🔭 Try again", "{n} OFF {w}. Cosmo still can't see 😭☀️"], cid).format(n=n, w='LATE' if late else 'EARLY' if early else '')
        if re.search(r'\byellow\b', q):
            return pick(["That's what Earth's air does to it 😉 Pause to see the real one ☀️", "Yellow from here, white from space 🚀 Catch the frame!"], cid)
        return pick(["The real color is hiding in 1 frame 👀 Did you catch it?", "Pause when the lens lines up ☀️ What's your score?"], cid)
    if 'uranus smell' in vt and len(t) < 90:                  # one-frame secret: the answer is "rotten eggs"
        if re.search(r'\b(lag|laggy|phone)\b|🐢', t):
            return pick(["The lag is holding its nose 📱👃 One more sniff!", "Your phone doesn't want to smell it 😂 Try again"], cid)
        if re.search(r'\beggs?\b|\bfarts?\b|\bfarted\b|🥚|💨|\bsulfur|\bsulphur|\bh2s\b|\brotten\b', t):
            return pick(["You caught the smell 🏆👃 Cosmo is still recovering", "CORRECT 😹 Cosmo's helmet needs a wash", "1 frame, 1 smell, all yours 🏆 Who are you sharing it with?"], cid)
        if re.search(r"\b(can'?t|cannot|couldn'?t|didn'?t|never|miss(ed)?|too (late|fast|hard)|late|early|how)\b|😭", t):
            return pick(["Watch the yellow line and pause just before it touches 👀", "Three tries every loop 👃 The first one is the slowest"], cid)
        if re.search(r'\b(got it|did it|first try|easy|nailed)\b|🏆', t):
            return pick(["So... what did you smell? 👃😼", "Cosmo wants proof. What was the smell? 👀"], cid)
        return pick(["Cosmo sniffed it so you don't have to 👃🐱", "The answer is hiding in 1 frame 👀 Did you catch it?"], cid)
    if 'exactly midnight' in vt and len(t) < 90:              # scores in ms, one winning frame at 12:00:00
        q = t.replace(',', ''); num = re.search(r'(\d{1,4})\s*ms\b', q) or re.fullmatch(r'\W*(\d{1,4})\W*', q); n = int(num.group(1)) if num else None
        if re.search(r'\b(lag|laggy|phone)\b|🐢', q):
            return pick(["The lag is still in 2026 😂 Run it back!", "Your phone celebrated late 📱🎆 One more try"], cid)
        if n == 0 or n is None and re.search(r'\b(midnight|nailed|got it|did it|perfect|first try|made it)\b|🏆', q) and not re.search(r"\b(not|can'?t|cannot|never|miss(ed)?|almost|didn'?t|late|early)\b", q):
            return pick(["MIDNIGHT! 🎆 You're the first one in 2027", "0 ms?! That's the first perfect score of 2027 🏆"], cid)
        if n is not None:
            if re.search(r'\blate\b', q):
                return pick(["{n} ms late. Welcome back to 2026 😹", "{n} ms late! 2027 never stood a chance 🌕💥"], cid).format(n=n)
            if re.search(r'\bearly\b', q) or n <= 100:
                return pick(["{n} ms off! So close to 2027 👀", "Only {n} ms away 🎆 Try again before the year ends!"] if n <= 100 else ["{n} ms early! 2027 isn't ready for you yet 😼", "{n} ms early. The Moon needs a little more time 🌕"], cid).format(n=n)
            return pick(["{n} ms! Can you get under 100? 👀", "{n} ms off 🌕 Run it back!"], cid).format(n=n)
        if re.search(r'happy new year|happy 2027|new year', q):
            return pick(["Happy New Year from Cosmo! 🎆🐱", "Happy 2027! 🎉 Mind the Moon 🌕"], cid)
        if '?' not in t and re.search(r"\b(late|miss(ed)?|2026|can'?t|never|too (fast|hard)|stuck|early)\b|😭", q):
            return pick(["Stuck in 2026 😹 Rewind!", "The Moon wins again 😭 One more try"], cid)
    if '100% cat' in vt and re.search(r"\bmy\b.{0,20}\b(cat|kitty|kitten|pet)\b.*\b(dead|died|passed|gone|sick)\b|\b(rip|miss) my\b", t):
        return "So sorry to hear that 🤍 Thank you for sharing."
    if '100% cat' in vt and len(t) < 90:                      # scores: "6% off, 100 ms early" / "39% too much cat"
        q = t.replace(',', ''); num = re.search(r'(\d{1,5})\s*%', q); n = int(num.group(1)) if num else None
        late = re.search(r'\b(late|too much|over|spill(ed)?|overflow(ed)?)\b', q); early = re.search(r'\b(early|too little|not enough)\b', q); off = re.search(r'\boff\b', q)
        if re.search(r'\b(lag|laggy|phone)\b|🐢', q):
            return pick(["The lag drank some of the cat 😂 Pour again!", "Laggy pour 📱🐱 One more glass"], cid)
        if n is None and re.search(r'\bliquid\b', q):
            return pick(["A study on that really won an Ig Nobel Prize 🏆🐱", "Science checked. Cats fit the container 🐱🥛"], cid)
        if (n == 100 or n == 0 and off or re.search(r'purr.?fect|\b0 ?ms\b', q)) and not (late or early):
            return pick(["PURR-FECT 🏆 Not a drop of cat wasted", "100% cat! Which level was it? 👀"], cid)
        if n is not None and (late or not early and not off and n > 100):
            x = n - 100 if n > 100 and not re.search(r'too much|off|over', q) else n
            return pick(["{x}% too much cat 😹 Get a mop!", "{x}% over! There's cat all over the counter 🐱💦"], cid).format(x=f'{x:,}')
        if n is not None and n < 100:
            d = n if early or off else 100 - n
            if d <= 10:
                return pick(["Only {d}% off! So close to full cat 😼", "{d}% off?! One more drop 🐱💧"], cid).format(d=d)
            return pick(["{d}% of the cat is still in the tap 🚰🐱", "{d}% off! Cosmo needs a refill 😹"], cid).format(d=d)
        if '?' not in t:
            if re.search(r"\b(can'?t|cannot|couldn'?t|never|miss(ed)?|too (fast|hard)|fail(ed)?|no way)\b|😭", q):
                return pick(["Spilled it 😹 Pour again!", "The tiny glass gets everyone 😭🐱"], cid)
            if re.search(r'\bimpossible\b|\ball (3|three|of them)\b', q):
                return pick(["IMPOSSIBLE?! That's ONE frame 🏆 Certified cat bartender", "One frame, zero spills 😼🏆"], cid)
            if re.search(r'\bhard\b', q):
                return pick(["HARD! The beaker didn't survive though 🧪😹", "HARD done. Now the tiny glass 👀"], cid)
            if re.search(r'\beasy\b', q):
                return pick(["EASY! One full helmet of cat 🐱", "Helmet filled 😼 The beaker is next"], cid)
    if 'becomes 32,768' in vt and len(t) < 90 and '?' not in t:
        return pick(["He waited 32,768 planets to say that 🦍", "Now you have to show a friend. No context 😏", "15 doublings for THIS 😂🌍"], cid)
    if 'slicing the earth' in vt:
        q = t.replace(',', '')
        for k, r in ((r'\b1 ?m\b|\b1000000\b|million', ["1,000,000! You came for the dust 😼🔪", "The hourglass moment ⏳🌍 Cosmo approves"]),
                     (r'\b10 ?k\b|\b10000\b', ["10K! That floating core though 🔥", "10,000 is the pretty one 😳 Good taste"]),
                     (r'\b1 ?k\b|\b1000\b|thousand', ["1,000! Peak crunch 🔪🌍", "Cube gang 🧊 Cosmo respects it"]),
                     (r'\b100\b', ["100! Chunky is a valid choice 😼", "Lava chunks 🔥 Solid pick"]),
                     (r'\b10\b', ["10! Those slices landed so clean 🍉", "Planet sushi 🍣🌍 Excellent choice"]),
                     (r'\b1\b|\bone cut\b', ["One clean cut. A classic 🔪", "Patience! 1 cut is all style 😼"]),
                     (r'black ?hole', ["That's what one cut too many gets you 🕳️😅", "Gravity said enough 🕳️"])):
            if len(q) < 60 and re.search(k, q):
                return pick(r, cid)
    if "what's inside earth" in vt:
        for k, r in (('inner core', ["All the way down! 🔥 5,400°C, bring sunscreen 😼", "Inner core?! Cosmo respects that 🏆"]),
                     ('outer core', ["Swimming in liquid iron, bold choice 🌊🔥", "Outer core! One layer from the bottom 😳"]),
                     ('mantle', ["Mantle! Solid rock that flows, you'd sink slowly 🫠", "2,900 km of hot rock. See you in a while 😅"]),
                     ('crust', ["Crust is already deeper than anyone ever drilled 👀", "Smart. Cosmo would've stayed home too 🐱"])):
            if k in t:
                return pick(r, cid)
    if 'black hole' in vt and '0 m' in vt:
        if re.search(r'\b(lag|laggy|phone|🐢)', t):
            return pick(["The lag crossed the event horizon 😏", "Houston, we have a lag problem 📱"], cid)
        m = re.search(r'([+\-−]?)\s*(\d{1,3})\s*(?:m|meters?)\b', t)
        if m:
            v = int(m.group(2)); neg = m.group(1) in ('-', '−')
            if v == 0:
                return pick(["YOU SAVED COSMO! 🏆 0 m club, welcome 🐱", "Perfect rescue! Now send this to a friend and make them try 😏🏆"], cid)
            if v <= 2:
                return pick(["{v} m! Cosmo almost made it 😱 One frame off", "SO close. The black hole is still hungry 🕳️"],
                            cid).format(v=('-' if neg else '+') + str(v))
            if neg:
                return pick(["Spaghettified 🍝 Cosmo felt that one", "No way back... but a new Cosmo is coming 😅"], cid)
            return pick(["Cosmo is still floating out there 🌌 Try again", "Early! He believes in you 🐱"], cid)
        if re.search(r'spaghett|late|lost|dead|rip', t):
            return pick(["Spaghettified 🍝 Cosmo felt that one", "No way back... but a new Cosmo is coming 😅"], cid)
        if re.search(r'did it|got it|saved|perfect|🏆|🎉', t):
            return pick(["YOU SAVED COSMO! 🏆 0 m club, welcome 🐱", "Perfect rescue! Now send this to a friend and make them try 😏🏆"], cid)
        if '?' not in t:
            return pick(["How many meters did you get? 👀 Drop it below!", "Hint: 0 m is just ONE frame 😼 Good luck!"], cid)
    if 'moons to get home' in vt:                            # 1 frame = 1 Moon = 33 ms; home = 108 Moons
        late = re.search(r'\b(late|too tall|tall|over|fell)\b', t)
        early = re.search(r'\b(early|too short|short|soon)\b', t)
        mo = re.search(r'(\d{1,3})\s*(?:moons?\s*)?off\b', t)
        mm = re.search(r'(\d{1,4})\s*ms\b', t)
        d = None
        if mo:
            d = int(mo.group(1))
        elif mm:
            d = int(round(int(mm.group(1)) * 30 / 1000))
        else:
            for m in re.finditer(r'\b(\d{2,3})\b', t):
                v = int(m.group(1))
                pre = t[max(0, m.start() - 12):m.start()]
                if 40 <= v <= 200 and not re.search(r'guess', pre):
                    d = abs(v - 108)
                    late = late or v > 108
                    early = early or v < 108
                    break
        if d is not None:
            if d == 0:
                return pick(["108! YOU GOT COSMO HOME 🏆🌕 Now send this to a friend and bet they miss 😏",
                             "Perfect stack! 0 moons off · 0 ms 🐱🏆"], cid)
            if d <= 3:
                return pick(["{d} off — SO close! The tower was almost there 😱", "{d} Moons from home. Cosmo believes in you 🌕"], cid).format(d=d)
            if late:
                return pick(["{d} too tall! You pushed Earth away 😅", "{d} off — the tower fell. Cosmo's tail says hi 🐱"], cid).format(d=d)
            if early:
                return pick(["{d} too short! Cosmo is still waving from the Moon 👋", "{d} off — the tower needs more Moons. Keep stacking 👇"], cid).format(d=d)
            return pick(["{d} Moons off 👀 Can you hit 0?", "{d} off! Run it back 👇"], cid).format(d=d)
        if re.search(r'guess', t):
            return pick(["Good guess! Now pause and tell me where you stopped 👇", "Locked in! Did the tower agree with you? 🌕"], cid)
        if re.search(r'\b(lag|laggy|phone)\b|🐢', t):
            return pick(["The lag stacked one Moon too many 😂", "Blame the phone, not the reflexes 😼📱 One more try!"], cid)
        if re.search(r'splat|tail|fell|collapse', t):
            return pick(["SPLAT 🌕🐱 Cosmo is fine (mostly). Run it back!", "The tower fell. Cosmo's tail says hi 🐱"], cid)
        if re.search(r'did it|got it|home|perfect|first try|1st try|🏆|🎉', t):
            return pick(["YOU GOT COSMO HOME! 🏆🌕 Now send this to a friend and bet they miss 😏", "Perfect stack! Cosmo is proud of you 🐱"], cid)
        if '?' not in t:
            return pick(["How many Moons off were you? 👀 Drop it below!", "Hint: home is just ONE frame 😼 Good luck!"], cid)
    if 'moon shatters' in vt or 'moon breaks' in vt:     # 1 frame = 1,000 km of Earth-Moon distance = 33 ms; perfect = 18,000 km
        early = re.search(r'\b(early|too soon|too far|far)\b', t)
        late = re.search(r'\b(late|shatter(?:ed)?|broke|broken|smashed|rings?|bonk)\b', t)
        do = re.search(r'(\d{1,3})\s*(?:frames?\s*)?off\b', t)
        ms = re.search(r'(\d{1,4})\s*ms\b', t)
        km = re.search(r'(\d{1,2},\d{3}|\d{4,5})\s*km\b', t)
        d = None
        if do:
            d = int(do.group(1))
        elif ms:
            d = int(round(int(ms.group(1)) * 30 / 1000))
        elif km:
            v = int(km.group(1).replace(',', ''))
            if v % 1000 == 0 and 12000 <= v <= 70000 and not re.search(r'km\s*off', t):   # they typed the distance on the display
                d = abs(v - 18000) // 1000
                if v > 18000:
                    early = early or True
                elif v < 18000:
                    late = late or True
            elif v % 1000 == 0:
                d = v // 1000
        if d is not None:
            k = f'{d * 1000:,}'
            if d == 0:
                return pick(["MOON SAVED! 🌕🏆 Exactly 18,000 km. Now share this with a friend and bet they miss 😏",
                             "0 off · 0 ms — the Moon thanks you 🌕🏆"], cid)
            if d <= 3 and late:
                return pick(["{d} off ({k} km late) — so close! 💥 The cracks were already showing", "Only {d} off, a hair past the line 👀 Run it back?"], cid).format(d=d, k=k)
            if d <= 3 and early:
                return pick(["{d} off ({k} km early) — so close! 🌕 Almost at the line", "Only {d} off, one more reel 🎣 Run it back?"], cid).format(d=d, k=k)
            if d <= 3:
                return pick(["{d} off — SO close to MOON SAVED 🌕 Run it back?", "Only {d} off ({k} km) 😱 One more try?"], cid).format(d=d, k=k)
            if late:
                return pick(["SHATTERED 💥 {d} off. Share this with a friend who'd do worse 😏",
                             "{d} off — Earth got rings and Cosmo got BONKED 🪨🐱"], cid).format(d=d)
            if early:
                return pick(["{d} off — the Moon is still too far 🎣 Keep reeling!", "{d} off early! Cosmo needs a few more cranks 🐱"], cid).format(d=d)
            return pick(["{d} off ({k} km) 👀 Can you hit 0?", "{d} off — so close to MOON SAVED 🌕 Run it back?"], cid).format(d=d, k=k)
        if re.search(r'\b(lag|laggy|phone)\b|🐢', t):
            return pick(["The lag reeled one frame too many 😂", "Blame the phone, not the reflexes 😼📱 One more try!"], cid)
        if re.search(r'bonk|poor cosmo|helmet|rings?', t):
            return pick(["BONK 🪨🐱 Cosmo's helmet has seen things. Save him: hit 0 off!", "Earth got rings, Cosmo got a headache 😵 Run it back!"], cid)
        if re.search(r'did it|got it|perfect|first try|1st try|🏆|🎉', t):
            return pick(["MOON SAVED! 🌕🏆 Cosmo is proud of you 🐱", "Perfect stop! Now share this with a friend and bet they miss 😏🏆"], cid)
        if '?' not in t:
            return pick(["How many off were you? 👀 Drop it below!", "Hint: the break line is just ONE frame 😼 Good luck!"], cid)
    if 'snowball = moon' in vt or 'snowball=moon' in vt:   # 1 frame = 25 km of snowball radius = 33 ms; perfect = 1,737 km
        early = re.search(r'\b(early|too soon|small|tiny)\b', t)
        late = re.search(r'\b(late|too big|huge|moon gone|swallow(?:ed)?|ate)\b', t)
        do = re.search(r'(\d{1,3})\s*(?:frames?\s*)?off\b', t)
        ms = re.search(r'(\d{1,4})\s*ms\b', t)
        km = re.search(r'(\d{1,2},\d{3}|\d{2,5})\s*km\b', t)
        d = None
        if do:
            d = int(do.group(1))
        elif ms:
            d = int(round(int(ms.group(1)) * 30 / 1000))
        elif km:
            v = int(km.group(1).replace(',', ''))
            if v >= 437 and (v - 437) % 25 == 0 and not re.search(r'km\s*off', t):   # they typed the radius on the display
                d = abs(v - 1737) // 25
                if v < 1737:
                    early = early or True
                elif v > 1737:
                    late = late or True
            elif v % 25 == 0:
                d = v // 25
        if d is not None:
            k = f'{d * 25:,}'
            if d == 0:
                return pick(["MOON-SIZED! ⛄🏆 Perfect 1,737 km. Now share this with a friend and bet they miss 😏",
                             "0 off · 0 ms — the snowman thanks you ⛄🏆"], cid)
            if d <= 3 and late:
                return pick(["{d} off ({k} km) — so close! 🌕 Just a bit bigger than the Moon", "Only {d} off, slightly too big 👀 Run it back?"], cid).format(d=d, k=k)
            if d <= 3 and early:
                return pick(["{d} off ({k} km) — so close! ❄️ Almost Moon-sized", "Only {d} off, one more roll 👀 Run it back?"], cid).format(d=d, k=k)
            if d <= 3:
                return pick(["{d} off — SO close to MOON-SIZED ❄️ Run it back?", "Only {d} off ({k} km) 😱 One more try?"], cid).format(d=d, k=k)
            if late:
                return pick(["MOON GONE! 🫠 {d} off. Share this with a friend who'd do worse 😏",
                             "{d} off — the snowball ate the Moon 🌕💨 Cosmo is still spinning 🐱"], cid).format(d=d)
            if early:
                return pick(["{d} off — still just a snowball ⛄ Keep rolling!", "{d} off early! Cosmo needs a few more pushes 🐱"], cid).format(d=d)
            return pick(["{d} off ({k} km) 👀 Can you hit 0?", "{d} off — so close to MOON-SIZED ❄️ Run it back?"], cid).format(d=d, k=k)
        if re.search(r'\b(lag|laggy|phone)\b|🐢', t):
            return pick(["The lag rolled one frame too many 😂", "Blame the phone, not the reflexes 😼📱 One more try!"], cid)
        if re.search(r'wheee|spinning|dizzy|poor cosmo', t):
            return pick(["Cosmo is still spinning 😵‍💫 Save him: hit 0 off!", "WHEEE 🐱❄️ Run it back and stop it at the Moon!"], cid)
        if re.search(r'did it|got it|perfect|first try|1st try|🏆|🎉', t):
            return pick(["MOON-SIZED! ⛄🏆 Cosmo is proud of you 🐱", "Perfect snowball! Now share this with a friend and bet they miss 😏🏆"], cid)
        if '?' not in t:
            return pick(["How many off were you? 👀 Drop it below!", "Hint: Moon-sized is just ONE frame 😼 Good luck!"], cid)
    if 'earth tilts 23' in vt:                              # 1 frame = 1° of tilt = 33 ms; perfect = 23°
        early = re.search(r'\b(early|too soon|still tilted|knocked)\b', t)
        late = re.search(r'\b(late|melt|melted|summer|wrong way|flipped)\b', t)
        do = re.search(r'(\d{1,3})\s*(?:°|º|deg(?:rees?)?)?\s*(?:off|early|late)\b', t)
        ms = re.search(r'(\d{1,4})\s*ms\b', t)
        dr = re.search(r'(\d{1,3})\s*(?:°|º|deg(?:rees?)?)', t)
        d = None
        if do:
            d = int(do.group(1))
        elif ms:
            d = int(round(int(ms.group(1)) * 30 / 1000))
        elif dr:                                             # they typed the tilt on the display ("26°")
            v = int(dr.group(1))
            if 24 <= v <= 75 and not late:
                d = v - 23; early = True
            elif v <= 23:
                d = 23 - v; late = late or v < 23
        if d is not None:
            if d == 0:
                return pick(["WINTER SAVED! 🎄🏆 Perfect 23°. Now share this with a friend and bet they miss 😏",
                             "0° off · 0 ms — the snowman thanks you ⛄🏆"], cid)
            if d == 1:
                return pick(["1° off — SO close! ❄️ One click of the winch from a perfect Christmas", "Only 1° off (33 ms) 😱 Run it back?"], cid)
            if late and d >= 6:
                return pick(["{d}° too far... Christmas melted 🫠 Share this with a friend who'd do worse 😏",
                             "{d}° late — summer Christmas! The snowman is a puddle now ⛄💧"], cid).format(d=d)
            if early and d >= 6:
                return pick(["{d}° early — Earth is still knocked over 🌍 Keep winching 👇", "{d}° off! Cosmo needs a few more clicks 🐱"], cid).format(d=d)
            if late:
                return pick(["{d}° late — the snow is starting to drip 💧 Run it back?", "{d}° off, winter is wobbling 🎄 One more try!"], cid).format(d=d)
            if early:
                return pick(["{d}° early — Christmas is wobbling 🎄 Lock it a little later!", "{d}° early! So close to WINTER SAVED ❄️"], cid).format(d=d)
            return pick(["{d}° off — so close to WINTER SAVED ❄️ Run it back?", "{d}° off 👀 Can you hit 0?"], cid).format(d=d)
        if re.search(r'\b(lag|laggy|phone)\b|🐢', t):
            return pick(["The lag cranked one click too many 😂", "Blame the phone, not the reflexes 😼📱 One more try!"], cid)
        if re.search(r'snowman|puddle|melt|summer|⛄|🫠', t):
            return pick(["RIP snowman ⛄💧 Run it back and save him!", "Summer Christmas is not okay 🫠 Try again!"], cid)
        if re.search(r'did it|got it|saved|perfect|first try|1st try|🏆|🎉', t):
            return pick(["WINTER SAVED! 🎄🏆 Cosmo is proud of you 🐱", "Perfect tilt! Now share this with a friend and bet they miss 😏🏆"], cid)
        if '?' not in t:
            return pick(["How many degrees off were you? 👀 Drop it below!", "Hint: 23° is just ONE frame 😼 Good luck!"], cid)
    if 'outpause light' in vt:                               # 1 frame = 10,000 km of light = 33 ms; hit = flight time 1.27 s
        early = re.search(r'\b(early|too soon|dark|short)\b', t)
        late = re.search(r'\b(late|melt|melted|melts|cheese|fondue)\b', t)
        ko = re.search(r'(\d{1,3}(?:,\d{3})+|\d+)\s*(k)?\s*(?:km|kilomet(?:er|re)s?)\b', t)
        kf = re.search(r'(\d{1,3}(?:,\d{3})+|\d+)\s*(k)?\s*off\b', t)
        fr = re.search(r'(\d{1,3})\s*frames?\b', t)
        ms = re.search(r'(\d{1,4})\s*ms\b', t)
        d = None
        if ko or kf:
            m = ko or kf
            v = int(m.group(1).replace(',', '')) * (1000 if m.group(2) else 1)
            d = 0 if v == 0 else max(1, int(round(v / 10000))) if v >= 5000 else None
        if d is None and ms:
            d = int(round(int(ms.group(1)) * 30 / 1000))
        if d is None and fr and int(fr.group(1)) > 1:        # "1 frame" is usually "it's only 1 frame"
            d = int(fr.group(1))
        if d is not None:
            k = f'{d * 10000:,}'
            if d == 0:
                return pick(["MOON LIT! 🎄🏆 You outpaused light itself. Now share this with a friend and bet they miss 😏",
                             "0 km off · 0 ms — the whole Moon is glowing 🌕🏆"], cid)
            if d <= 3:
                return pick(["{k} km off — so close! 🌕 Light almost got past you", "Only {k} km off! That's {d} frame(s) of light 👀 Run it back?"],
                            cid).format(k=k, d=d).replace('1 frame(s)', '1 frame').replace('(s)', 's')
            if late:
                return pick(["MELTED 🧀 {k} km too late. The Moon is cheese now. Share this with a friend who'd do worse 😏",
                             "{k} km late... Cosmo is swimming in fondue 🐱🧀"], cid).format(k=k)
            if early:
                return pick(["{k} km early! 🎄 The tree is still dark. Run it back 👇", "Too early! Light still had {k} km to go 🔦"], cid).format(k=k)
            return pick(["{k} km off 👀 Can you hit 0?", "Light says hi from {k} km away 😼 One more try!"], cid).format(k=k)
        if re.search(r'\b(lag|laggy|phone)\b|🐢', t):
            return pick(["No lag excuses 😏 Light doesn't wait", "Blame the phone, not the reflexes 😼📱 One more try!"], cid)
        if re.search(r'cheese|fondue|melt|mouse|mice|🧀|🐭', t):
            return pick(["The Moon is cheese after all 🧀 Run it back!", "Cosmo is still picking cheese off his hat 🎅🐱"], cid)
        if re.search(r'did it|got it|lit\b|perfect|first try|1st try|🏆|🎉', t):
            return pick(["MOON LIT! 🎄🏆 You outpaused light itself", "Perfect! Now share this with a friend and bet they miss 😏🏆"], cid)
        if '?' not in t:
            return pick(["How many km off were you? 👀 Drop it below!", "Hint: the Moon lights up on just ONE frame 😼 Good luck!"], cid)
    if 'saturn floats' in vt:                                # 1 frame = 1 % of Saturn's height = 33 ms; floats at 63 %
        early = re.search(r'\b(early|too soon|sink|sank|stuck)\b', t)
        late = re.search(r'\b(late|flood|flooded|overflow|fish)\b', t)
        po = re.search(r'(\d{1,3})\s*(?:%|percent)\s*(?:off|early|late)', t)
        pr = re.search(r'(\d{1,3})\s*(?:%|percent)', t)
        ms = re.search(r'(\d{1,4})\s*ms\b', t)
        d = None
        if po:
            d = int(po.group(1))
        elif ms:
            d = int(round(int(ms.group(1)) * 30 / 1000))
        elif pr:                                             # they typed the depth on the display ("65%")
            v = int(pr.group(1))
            if 11 <= v <= 250:
                d = abs(v - 63)
                late = late or v > 63
                early = early or v < 63
        if d is not None:
            if d == 0:
                return pick(["FLOATS! 🏆 Saturn is floating and the duck approves 🦆", "0% off · 0 ms — perfect bath! Now share this with a friend and bet they miss 😏🏆"], cid)
            if d <= 2:
                return pick(["{d}% off — so close! 🛁 One splash away from floating", "So close! {d}% off 🪐 Run it back?"], cid).format(d=d)
            if late and d >= 10:
                return pick(["FLOOD 💥 {d}% off. Cosmo's helmet is a fish tank now 🐟 Share this with a friend who'd do worse 😏", "{d}% too late... the whole bathroom is underwater 🛁🌊"], cid).format(d=d)
            if d >= 10:
                return pick(["{d}% off — Saturn is still sitting on the bottom 🪐 Run it back 👇", "{d}% early! Saturn needs more water 🛁"], cid).format(d=d)
            return pick(["{d}% off — not bad! 🪐 Saturn survived the bath", "Nice try — {d}% off 👀 Can you hit 0?"], cid).format(d=d)
        if re.search(r'\b(lag|laggy|phone)\b|🐢', t):
            return pick(["The lag let in one splash too many 😂", "Blame the phone, not the reflexes 😼📱 One more try!"], cid)
        if re.search(r'\bduck|🦆', t):
            return pick(["You spotted the duck 🦆 It only shows up on ONE frame 👀", "The duck only rides Saturn if you nail it 🦆🏆"], cid)
        if re.search(r'did it|got it|floats|perfect|first try|1st try|🏆|🎉', t):
            return pick(["FLOATS! 🪐🏆 Cosmo is proud of you 🐱", "Perfect bath! Now share this with a friend and bet they miss 😏🏆"], cid)
        if '?' not in t:
            return pick(["How many % off were you? 👀 Drop it below!", "Hint: Saturn floats on just ONE frame 😼 Good luck!"], cid)
    if 'earth = jupiter' in vt:                              # 1 frame = 1,000 km of radius = 33 ms; match = 70,000 km
        early = re.search(r'\b(early|too soon|small|short)\b', t)
        late = re.search(r'\b(late|too big|pop|popped|burst)\b', t)
        ko = re.search(r'(\d{1,3}(?:,\d{3})+|\d+)\s*(k)?\s*(?:km|kilomet(?:er|re)s?)\s*(?:off|early|late)', t)
        kr = re.search(r'(\d{1,3}(?:,\d{3})+|\d+)\s*(k)?\s*(?:km|kilomet(?:er|re)s?)\b', t)
        ms = re.search(r'(\d{1,4})\s*ms\b', t)
        d = None

        def thousands(m):
            n = int(m.group(1).replace(',', ''))
            return n if (m.group(2) or n < 1000) else int(round(n / 1000))
        if ko:
            d = thousands(ko)
        elif ms:
            d = int(round(int(ms.group(1)) * 30 / 1000))
        elif kr:                                             # they typed the radius on the display ("72,000 km")
            v = thousands(kr)
            if 18 <= v <= 300:
                d = abs(v - 70)
                late = late or v > 70
                early = early or v < 70
        if d is not None:
            if d == 0:
                return pick(["MATCH! 🪐🏆 Earth = Jupiter, Cosmo salutes you 🐱", "Perfect pump! Now share this with a friend and bet they miss 😏🏆"], cid)
            if d <= 2:
                return pick(["{d},000 km off — ONE pump away from Jupiter 😱", "So close! {d},000 km off 🪐 Run it back?"], cid).format(d=d)
            if late and d >= 8:
                return pick(["POP 💥 {d},000 km too big. Cosmo is wearing Earth as a hat now 🐱", "{d},000 km late... Earth popped and Cosmo flew away 🎈😅"], cid).format(d=d)
            if late:
                return pick(["{d},000 km late — Earth was about to POP 😬", "{d},000 km too big! Stretch marks everywhere 🌍"], cid).format(d=d)
            if early:
                return pick(["{d},000 km early — Earth is still smaller than Jupiter 🪐 Keep pumping 👇", "Early by {d},000 km! Cosmo needs a few more pumps 🐱"], cid).format(d=d)
            return pick(["{d},000 km off 👀 Can you hit 0?", "{d},000 km off! Run it back 👇"], cid).format(d=d)
        if re.search(r'\b(lag|laggy|phone)\b|🐢', t):
            return pick(["The lag added one pump too many 😂", "Blame the phone, not the reflexes 😼📱 One more try!"], cid)
        if re.search(r'\bpop|hat|balloon|burst', t):
            return pick(["POP 💥 Cosmo is wearing Earth as a hat now 🐱", "RIP balloon Earth 🎈 Run it back!"], cid)
        if re.search(r'did it|got it|match|perfect|first try|1st try|🏆|🎉', t):
            return pick(["MATCH! 🪐🏆 Cosmo is proud of you 🐱", "Perfect pump! Now share this with a friend and bet they miss 😏🏆"], cid)
        if '?' not in t:
            return pick(["How many km off were you? 👀 Drop it below!", "Hint: Jupiter size is just ONE frame 😼 Good luck!"], cid)
    if '9 mm' in vt:                                         # 1 frame = 1 mm = 33 ms
        early = re.search(r'\bearly\b|too soon|\+', t)
        late = re.search(r'\blate\b|too far|[\-−]\s*\d', t)
        mo = re.search(r'(\d{1,3})\s*(?:mm|millimet(?:er|re)s?)?\s*(?:off|early|late)\b', t)
        ms = re.search(r'(\d{1,4})\s*ms\b', t)
        mr = re.search(r'(\d{1,3})\s*(?:mm|millimet(?:er|re)s?)\b', t)
        d = None
        if mo:
            d = int(mo.group(1))
        elif ms:
            d = int(round(int(ms.group(1)) * 30 / 1000))
        elif mr:                                             # they typed the radius on the display ("12 mm")
            d = abs(int(mr.group(1)) - 9) if int(mr.group(1)) else 0
        elif re.fullmatch(r'\s*[+\-−]?\d{1,2}\s*[!.]*\s*', t):
            d = int(re.search(r'\d+', t).group(0))
            d = 0 if d == 9 else d
        if d is not None:
            if d == 0:
                return pick(["SEALED! 🕳️🏆 0 mm off, black hole contained", "Perfect crush! Now send this to a friend and make them try 😏🏆"], cid)
            if d <= 3 and late:
                return pick(["{d} mm late... the black hole already had a snack 😱", "{d} mm late. Cosmo's boots say hi 👢"], cid).format(d=d)
            if d <= 3:
                return pick(["{d} mm off... SO close! 😱 One more try?", "Only {d} mm off! Earth was almost a black hole 🌍"], cid).format(d=d)
            if late:
                return pick(["{d} mm late? The lab is gone. BURP 👢", "{d} mm late, that black hole ate everything 😅 Run it back!"], cid).format(d=d)
            if early:
                return pick(["{d} mm early, still just a tiny Earth 🌍 Keep crushing 👇", "Early by {d} mm! The press believes in you 🐱"], cid).format(d=d)
            return pick(["{d} mm off 👀 Can you hit 0?", "{d} mm off! Run it back 👇"], cid).format(d=d)
        if re.search(r'\b(lag|laggy|phone)\b|🐢', t):
            return pick(["The lag crossed the event horizon 😏", "Houston, we have a lag problem 📱"], cid)
        if re.search(r'burp|boots?\b|ate|eaten|\blate\b|too far', t):
            return pick(["The lab is gone. BURP 👢", "That black hole ate everything 😅 Run it back!"], cid)
        if re.search(r'did it|got it|sealed|perfect|first try|1st try|🏆|🎉', t):
            return pick(["SEALED! 🕳️🏆 Cosmo is proud of you 🐱", "Perfect crush! Now send this to a friend and make them try 😏🏆"], cid)
        if '?' not in t:
            return pick(["How many mm off were you? 👀 Drop it below!", "Hint: 9 mm is just ONE frame 😼 Good luck!"], cid)
    if 'stop earth at' in vt and '15°c' in vt:                # pause_15s: 1 frame = 3 °C = 33 ms, one chance every second
        md = re.search(r'(\d{1,3})\s*(?:°|º)?\s*(?:degrees?\s*|deg\s*|c\s*)?off\b', t)
        mm = re.search(r'(\d{1,4})\s*ms\b', t)
        mc = re.search(r'([\-−]?)\s*(\d{1,3})\s*(?:°|º|degrees?\b|deg\b|c\b|celsius)(?!\s*f)', t)
        d = None
        if md and not (mm and mm.start() == md.start()):
            d = int(md.group(1))
        elif mm:
            d = 3 * int(round(int(mm.group(1)) * 30 / 1000))
        elif mc:
            d = abs((-1 if mc.group(1) else 1) * int(mc.group(2)) - 15)
        if d is not None and d <= 45:
            if d == 0:
                return pick(["PERFECT 15°C! 🌍🏆 Cosmo is proud of you 🐱", "0° off! 🌍 Now share this with a friend and make them try 😏"], cid)
            if d <= 3:
                return pick(["{d}° off... SO close. One frame away 😱", "Just {d}° off! The next chance is 1 second away 👀"], cid).format(d=d)
            return pick(["{d}° off 👀 The next chance is 1 second away!", "{d}° off? Run it back 👇"], cid).format(d=d)
        if re.search(r'\b(lag|laggy|phone)\b|🐢', t):
            return pick(["Blame the phone, not the reflexes 😼📱 One more try!", "No worries, a new chance every second 😼"], cid)
        if re.search(r'did it|got it|saved|perfect|first try|1st try|🏆|🎉', t):
            return pick(["YOU SAVED EARTH! 🌍🏆 Cosmo is proud of you 🐱", "Perfect! 🌍 Now share this with a friend and make them try 😏"], cid)
        if '?' not in t:
            return pick(["How many degrees off were you? 👀 Drop it below!", "Hint: listen for the ding 😼 Good luck!"], cid)
    if '15°c' in vt:
        mm = re.search(r'(\d{1,4})\s*ms\b', t)
        if mm and not re.search(r'°\s*off|\bdeg', t):
            d = int(round(int(mm.group(1)) * 30 / 1000))      # 1 frame = 1 °C = 33 ms
            if d == 0:
                return pick(["0 ms — EARTH ANCHORED! 🌍⚓ Now send this to a friend and make them try 😏", "Zero ms?! The anchor hit the Sun 🏆"], cid)
            return pick(["{ms} ms = {d}° off 👀 So close — one more try?", "{d}° off ({ms} ms)! The rogue planet won this round 🪐"], cid).format(ms=mm.group(1), d=d)
        mo = re.search(r'([+\-−]?)\s*(\d{1,3})\s*°?\s*(?:degrees?\s*)?off\b', t)
        if mo:
            d = int(mo.group(2))
            if d == 0:
                return pick(["JUST RIGHT! 🌍 Earth saved, 0° off club 🏆", "Perfect temperature! Now send this to a friend and make them try 😏"], cid)
            if d <= 3:
                return pick(["{d}° off... SO close. One frame away 😱", "Almost just right. Cosmo almost thawed 🐱"], cid).format(d=d)
            if mo.group(1) == '+':
                return pick(["+{d}° off?! Earth is still roasting 🔥", "Way too hot. Run it back 👇"], cid).format(d=d)
            return pick(["{d}° off — Cosmo is an ice cube now 🧊🐱 Try again!", "{d}° off? Run it back 👇"], cid).format(d=d)
        mf = re.search(r'([\-−]?)\s*(\d{1,3})\s*°?\s*f\b', t)
        if mf:
            v = round(((-1 if mf.group(1) else 1) * int(mf.group(2)) - 32) * 5 / 9)
            if v == 15:
                return pick(["59°F = 15°C — JUST RIGHT! 🌍🏆", "Perfect 59°F! Earth saved 🌍 One frame and you caught it ⚡"], cid)
            return pick(["That's {d}° off! So close 🌍" if abs(v - 15) <= 3 else "That's {d}° off — run it back 👀",
                         "Nice catch — {d}° off 👀 Can you hit 0?"], cid).format(d=abs(v - 15))
        m = re.search(r'([\-−]?)\s*(\d{1,3})(?!\d)\s*(?:°|º|degrees?\b|deg\b|c\b|celsius)', t) or re.fullmatch(r'(?:i )?(?:got |hit )?\s*([\-−]?)(\d{1,3})\s*[!.]*\s*', t)
        if m:
            v = int(m.group(2)) * (-1 if m.group(1) else 1)
            if v == 15:
                return pick(["15°C — JUST RIGHT! 🌍🏆 You saved Earth, Cosmo is proud 🐱", "Perfect 15°C! 🌍 One frame and you caught it ⚡",
                             "Goldilocks would be proud 🏆 Now send this to a friend and make them try 😏"], cid)
            if 12 <= v <= 18:
                return pick(["{v}°C — SO close! One frame away 😱", "{v}°C... Earth was almost perfect 🌍 Run it back!"], cid).format(v=v)
            if v > 18:
                return pick(["{v}°C — Cosmo's paws are burning 🔥🐾 Try again!", "{v}°C? Still too close to the Sun ☀️ One more try!"], cid).format(v=v)
            return pick(["{v}°C — Cosmo is an ice cube now 🧊🐱 Try again!", "{v}°C? You froze the whole planet 🥶 Run it back!"], cid).format(v=v)
        if re.search(r'\b(lag|laggy|phone)\b|🐢', t):
            return pick(["The lag froze Earth 🧊😂 Try again!", "Blame the phone, not the reflexes 😼📱 One more try!"], cid)
        if re.search(r'froze|frozen|\bice\b|\bcold\b|\blate\b|🧊|🥶', t):
            return pick(["Cosmo is an ice cube now 🧊🐱 Try again!", "You froze the whole planet 🥶 Run it back!"], cid)
        if re.search(r'did it|got it|saved|perfect|just right|first try|1st try|🏆|🎉', t):
            return pick(["YOU SAVED EARTH! 🌍🏆 Cosmo is proud of you 🐱", "Just right! 🌍 Now send this to a friend and make them try 😏"], cid)
        if '?' not in t:
            return pick(["What temperature did you get? 👀 Drop it below!", "Hint: 15°C is just ONE frame 😼 Good luck!"], cid)
    if '100%' in vt and 'eclipse' in vt:
        m = re.search(r'(\d{1,3}(?:\.\d)?)\s*%', t)
        if m and float(m.group(1)) == 100:
            return pick(["100%! 🌑 You saw the corona — Cosmo is speechless 🐱✨",
                         "TOTALITY 🌑🏆 One frame and you caught it ⚡"], cid)
        if m and float(m.group(1)) >= 99:
            return pick(["{v}% — SO close! The corona was one frame away 😱", "{v}%... the Sun peeked out 🌤 Run it back!"],
                        cid).format(v=m.group(1))
        if m:
            return pick(["{v}% — still some Sun showing ☀️ Try again!", "{v}%? Cosmo needs 100% for the corona 🐱🌑"],
                        cid).format(v=m.group(1))
    if '11.2' in vt:
        m = re.search(r'\b(\d{1,2}\.\d)\b', t)
        if m and m.group(1) == '11.2':
            mt = re.search(r'\b(1st|2nd|3rd|\d+th|first|second|third|fourth|fifth|tenth)\s+try\b', t)
            if mt:
                n = {'first': '1st', 'second': '2nd', 'third': '3rd', 'fourth': '4th', 'fifth': '5th',
                     'tenth': '10th'}.get(mt.group(1), mt.group(1))
                return pick(TRIES, cid).format(n=n)
            return pick(["11.2 km/s — you escaped Earth! 🚀🏆 Cosmo is proud of you 🐱",
                         "PERFECT ESCAPE 🚀 One frame and you caught it ⚡",
                         "Escape velocity unlocked 🏆🌍 Now send this to a friend and make them try 😏"], cid)
        if m and abs(float(m.group(1)) - 11.2) < 0.45:
            return pick(["{v} km/s — SO close! One frame away 😱", "{v}... the escape was right there 🚀 Run it back!"],
                        cid).format(v=m.group(1))
        if m:
            return pick(["{v} km/s — gravity says not yet 🌍 Try again!", "{v}? Cosmo needs exactly 11.2 to escape 🐱🚀"],
                        cid).format(v=m.group(1))
    if 'moon' in vt and '0.0 m' in vt:
        if re.search(r'\b(lag|laggy|phone|🐢)', t):
            return pick(MOON_LAG, cid)
        m = re.search(r'([+\-−]?)\s*(\d{1,2}(?:\.\d)?)\s*(?:m|meters?)\b', t)
        if m:
            v = float(m.group(2))
            if v == 0:
                return pick(MOON_PERFECT, cid)
            if m.group(1) in ('+',) or re.search(r'late|crash', t):
                return pick(MOON_LATE if v > 0.4 else MOON_CLOSE, cid).format(v='+' + m.group(2))
            if v <= 0.4:
                return pick(MOON_CLOSE, cid).format(v=m.group(2))
            return pick(MOON_EARLY, cid)
        if re.search(r'late|crash', t):
            return pick(MOON_LATE, cid)
        if re.search(r'did it|got it|landed|contact|perfect|🏆|🎉', t):
            return pick(MOON_PERFECT, cid)
        if '?' not in t:
            return pick(["What altitude did you get? 👀 Drop it below!", "Hint: 0.0 m is just ONE frame 😼 Good luck!"], cid)
    if 'pause' in video_title.lower() or ' ms' in video_title.lower():
        if re.search(r'\b(send|screenshot|post (a|the) pic|upload)\b', t) and '?' in t:
            return pick(HOW_SEND, cid)
        if re.search(r'(^|[^\w+\-−.])[0o]\s*(ms|m|fs)\b', t) or re.search(r'\b0\s*ms\b', t):
            return pick(CONGRATS_0MS, cid)
        if re.search(r'\b(lag|laggy|phone|slow\b|🐢)', t) and not re.search(r'\b0\s*ms\b', t):
            return pick(LAG, cid)
        m = re.search(r'\b(1st|2nd|3rd|\d+th|first|second|third|fourth|fifth|tenth)\s+try\b', t)
        if m:
            n = {'first': '1st', 'second': '2nd', 'third': '3rd', 'fourth': '4th', 'fifth': '5th',
                 'tenth': '10th'}.get(m.group(1), m.group(1))
            return pick(TRIES, cid).format(n=n)
        m = re.search(r'([+\-−]?\s*\d{1,4})\s*ms', t)
        if m:
            return pick(SO_CLOSE, cid).format(t=m.group(1).replace(' ', '') + ' ms')
        if re.search(r'did it|got it|nailed|i won|i can|save|perfect|easy|\bez\b|finally|^ye+s+|🎉|🏆', t):
            if ' ms' not in vt:                         # other challenges: don't ask about 0 ms
                return pick(["Let's go!! 🏆 What was your exact score? 😼", "Nice!! 🎉 Can you do it twice in a row?"], cid)
            return pick(DID_IT, cid)
        if '?' not in t:
            return pick(PAUSE_GENERIC, cid)
    if '?' in t:
        return pick(QUESTION, cid)
    if re.search(r'\b(wow|cool|amazing|awesome|love|great|nice|beautiful|insane|crazy|mind|fire|goat)\b|🔥|😍|❤|🤯', t):
        return pick(PRAISE, cid)
    return pick(GENERIC, cid)


def main():
    if not all(os.environ.get(k) for k in ('YTC_CLIENT_ID', 'YTC_CLIENT_SECRET', 'YTC_REFRESH_TOKEN')):
        print('comment bot: YTC_* secrets not set, skipping'); return
    H = {'Authorization': f'Bearer {token()}'}
    cutoff = datetime.now(timezone.utc) - timedelta(days=MAX_AGE_DAYS)
    titles = {}
    threads, page = [], None
    for _ in range(3):
        params = {'part': 'snippet,replies', 'allThreadsRelatedToChannelId': CHANNEL, 'maxResults': 100,
                  'order': 'time', 'textFormat': 'plainText'}
        if page: params['pageToken'] = page
        r = requests.get(f'{API}/commentThreads', params=params, headers=H, timeout=30); r.raise_for_status()
        js = r.json(); threads += js.get('items', [])
        page = js.get('nextPageToken')
        if not page: break
    todo = []
    for th in threads:
        top = th['snippet']['topLevelComment']; sn = top['snippet']
        if sn.get('authorChannelId', {}).get('value') == CHANNEL:
            continue
        if datetime.fromisoformat(sn['publishedAt'].replace('Z', '+00:00')) < cutoff:
            continue
        replies = (th.get('replies') or {}).get('comments', [])
        if any(c['snippet'].get('authorChannelId', {}).get('value') == CHANNEL for c in replies):
            continue
        if th['snippet'].get('totalReplyCount', 0) > len(replies):
            continue  # can't see all replies; play safe
        text = sn.get('textOriginal') or sn.get('textDisplay') or ''
        if not text.strip() or SKIP.search(text):
            continue
        todo.append((top['id'], sn['videoId'], text))
    print(f'{len(threads)} threads, {len(todo)} need a reply')
    vids = sorted({v for _, v, _ in todo})
    for i in range(0, len(vids), 50):
        r = requests.get(f'{API}/videos', params={'part': 'snippet', 'id': ','.join(vids[i:i + 50])}, headers=H, timeout=30)
        r.raise_for_status()
        titles.update({v['id']: v['snippet']['title'] for v in r.json().get('items', [])})
    done = 0
    for cid, vid, text in reversed(todo):          # oldest first
        if done >= MAX_REPLIES:
            break
        reply = compose(text, titles.get(vid, ''), cid)
        print(f'- [{titles.get(vid, vid)[:40]}] "{text[:60]}" -> "{reply}"')
        if not DRY:
            r = requests.post(f'{API}/comments', params={'part': 'snippet'}, headers=H, timeout=30,
                              json={'snippet': {'parentId': cid, 'textOriginal': reply}})
            if r.status_code >= 400:
                print('  ! failed', r.status_code, r.text[:200]); continue
            time.sleep(random.uniform(8, 20))
        done += 1
    print(f'replied: {done}{" (dry run)" if DRY else ""}')


if __name__ == '__main__':
    main()
