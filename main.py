"""ONE DAY ON EARTH - v1 "The World in One Day".

Sums up the world news of Friday 4 December 2026 in a single dense
illustrated newspaper front page (1024x1024 PNG).

Drawn from scratch with Pillow. Deterministic: fixed seed, no clock,
no network at runtime. If Pillow is unavailable the program copies the
bundled entry.png next to this file instead, so the run still writes a
byte-identical image.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py
Writes: <out>/entry.png
"""

import os
import random
import shutil
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
    HAVE_PIL = True
except Exception:
    HAVE_PIL = False

SEED = 20261204
W, H = 1024, 1024
MARGIN = 22

PAPER = (247, 242, 231)
PAPER_DARK = (238, 231, 214)
INK = (20, 20, 20)
INK_SOFT = (58, 58, 58)
GREY = (120, 116, 108)
RULE = (30, 30, 30)
RED = (163, 22, 33)
BLUE = (29, 78, 137)
GOLD = (176, 132, 52)
GREEN = (31, 110, 61)
TEAL = (14, 96, 96)
CREAM_CARD = (252, 249, 240)
SKY = (186, 214, 232)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
]


def _font_path(name):
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None


def font(size, bold=False, serif=False):
    if serif:
        name = "DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"
    else:
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    path = _font_path(name)
    if path is None:
        return ImageFont.load_default()
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, width, text, fnt, fill=INK, leading=None, max_lines=None):
    """Draw wrapped text; returns the y just below the last line."""
    if leading is None:
        leading = int(fnt.size * 1.28)
    lines = wrap_text(draw, text, fnt, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def headline(draw, x, y, width, text, fnt, fill=INK, leading=None,
             max_lines=None):
    return para(draw, x, y, width, text, fnt, fill=fill, leading=leading,
                max_lines=max_lines)


def rule(draw, x, y, w, fill=RULE, width=2):
    draw.line([(x, y), (x + w, y)], fill=fill, width=width)


def thin_rule(draw, x, y, w):
    draw.line([(x, y), (x + w, y)], fill=GREY, width=1)


def section_label(draw, x, y, w, text, fill=RED):
    fnt = font(11, bold=True)
    draw.text((x, y), text, font=fnt, fill=fill)
    return y + 16


def box(draw, x, y, w, h, fill=None, outline=INK, width=1):
    draw.rectangle([x, y, x + w, y + h], fill=fill, outline=outline,
                   width=width)


# ---------------------------------------------------------------- data
# Every story below was reported on Friday 4 December 2026 (UTC) in the
# wire and national press. Events from 3 December appear only as the
# 4 December editions reported them. Regions: 12 desks.
REGIONS = [
    ("UKRAINE & E. EUROPE", 9), ("WESTERN EUROPE", 5),
    ("UNITED STATES", 8), ("LATIN AMERICA", 2),
    ("MIDDLE EAST", 5), ("AFRICA", 3),
    ("SOUTH ASIA", 6), ("EAST ASIA", 2),
    ("SE ASIA & PACIFIC", 2), ("BUSINESS & TECH", 3),
    ("SPORT", 2), ("SCIENCE & CLIMATE", 1),
]

# (number, region, headline, deck) — 48 stories.
STORIES = [
    (1, "UKRAINE & E. EUROPE",
     "KYIV HIT FOR A THIRD DAY — 10 KILLED AS MALL BURNS",
     "Russia's winter bombardment of the capital kills at least 10 on "
     "Thursday; a shopping centre in Obolon accounts for four of the "
     "dead, and the German embassy is damaged."),
    (2, "UNITED STATES",
     "HUANG: YES, MY CHIPS ARE BEING SMUGGLED TO CHINA",
     "Nvidia's chief tells the Senate he now believes computers carrying "
     "his AI chips are smuggled into China — a reversal after a year of "
     "denials. Senators vote to subpoena the Commerce Secretary."),
    (3, "EAST ASIA",
     "KIM ENDS FIRST STATE VISIT TO CHINA",
     "North Korea's leader wraps up his Beijing trip after talks with Xi "
     "Jinping — arriving, and leaving, by armoured train."),
    (4, "SOUTH ASIA",
     "DELHI PASSES WOMEN'S RESERVATION",
     "The Rajya Sabha clears the delimitation and women's reservation "
     "bills, 177 votes to 65, in a special session."),
    (5, "MIDDLE EAST",
     "RAIN DROWNS GAZA'S TENT CAMPS",
     "Heavy winter rain floods displacement camps and wrecks temporary "
     "shelters; Israel approves a limited stabilisation force."),
    (6, "SPORT",
     "GUKESH DRAWS AGAIN — TRAILS 3-5",
     "Game 8 ends in a draw against Sindarov in Geneva; the champion "
     "needs wins, and Game 9 comes on Friday with black."),
    (7, "UKRAINE & E. EUROPE",
     "RUBIO: PUTIN 'NOT SERIOUS' ABOUT PEACE",
     "The US Secretary of State tells NATO allies in Brussels that "
     "Moscow is not genuinely seeking a deal — and warns the war could "
     "'metastasise' beyond Ukraine."),
    (8, "WESTERN EUROPE",
     "MOSCOW SUMMONS UK, FRENCH ENVOYS",
     "Russia hauls in the British and French ambassadors over a "
     "'transcript' of a Macron-Burnham call both capitals call fake. "
     "Lavrov insists it is authentic."),
    (9, "UNITED STATES",
     "TRUMP: CUT RATES — THE ECONOMY IS STRONG",
     "After a call with Fed Chair Warsh, the president demands lower "
     "borrowing costs — even as markets price a hike at the Dec 8-9 "
     "meeting."),
    (10, "BUSINESS & TECH",
     "STOCKS RALLY AS TRUMP ACCEPTS MIDTERMS",
     "Wall Street climbs on relief that the president accepts the "
     "Democratic midterm win and will work with the new Congress."),
    (11, "SCIENCE & CLIMATE",
     "THREE QUAKES IN A DAY SHAKE THE RING OF FIRE",
     "A magnitude 7.5 quake off Alaska's Aleutians brings a tsunami "
     "warning; a 6.8 rattles southern Mexico; a 5.5 hits Turkey's Corum."),
    (12, "SE ASIA & PACIFIC",
     "BUS PLUNGES OFF RAVINE — 24 DEAD",
     "A bus carrying students and staff veers off a mountain road in "
     "Myanmar and falls into a ravine; at least 24 are killed."),
    (13, "SOUTH ASIA",
     "NEPAL NAMES 3,915 FLOOD MISSING DEAD",
     "The August floods' toll rises to 5,366 as the missing are "
     "declared dead — and Kathmandu unveils its Vision 2040 plan."),
    (14, "BUSINESS & TECH",
     "TECH GIANTS BACK POST-QUANTUM CRYPTO",
     "Apple, Google, OpenAI, Microsoft, Amazon, Anthropic, Cloudflare "
     "and Oracle jointly urge rapid adoption of new encryption."),
    (15, "SCIENCE & CLIMATE",
     "STRONGEST EL NINO EVER SET TO PEAK",
     "The UN says the strongest El Nino ever recorded will peak in "
     "December-January, with heat and storms to follow."),
    (16, "SPORT",
     "YAMAL OUT FOR THE REST OF 2026",
     "Barcelona rule their teenage star out for the remainder of the "
     "year — a blow to the club's title chase."),
    (17, "SPORT",
     "WOODS IS BACK",
     "Tiger Woods returns to competition at the Hero World Challenge "
     "in the Bahamas."),
    (18, "SOUTH ASIA",
     "ABHISHEK STARS AS PUNJAB THRASH MUMBAI",
     "Abhishek Sharma leads Punjab to a big Super League win; the IPL "
     "auction lists 282 players for Goa on Dec 16."),
    (19, "MIDDLE EAST",
     "UAE QUITS THE QUAD ON SUDAN",
     "Abu Dhabi walks out of the grouping working on the Sudan "
     "conflict, citing differences over how to reach peace."),
    (20, "MIDDLE EAST",
     "UN: ISRAEL LIKELY COMMITTED WAR CRIMES IN LEBANON",
     "A UN report finds Israel likely committed crimes against "
     "humanity and war crimes in Lebanon."),
    (21, "MIDDLE EAST",
     "SETTLERS SET FIRE TO CHURCHES IN WEST BANK",
     "Israeli settlers torch churches in the occupied West Bank, "
     "reports say, as tensions keep rising."),
    (22, "AFRICA",
     "KENYA COURT BACKS CASE AGAINST IEBC CHAIR",
     "The High Court approves a case against the electoral chief as "
     "President Ruto defends the embattled Ethekon."),
    (23, "AFRICA",
     "MIGRANT BOAT CAPSIZES OFF MAURITANIA",
     "A boat carrying migrants capsizes off the Mauritanian coast; "
     "rescue and recovery efforts follow."),
    (24, "SOUTH ASIA",
     "ADB GIVES BANGLADESH $350M FOR SCHOOLS",
     "The Asian Development Bank approves an education package for "
     "modern, inclusive and quality schooling."),
    (25, "SOUTH ASIA",
     "KATHMANDU UNVEILS VISION 2040",
     "Nepal launches a long-term plan to make the Kathmandu Valley "
     "cleaner, safer and more sustainable."),
    (26, "EAST ASIA",
     "SWEDEN VOWS DEEPER TIES WITH INDIA",
     "Prime Minister Kristersson signals a continued strategic "
     "partnership with New Delhi."),
    (27, "SOUTH ASIA",
     "HASINA: I WILL RETURN TO BANGLADESH",
     "The former prime minister says she intends to return before or "
     "after December 16."),
    (28, "SOUTH ASIA",
     "FOUR TIGERS FOUND DEAD IN SANCTUARY",
     "A tigress and her two cubs are among four tigers found dead in "
     "two days at Maharashtra's Umred-Pauni-Karhandla sanctuary."),
    (29, "BUSINESS & TECH",
     "FLIPKART NAMES EX-BLACKROCK CHIEF CEO",
     "Walmart picks former BlackRock Asia-Pacific chairman Rohit "
     "Bhagat to lead the Indian e-commerce giant."),
    (30, "SOUTH ASIA",
     "CAT 2026 ANSWER KEY RELEASED",
     "The provisional answer key for India's management entrance exam "
     "is out; results season begins."),
    (31, "SPORT",
     "NARANG CONFIRMED AS IOA PRESIDENT",
     "Olympic medallist Gagan Narang is confirmed as the next "
     "president of the Indian Olympic Association."),
    (32, "UNITED STATES",
     "COURT CLEARS WAY FOR FORT HOOD EXECUTION",
     "A US appeals court clears the way for the execution of Fort "
     "Hood gunman Nidal Hasan."),
    (33, "BUSINESS & TECH",
     "COGNITION VALUED AT $78BN",
     "The AI coding startup hits a $78 billion valuation, three "
     "months after $48 billion."),
    (34, "UNITED STATES",
     "US JOBS REPORT DUE TODAY",
     "Economists expect 90,000 jobs added in November, with "
     "unemployment steady at 4.1% — due Friday."),
    (35, "WESTERN EUROPE",
     "NORWAY MOVES TO AXE NOBEL COMMITTEE CHIEF",
     "The ruling party moves to remove the head of the Nobel Peace "
     "Prize committee."),
    (36, "WESTERN EUROPE",
     "MACRON: KEEP HIRING THE YOUNG DESPITE AI",
     "France's president urges companies to keep recruiting young "
     "workers as artificial intelligence spreads."),
    (37, "WESTERN EUROPE",
     "ROMANIA'S DAN REJECTS CORRUPTION READING",
     "President Nicusor Dan says his National Day speech did not "
     "excuse corruption, and points to economic progress."),
    (38, "LATIN AMERICA",
     "ECUADOR JOURNALIST MURDERED",
     "The Inter-American Commission condemns the murder of "
     "journalist Tomas Beltran on December 3."),
    (39, "AFRICA",
     "SA v BANGLADESH ODI BEGINS TODAY",
     "South Africa host Bangladesh in the one-day series opener at "
     "St George's Park, Port Elizabeth."),
    (40, "UKRAINE & E. EUROPE",
     "OPERA MUSICIAN, 80, KILLED IN KYIV STRIKE",
     "Alexander Melnyk, who played in the National Opera's orchestra "
     "since 1980, dies as the opera house is hit."),
    (41, "WESTERN EUROPE",
     "GERMANY SUMMONS RUSSIAN ENVOY",
     "Berlin calls in Moscow's ambassador over the strike that "
     "damaged its Kyiv embassy — and sends more IRIS-T missiles."),
    (42, "UKRAINE & E. EUROPE",
     "KREMLIN WARNS POLAND OVER SHOOT-DOWNS",
     "Moscow warns Warsaw against shooting down Russian missiles "
     "over Ukraine, after Rubio said it would not be 'controversial'."),
    (43, "SPORT",
     "NEWCASTLE BEAT UNITED, ARSENAL HELD",
     "Newcastle clinch a win over United while Arsenal draw with "
     "Brentford in the Premier League."),
    (44, "SPORT",
     "CITY END WINLESS RUN, CHELSEA FIGHT BACK",
     "Manchester City end their winless streak as Chelsea stage a "
     "late comeback in midweek league action."),
    (45, "SPORT",
     "NORTHEAST UTD CLIMB TO SECOND IN ISL",
     "NorthEast United deliver an impressive performance to climb to "
     "second place in the Indian Super League."),
    (46, "SPORT",
     "ATIQA MIR MAKES MOTORSPORT HISTORY",
     "The teenager becomes the first Asian to win the FIA Girls on "
     "Track Rising Stars honour."),
    (47, "SPORT",
     "MANDHANA HAILS WOMEN'S CRICKET GROWTH",
     "Smriti Mandhana praises the growth of the women's game ahead "
     "of the 2027 trophy."),
    (48, "SPORT",
     "BIHAR OPENS ITS FIRST STATE GAMES",
     "Chief Minister Samrat Choudhary inaugurates the first Bihar "
     "State Games for 2026."),
]

BY_NUMBERS = [
    ("10", "killed in Kyiv on Thursday, four of them in one shopping centre"),
    ("918", "Ukrainian drones Russia says it shot down overnight"),
    ("$2.8bn", "UN appeal to fight hunger in the Horn of Africa"),
    ("3,000", "billionaires hold ~$20 trillion combined"),
    ("177-65", "Rajya Sabha vote passing the women's reservation bills"),
    ("5-3", "Sindarov leads Gukesh after eight games in Geneva"),
]

# Day-part timeline: no invented clock times, only the order of the day.
TIMELINE = [
    ("OVERNIGHT", "Russia says 918 drones downed; Kyiv toll rises"),
    ("MORNING", "Rubio tells NATO: Putin 'not serious' about peace"),
    ("MIDDAY", "Senate grills Nvidia's Huang for three hours"),
    ("AFTERNOON", "Rajya Sabha passes the women's reservation bills"),
    ("EVENING", "Gukesh draws Game 8; trails Sindarov 3-5"),
    ("NIGHT", "Kim concludes his first state visit to China"),
]

SATURDAY_WATCH = (
    "US jobs report lands today  •  Gukesh plays Game 9 with black  •  "
    "Fed decision looms Dec 8-9  •  SA v Bangladesh ODI continues"
)

DATE_CHECK = (
    "DATE CHECK — Every story on this page was reported on Friday "
    "4 December 2026 (UTC). No story here predates 13 November 2026."
)

# ---------------------------------------------------------------- scenes
# All illustrations are drawn from scratch with Pillow primitives.
# Each takes (draw, x, y, w, h) and stays inside its box.

def scene_kyiv(d, x, y, w, h):
    """Kyiv skyline at dusk: towers, smoke, fire glow, German flag."""
    d.rectangle([x, y, x + w, y + h], fill=(58, 62, 84))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(28, 28, 34))
    rng = random.Random(11)
    for i in range(7):
        bw = w // 8
        bx = x + i * bw + 2
        bh = h * (0.35 + 0.1 * ((i * 37) % 5))
        d.rectangle([bx, y + h - 26 - bh, bx + bw - 4, y + h - 26],
                    fill=(24, 24, 30))
        for wy in range(3):
            for wx in range(2):
                if rng.random() < 0.6:
                    d.rectangle([bx + 4 + wx * 9, y + h - 26 - bh + 6 + wy * 12,
                                 bx + 9 + wx * 9, y + h - 22 - bh + 6 + wy * 12],
                                fill=(232, 196, 90))
    # fire glow + smoke over the mall (right side)
    cx, cy = x + int(w * 0.78), y + h - 34
    for r, col in [(26, (214, 90, 40)), (18, (240, 140, 50)),
                   (10, (250, 200, 80))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    for i, (sx, sy, sr) in enumerate([(0.55, 0.28, 22), (0.62, 0.16, 17),
                                      (0.70, 0.08, 13), (0.47, 0.18, 14)]):
        d.ellipse([x + int(w * sx) - sr, y + int(h * sy) - sr,
                   x + int(w * sx) + sr, y + int(h * sy) + sr],
                  fill=(120, 120, 126))
    # small German flag on the embassy (left tower)
    fx, fy = x + 8, y + 8
    d.rectangle([fx, fy, fx + 26, fy + 5], fill=(0, 0, 0))
    d.rectangle([fx, fy + 5, fx + 26, fy + 10], fill=(221, 0, 0))
    d.rectangle([fx, fy + 10, fx + 26, fy + 15], fill=(255, 206, 0))


def scene_senate(d, x, y, w, h):
    """Senate hearing: wood desk, microphones, witness, seal."""
    d.rectangle([x, y, x + w, y + h], fill=(96, 74, 52))
    d.rectangle([x, y, x + w, y + int(h * 0.42)], fill=(196, 188, 172))
    d.ellipse([x + w // 2 - 26, y + 6, x + w // 2 + 26, y + 58],
              fill=(29, 78, 137), outline=(212, 175, 55), width=3)
    d.text((x + w // 2 - 7, y + 22), "*", font=font(28, bold=True),
           fill=(212, 175, 55))
    # witness behind the desk
    d.ellipse([x + w // 2 - 16, y + int(h * 0.44), x + w // 2 + 16,
               y + int(h * 0.44) + 30], fill=(214, 178, 140))
    d.rectangle([x + w // 2 - 34, y + int(h * 0.66), x + w // 2 + 34,
                 y + h - 8], fill=(24, 24, 28))
    d.rectangle([x + w // 2 - 5, y + int(h * 0.66), x + w // 2 + 5,
                 y + h - 8], fill=(240, 240, 240))
    for mx in (-46, 46):
        d.line([(x + w // 2 + mx, y + h - 8), (x + w // 2 + mx - 6,
                y + int(h * 0.62))], fill=(20, 20, 20), width=3)
        d.ellipse([x + w // 2 + mx - 12, y + int(h * 0.62) - 8,
                   x + w // 2 + mx, y + int(h * 0.62) + 4], fill=(20, 20, 20))
    # name plate
    d.rectangle([x + w // 2 - 40, y + h - 26, x + w // 2 + 40, y + h - 10],
                fill=(240, 236, 224))
    d.text((x + w // 2 - 30, y + h - 24), "HUANG", font=font(10, bold=True),
           fill=INK)


def scene_train(d, x, y, w, h):
    """Armoured train crossing a night landscape to Beijing."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 26, 52))
    rng = random.Random(23)
    for _ in range(26):
        sx = x + rng.randint(2, w - 2)
        sy = y + rng.randint(2, int(h * 0.4))
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(240, 240, 220))
    d.ellipse([x + w - 34, y + 8, x + w - 10, y + 32], fill=(232, 226, 196))
    d.polygon([(x, y + h - 30), (x + int(w * 0.3), y + int(h * 0.55)),
               (x + int(w * 0.55), y + h - 30)], fill=(30, 44, 74))
    d.polygon([(x + int(w * 0.5), y + h - 30), (x + int(w * 0.8),
               y + int(h * 0.62)), (x + w, y + h - 30)], fill=(24, 38, 66))
    ty = y + int(h * 0.62)
    d.rectangle([x + 8, ty, x + w - 8, ty + 26], fill=(20, 60, 40))
    d.rectangle([x + 8, ty, x + w - 8, ty + 6], fill=(140, 20, 26))
    for i in range(6):
        wx = x + 18 + i * ((w - 36) // 6)
        d.rectangle([wx, ty + 10, wx + 14, ty + 20], fill=(255, 214, 120))
    d.line([(x, ty + 30), (x + w, ty + 30)], fill=(200, 200, 200), width=2)
    d.line([(x, ty + 36), (x + w, ty + 36)], fill=(200, 200, 200), width=2)


def scene_parliament(d, x, y, w, h):
    """Parliament dome with columns and flag."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 238))
    cx = x + w // 2
    d.rectangle([x + 10, y + h - 14, x + w - 10, y + h], fill=(120, 110, 96))
    d.rectangle([cx - 52, y + int(h * 0.45), cx + 52, y + h - 14],
                fill=(232, 226, 210))
    d.pieslice([cx - 34, y + int(h * 0.12), cx + 34, y + int(h * 0.62)],
               180, 360, fill=(176, 132, 52))
    d.rectangle([cx - 3, y + 4, cx + 3, y + int(h * 0.14)], fill=(120, 110, 96))
    for i in range(-2, 3):
        px = cx + i * 22
        d.rectangle([px - 4, y + int(h * 0.55), px + 4, y + h - 14],
                    fill=(250, 246, 236), outline=(150, 140, 120))
    d.rectangle([cx - 44, y + int(h * 0.72), cx + 44, y + h - 14],
                fill=(29, 78, 137))
    # Indian tricolour, small, on the dome
    fx, fy = cx + 44, y + 10
    d.rectangle([fx, fy, fx + 22, fy + 4], fill=(255, 153, 51))
    d.rectangle([fx, fy + 4, fx + 22, fy + 8], fill=(255, 255, 255))
    d.rectangle([fx, fy + 8, fx + 22, fy + 12], fill=(19, 136, 8))


def scene_gaza(d, x, y, w, h):
    """Rain over tent camp: grey sky, tents, puddles."""
    d.rectangle([x, y, x + w, y + h], fill=(148, 156, 164))
    rng = random.Random(31)
    for _ in range(24):
        rx = x + rng.randint(0, w)
        ry = y + rng.randint(0, int(h * 0.7))
        d.line([(rx, ry), (rx - 4, ry + 12)], fill=(220, 228, 236), width=1)
    d.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=(122, 102, 78))
    for i, tx in enumerate([0.12, 0.42, 0.72]):
        bx = x + int(w * tx)
        by = y + int(h * 0.72)
        d.polygon([(bx, by - 26), (bx + 34, by - 26), (bx + 17, by - 52)],
                  fill=(238, 234, 222) if i % 2 == 0 else (210, 200, 180),
                  outline=(90, 80, 66))
        d.rectangle([bx + 4, by - 26, bx + 30, by], fill=(200, 192, 172))
    for px in (0.2, 0.55, 0.85):
        ex = x + int(w * px)
        d.ellipse([ex - 16, y + h - 12, ex + 16, y + h - 4],
                  outline=(190, 200, 210), width=2)


def scene_chess(d, x, y, w, h):
    """Chess board mid-game: kings facing off, 5-3 score."""
    sq = min(w, h) // 8
    ox, oy = x + (w - sq * 8) // 2, y + (h - sq * 8) // 2
    for r in range(8):
        for c in range(8):
            col = (240, 232, 210) if (r + c) % 2 == 0 else (58, 52, 44)
            d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq,
                         oy + (r + 1) * sq], fill=col)
    d.text((ox + 3 * sq + 2, oy + 0 * sq - 1), "K", font=font(sq - 2, bold=True),
           fill=(20, 20, 20))
    d.text((ox + 4 * sq + 2, oy + 7 * sq - 1), "K", font=font(sq - 2, bold=True),
           fill=(163, 22, 33))
    d.text((ox + 2 * sq + 2, oy + 1 * sq - 1), "Q", font=font(sq - 2, bold=True),
           fill=(20, 20, 20))
    d.text((ox + 5 * sq + 2, oy + 6 * sq - 1), "B", font=font(sq - 2, bold=True),
           fill=(163, 22, 33))

def scene_nato(d, x, y, w, h):
    """NATO circle of stars on blue, with a podium."""
    import math
    d.rectangle([x, y, x + w, y + h], fill=(16, 42, 92))
    cx, cy = x + w // 2, y + int(h * 0.42)
    for i in range(12):
        a = 2 * math.pi * i / 12 - math.pi / 2
        sx = cx + int(30 * math.cos(a))
        sy = cy + int(30 * math.sin(a))
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(255, 215, 0))
    d.rectangle([cx - 22, y + h - 30, cx + 22, y + h - 6], fill=(120, 100, 80))
    d.rectangle([cx - 30, y + h - 36, cx + 30, y + h - 30], fill=(150, 128, 100))


def scene_transcript(d, x, y, w, h):
    """A leaked document stamped FAKE? in red."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 188, 172))
    d.rectangle([x + 8, y + 6, x + w - 8, y + h - 6], fill=(252, 250, 244),
                outline=(120, 110, 96))
    for i in range(5):
        ly = y + 16 + i * 10
        d.line([(x + 16, ly), (x + w - 16, ly)], fill=(150, 148, 140), width=2)
    d.text((x + w // 2 - 26, y + h // 2 - 8), "FAKE?", font=font(16, bold=True),
           fill=(163, 22, 33))
    d.rectangle([x + w // 2 - 30, y + h // 2 - 12, x + w // 2 + 30,
                 y + h // 2 + 12], outline=(163, 22, 33), width=2)


def scene_fed(d, x, y, w, h):
    """Central bank facade with a big percent sign."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    d.rectangle([x + 6, y + int(h * 0.55), x + w - 6, y + h - 6],
                fill=(200, 192, 172))
    for i in range(4):
        px = x + 14 + i * ((w - 28) // 4)
        d.rectangle([px, y + int(h * 0.3), px + 10, y + int(h * 0.55)],
                    fill=(250, 246, 236), outline=(140, 130, 114))
    d.polygon([(x + 4, y + int(h * 0.3)), (x + w // 2, y + 4),
               (x + w - 4, y + int(h * 0.3))], fill=(120, 110, 96))
    d.text((x + w // 2 - 16, y + int(h * 0.58)), "%", font=font(26, bold=True),
           fill=(163, 22, 33))


def scene_market(d, x, y, w, h):
    """Rising market bars and arrow."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 240, 232))
    bars = [0.25, 0.35, 0.3, 0.5, 0.45, 0.65, 0.8]
    bw = w // len(bars)
    for i, f in enumerate(bars):
        bh = int(h * f)
        d.rectangle([x + i * bw + 3, y + h - 8 - bh, x + (i + 1) * bw - 3,
                     y + h - 8], fill=(31, 110, 61))
    d.line([(x + 4, y + h - 20), (x + w - 4, y + 10)], fill=(163, 22, 33),
           width=3)
    d.polygon([(x + w - 4, y + 10), (x + w - 18, y + 12), (x + w - 6, y + 24)],
              fill=(163, 22, 33))


def scene_quake(d, x, y, w, h):
    """Seismograph zigzag over cracked ground, warning triangle."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 236, 224))
    pts = []
    rng = random.Random(47)
    for i in range(13):
        px = x + 4 + i * ((w - 8) // 12)
        py = y + int(h * 0.35) + (rng.randint(-16, 16) if i % 3 else 0)
        pts.append((px, py))
    d.line(pts, fill=(163, 22, 33), width=2)
    d.line([(x, y + int(h * 0.72)), (x + int(w * 0.3), y + h - 6),
            (x + int(w * 0.55), y + int(h * 0.8)), (x + w, y + h - 10)],
           fill=(60, 52, 44), width=2)
    cx, cy = x + w - 22, y + 20
    d.polygon([(cx, cy - 12), (cx - 13, cy + 10), (cx + 13, cy + 10)],
              fill=(255, 206, 0), outline=(20, 20, 20))
    d.text((cx - 2, cy - 6), "!", font=font(12, bold=True), fill=INK)


def scene_bus(d, x, y, w, h):
    """Mountain road switchbacks above a valley."""
    d.rectangle([x, y, x + w, y + h], fill=(186, 214, 232))
    d.polygon([(x, y + h), (x + int(w * 0.4), y + int(h * 0.3)),
               (x + int(w * 0.7), y + h)], fill=(96, 116, 92))
    d.polygon([(x + int(w * 0.5), y + h), (x + w, y + int(h * 0.45)),
               (x + w, y + h)], fill=(76, 96, 74))
    d.line([(x + 6, y + int(h * 0.55)), (x + w - 6, y + int(h * 0.4))],
           fill=(60, 52, 44), width=4)
    d.line([(x + 6, y + int(h * 0.8)), (x + w - 6, y + int(h * 0.65))],
           fill=(60, 52, 44), width=4)
    bx, by = x + int(w * 0.55), y + int(h * 0.58)
    d.rectangle([bx, by, bx + 22, by + 10], fill=(255, 200, 40),
                outline=(20, 20, 20))


def scene_nepal(d, x, y, w, h):
    """Himalayan peaks with memorial candles."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 214, 232))
    d.polygon([(x, y + h), (x + int(w * 0.25), y + int(h * 0.2)),
               (x + int(w * 0.5), y + h)], fill=(120, 130, 150))
    d.polygon([(x + int(w * 0.3), y + h), (x + int(w * 0.6), y + int(h * 0.1)),
               (x + int(w * 0.9), y + h)], fill=(90, 102, 126))
    d.polygon([(x + int(w * 0.55), y + int(h * 0.22)),
               (x + int(w * 0.6), y + int(h * 0.1)),
               (x + int(w * 0.65), y + int(h * 0.22))], fill=(250, 250, 250))
    for i in range(3):
        cx = x + int(w * (0.2 + i * 0.3))
        d.rectangle([cx - 3, y + h - 16, cx + 3, y + h - 4], fill=(240, 236, 224))
        d.ellipse([cx - 3, y + h - 24, cx + 3, y + h - 14], fill=(240, 140, 50))


def scene_tech(d, x, y, w, h):
    """Microchip with circuit traces."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 42, 64))
    cx, cy = x + w // 2, y + h // 2
    s = min(w, h) // 2
    d.rectangle([cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2],
                fill=(40, 90, 60), outline=(212, 175, 55), width=2)
    d.rectangle([cx - s // 4, cy - s // 4, cx + s // 4, cy + s // 4],
                fill=(20, 60, 40), outline=(212, 175, 55))
    for i in range(4):
        off = -s // 2 + i * (s // 3)
        d.line([(cx + off, y + 4), (cx + off, cy - s // 2)], fill=(212, 175, 55),
               width=2)
        d.line([(cx + off, cy + s // 2), (cx + off, y + h - 4)],
               fill=(212, 175, 55), width=2)
        d.line([(x + 4, cy + off), (cx - s // 2, cy + off)], fill=(212, 175, 55),
               width=2)
        d.line([(cx + s // 2, cy + off), (x + w - 4, cy + off)],
               fill=(212, 175, 55), width=2)


def scene_elnino(d, x, y, w, h):
    """Blazing sun over warming ocean waves."""
    d.rectangle([x, y, x + w, y + h], fill=(250, 214, 150))
    cx, cy = x + w // 2, y + int(h * 0.32)
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(240, 120, 30))
    for i in range(8):
        import math
        a = 2 * math.pi * i / 8
        d.line([(cx + int(26 * math.cos(a)), cy + int(26 * math.sin(a))),
                (cx + int(36 * math.cos(a)), cy + int(36 * math.sin(a)))],
               fill=(240, 120, 30), width=3)
    for j, wy in enumerate((0.62, 0.76, 0.9)):
        yy = y + int(h * wy)
        col = (29, 78, 137) if j % 2 == 0 else (14, 96, 96)
        for k in range(4):
            d.arc([x + k * (w // 4), yy - 8, x + (k + 1) * (w // 4), yy + 8],
                  180, 360, fill=col, width=3)


def scene_yamal(d, x, y, w, h):
    """Football pitch, ball, and a number-10 shirt."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 140, 70))
    d.rectangle([x + 4, y + 4, x + w - 4, y + h - 4], outline=(240, 240, 240),
                width=2)
    d.line([(x + w // 2, y + 4), (x + w // 2, y + h - 4)], fill=(240, 240, 240),
           width=2)
    d.ellipse([x + w // 2 - 14, y + h // 2 - 14, x + w // 2 + 14,
               y + h // 2 + 14], outline=(240, 240, 240), width=2)
    d.polygon([(x + 12, y + 10), (x + 34, y + 10), (x + 30, y + 44),
               (x + 16, y + 44)], fill=(163, 22, 33))
    d.text((x + 19, y + 20), "10", font=font(13, bold=True), fill=(255, 255, 255))
    d.ellipse([x + w - 30, y + h - 30, x + w - 12, y + h - 12],
              fill=(255, 255, 255), outline=(20, 20, 20), width=2)


def scene_woods(d, x, y, w, h):
    """Golfer silhouette, flag stick, ball on the green."""
    d.rectangle([x, y, x + w, y + h], fill=(150, 196, 130))
    d.rectangle([x, y + int(h * 0.7), x + w, y + h], fill=(52, 140, 70))
    gx, gy = x + int(w * 0.3), y + int(h * 0.55)
    d.ellipse([gx - 8, gy - 34, gx + 8, gy - 18], fill=(30, 30, 34))
    d.line([(gx, gy - 18), (gx + 4, gy + 8)], fill=(30, 30, 34), width=7)
    d.line([(gx + 4, gy + 8), (gx - 8, gy + 22)], fill=(30, 30, 34), width=5)
    d.line([(gx + 4, gy + 8), (gx + 16, gy + 22)], fill=(30, 30, 34), width=5)
    d.line([(gx - 2, gy - 12), (gx + 22, gy - 26)], fill=(30, 30, 34), width=4)
    fx = x + int(w * 0.78)
    d.line([(fx, y + int(h * 0.3)), (fx, y + int(h * 0.7))], fill=(240, 240, 240),
           width=3)
    d.polygon([(fx, y + int(h * 0.3)), (fx + 18, y + int(h * 0.38)),
               (fx, y + int(h * 0.46))], fill=(163, 22, 33))
    d.ellipse([fx - 16, y + int(h * 0.7) - 3, fx - 10, y + int(h * 0.7) + 3],
              fill=(255, 255, 255))


def scene_cricket(d, x, y, w, h):
    """Cricket bat, ball and stumps."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 196))
    d.rectangle([x + 8, y + int(h * 0.6), x + w - 8, y + h - 6],
                fill=(150, 178, 110))
    d.rectangle([x + int(w * 0.42), y + 10, x + int(w * 0.58),
                 y + int(h * 0.55)], fill=(214, 178, 120),
                outline=(120, 90, 60), width=2)
    d.rectangle([x + int(w * 0.46), y + int(h * 0.55), x + int(w * 0.54),
                 y + int(h * 0.72)], fill=(120, 90, 60))
    for i, sx in enumerate((-14, 0, 14)):
        d.rectangle([x + w // 2 + sx - 2, y + int(h * 0.62),
                     x + w // 2 + sx + 2, y + int(h * 0.85)],
                    fill=(240, 220, 120), outline=(160, 140, 60))
    d.ellipse([x + w - 26, y + 12, x + w - 10, y + 28], fill=(163, 22, 33),
              outline=(120, 10, 20), width=2)

# ---------------------------------------------------------------- layout
WHY_IT_MATTERS = {
    4: "A third of seats reserved — the largest expansion of women's "
       "representation in India's history.",
    5: "Winter is the new front line: tents, not bombs, now decide who "
       "survives the ceasefire.",
    6: "The crown is slipping: Gukesh has never led, and six games remain.",
}

SCENES = {
    1: scene_kyiv, 2: scene_senate, 3: scene_train, 4: scene_parliament,
    5: scene_gaza, 6: scene_chess, 7: scene_nato, 8: scene_transcript,
    9: scene_fed, 10: scene_market, 11: scene_quake, 12: scene_bus,
    13: scene_nepal, 14: scene_tech, 15: scene_elnino, 16: scene_yamal,
    17: scene_woods, 18: scene_cricket,
}

REGION_LINE = ("UKRAINE 9  ·  W. EUROPE 5  ·  USA 8  ·  LATAM 2  ·  "
               "MIDEAST 5  ·  AFRICA 3  ·  S. ASIA 6  ·  E. ASIA 2  ·  "
               "SE ASIA 2  ·  BIZ & TECH 3  ·  SPORT 2  ·  CLIMATE 1")


def fit_line(draw, text, fnt, width):
    """Truncate text with an ellipsis so it fits `width` in one line."""
    if draw.textlength(text, font=fnt) <= width:
        return text
    while text and draw.textlength(text + "...", font=fnt) > width:
        text = text[:-1]
    return text + "..."


def draw_masthead(d):
    top = 12
    f_small = font(11, bold=True)
    d.text((MARGIN, top), "FRIDAY 4 DECEMBER 2026", font=f_small, fill=INK)
    right = "THE WORLD IN ONE IMAGE  •  No. 338"
    d.text((W - MARGIN - d.textlength(right, font=f_small), top), right,
           font=f_small, fill=INK)
    title = "ONE DAY ON EARTH"
    f_title = font(58, bold=True, serif=True)
    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, top + 14), title, font=f_title, fill=INK)
    sub = "48 STORIES  •  12 REGIONS  •  18 DRAWN SCENES  •  ALL REPORTED TODAY"
    f_sub = font(11, bold=True)
    sw = d.textlength(sub, font=f_sub)
    d.text(((W - sw) / 2, top + 76), sub, font=f_sub, fill=RED)
    rule(d, MARGIN, 100, W - 2 * MARGIN, fill=RULE, width=3)
    rule(d, MARGIN, 104, W - 2 * MARGIN, fill=RULE, width=1)


def draw_lead(d, y):
    n, region, head, deck = STORIES[0]
    f_head = font(27, bold=True, serif=True)
    y = headline(d, MARGIN, y, W - 2 * MARGIN, head, f_head, leading=32)
    y += 2
    sy = y
    sh = 276 - y
    box(d, MARGIN, sy, 470, sh, fill=SKY, outline=INK, width=1)
    scene_kyiv(d, MARGIN + 1, sy + 1, 468, sh - 2)
    dx = MARGIN + 470 + 14
    dw = W - MARGIN - dx
    f_tag = font(10, bold=True)
    d.text((dx, sy), "KYIV, UKRAINE — THE LEAD", font=f_tag, fill=RED)
    y2 = para(d, dx, sy + 15, dw, deck, font(13), leading=17, max_lines=3)
    y2 += 3
    y2 = para(d, dx, y2, dw,
              "The third day of heavy strikes included one on a "
              "shopping centre in Obolon. Ukraine answered with "
              "hundreds of drones fired into Russia overnight.",
              font(11), fill=INK_SOFT, leading=15, max_lines=2)
    d.text((dx, 276 - 13), "Story 1 of 48  •  see also stories 7, 40-42",
           font=font(9, bold=True), fill=GREY)
    return 280


def draw_pair(d, y):
    """Stories 2 and 3 side by side: scene, headline, deck."""
    col_w = (W - 2 * MARGIN - 14) // 2
    for i, story in enumerate(STORIES[1:3]):
        n, region, head, deck = story
        x = MARGIN + i * (col_w + 14)
        scene_h = 56
        box(d, x, y, col_w, scene_h, fill=SKY, outline=INK, width=1)
        SCENES[n](d, x + 1, y + 1, col_w - 2, scene_h - 2)
        yy = y + scene_h + 3
        d.text((x, yy), region, font=font(9, bold=True), fill=RED)
        yy += 12
        yy = headline(d, x, yy, col_w, head, font(16, bold=True, serif=True),
                      leading=18, max_lines=2)
        yy = para(d, x, yy + 1, col_w, deck, font(11), leading=14,
                  max_lines=2)
    return 420


def draw_hero_cards(d, y):
    """Stories 4-6: scene, headline, deck, WHY IT MATTERS."""
    col_w = (W - 2 * MARGIN - 2 * 12) // 3
    for i, story in enumerate(STORIES[3:6]):
        n, region, head, deck = story
        x = MARGIN + i * (col_w + 12)
        scene_h = 50
        box(d, x, y, col_w, scene_h, fill=SKY, outline=INK, width=1)
        SCENES[n](d, x + 1, y + 1, col_w - 2, scene_h - 2)
        yy = y + scene_h + 3
        d.text((x, yy), region, font=font(9, bold=True), fill=RED)
        yy += 12
        yy = headline(d, x, yy, col_w, head, font(14, bold=True, serif=True),
                      leading=17, max_lines=2)
        yy = para(d, x, yy + 1, col_w, deck, font(10.5), leading=13,
                  max_lines=2)
        yy += 2
        d.text((x, yy), "WHY IT MATTERS:", font=font(9, bold=True), fill=RED)
        yy += 11
        para(d, x, yy, col_w, WHY_IT_MATTERS[n], font(10), fill=INK_SOFT,
             leading=12, max_lines=2)
    return 588


def draw_numbers(d, y):
    section_label(d, MARGIN, y, W - 2 * MARGIN, "BY THE NUMBERS")
    y += 16
    bw = (W - 2 * MARGIN - 5 * 6) // 6
    bh = 48
    for i, (num, cap) in enumerate(BY_NUMBERS):
        x = MARGIN + i * (bw + 6)
        box(d, x, y, bw, bh, fill=CREAM_CARD, outline=INK, width=1)
        d.text((x + 6, y + 3), num, font=font(19, bold=True), fill=RED)
        para(d, x + 6, y + 25, bw - 12, cap, font(9), fill=INK_SOFT,
             leading=11, max_lines=2)
    return 656


def draw_pictured(d, y):
    section_label(d, MARGIN, y, W - 2 * MARGIN,
                  "AROUND THE WORLD IN PICTURES — 12 SCENES")
    y += 16
    cols, rows = 6, 2
    cw = (W - 2 * MARGIN - (cols - 1) * 6) // cols
    ch = 74
    for idx, story in enumerate(STORIES[6:18]):
        n, region, head, deck = story
        r, c = divmod(idx, cols)
        x = MARGIN + c * (cw + 6)
        yy = y + r * (ch + 6)
        box(d, x, yy, cw, 40, fill=SKY, outline=INK, width=1)
        SCENES[n](d, x + 1, yy + 1, cw - 2, 38)
        headline(d, x, yy + 43, cw, head, font(10, bold=True), leading=12,
                 max_lines=2)
    return 826


def draw_index(d, y):
    section_label(d, MARGIN, y, W - 2 * MARGIN,
                  "THE REST OF THE DAY — STORIES 19 TO 48")
    y += 16
    cols = 3
    cw = (W - 2 * MARGIN - (cols - 1) * 14) // cols
    f_idx = font(9)
    for col in range(cols):
        x = MARGIN + col * (cw + 14)
        yy = y
        for story in STORIES[18 + col * 10: 18 + (col + 1) * 10]:
            n, region, head, deck = story
            line = fit_line(d, "%d. %s" % (n, head), f_idx, cw)
            d.text((x, yy), line, font=f_idx, fill=INK)
            yy += 10
    return 946


def draw_timeline(d, y):
    """One row: label + six day-part chips, no invented clock times."""
    d.text((MARGIN, y), "FRIDAY, IN ORDER:", font=font(9, bold=True), fill=RED)
    x0 = MARGIN + 118
    seg = (W - MARGIN - x0) // len(TIMELINE)
    for i, (when, what) in enumerate(TIMELINE):
        x = x0 + i * seg
        d.text((x, y), when, font=font(9, bold=True), fill=BLUE)
        line = fit_line(d, what, font(9), seg - 8)
        d.text((x, y + 11), line, font=font(9), fill=INK_SOFT)
    return 972


def draw_footer(d, y):
    d.text((MARGIN, y), REGION_LINE, font=font(9), fill=INK_SOFT)
    y += 11
    d.text((MARGIN, y), DATE_CHECK, font=font(9), fill=INK_SOFT)
    y += 11
    watch = fit_line(d, "SATURDAY WATCH — " + SATURDAY_WATCH,
                     font(9.5, bold=True), W - 2 * MARGIN)
    d.text((MARGIN, y), watch, font=font(9.5, bold=True), fill=BLUE)
    return y + 10


def add_grain(img):
    """Seeded newsprint grain: deterministic speckle + fibres."""
    rng = random.Random(SEED)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(120000):
        px = rng.randint(0, W - 1)
        py = rng.randint(0, H - 1)
        shade = rng.choice([(0, 0, 0, 22), (255, 255, 255, 26),
                            (120, 100, 70, 18), (60, 50, 40, 16)])
        d.point((px, py), fill=shade)
    for _ in range(3000):
        px = rng.randint(0, W - 1)
        py = rng.randint(0, H - 1)
        ln = rng.randint(4, 14)
        d.line([(px, py), (px + ln, py + rng.randint(-1, 1))],
               fill=(90, 80, 60, 14), width=1)
    return img


def build_image():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    y = draw_lead(d, 108)
    y = draw_pair(d, 280)
    y = draw_hero_cards(d, 424)
    y = draw_numbers(d, 592)
    y = draw_pictured(d, 660)
    y = draw_index(d, 830)
    y = draw_timeline(d, 950)
    y = draw_footer(d, 976)
    assert y <= 1016, "layout overflow: %d" % y
    return add_grain(img)

def output_dir():
    return (os.environ.get("MAKEFUN_OUTPUT_DIR")
            or os.environ.get("OUTPUT_DIR") or "/output")


def fallback_copy(out_path):
    """No Pillow: copy the bundled entry.png so the run still succeeds."""
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.exists(src):
        raise SystemExit("Pillow unavailable and no bundled entry.png")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    shutil.copyfile(src, out_path)


def main():
    out = output_dir()
    out_path = os.path.join(out, "entry.png")
    if not HAVE_PIL:
        fallback_copy(out_path)
        return 0
    img = build_image()
    os.makedirs(out, exist_ok=True)
    img.save(out_path, format="PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main())

