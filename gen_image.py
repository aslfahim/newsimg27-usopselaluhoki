#!/usr/bin/env python3
"""POP! The World in One Day - 27 November 2026.

Pop-art poster summing up Friday 27 November 2026 world news:
a starburst lead panel (Kuwait drone strike) plus 37 more stories
across 6 continents and science, drawn with PIL only.
Writes entry.png (1024x1024) to $MAKEFUN_OUTPUT_DIR (default: output).
"""
import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

RED = (227, 6, 19)
YELLOW = (255, 213, 0)
BLUE = (27, 79, 188)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
INK = (20, 20, 20)
DOT = (232, 190, 0)

BOLD_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
REG_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def font(paths, size):
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default(size=size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning list of lines fitting max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def starburst(draw, cx, cy, rx, ry, points, fill, outline, width):
    pts = []
    for i in range(points * 2):
        ang = math.pi * i / points - math.pi / 2
        r = 1.0 if i % 2 == 0 else 0.86
        pts.append((cx + rx * r * math.cos(ang), cy + ry * r * math.sin(ang)))
    draw.polygon(pts, fill=fill, outline=outline, width=width)
    return pts


def halftone(draw, x0, y0, x1, y1, step=26, r=2, color=DOT):
    y = y0 + step // 2
    row = 0
    while y < y1:
        x = x0 + step // 2 + (step // 2 if row % 2 else 0)
        while x < x1:
            draw.ellipse([x - r, y - r, x + r, y + r], fill=color)
            x += step
        y += step
        row += 1


# (headline, summary) per story. All 38 CORE stories, 27 Nov 2026.
LEAD = (
    "TWO ITALIANS KILLED IN IRANIAN DRONE STRIKE IN KUWAIT",
    "Iran denies responsibility after the attack in Kuwait kills two Italian nationals.",
)

SECTIONS = [
    ("NORTH AMERICA", BLUE, [
        ("Nor'easter batters US East Coast",
         "Thanksgiving storm cuts power to 250,000+ from New Jersey to North Carolina."),
        ("Judge: FCC violated ABC's free speech",
         "Court rules the regulator overstepped in its action against ABC."),
        ("Trump: ask Putin to \u201cpull back\u201d",
         "Trump urged Putin to ease aggression in Europe; Zelensky questions US focus."),
        ("Musk: two SpaceX shares for every US child",
         "Elon Musk says every child in the US will get two SpaceX shares."),
        ("US Army blows up explosives stockpile",
         "Army declares success detonating a lead-based explosives stockpile in Iowa."),
        ("Apple enters the AI agent race",
         "Apple takes on OpenAI, Anthropic and Meta with its own AI agents."),
    ]),
    ("EUROPE", RED, [
        ("UK net migration lowest since 1997",
         "Net migration falls to its lowest since 1997, excluding the pandemic."),
        ("Depardieu to stand trial for alleged rape",
         "French court orders the actor to stand trial over an alleged 2018 rape."),
        ("Tanker capsizes off Ibiza, one dead",
         "Diesel tanker carrying up to 7,000 tonnes capsizes near Ibiza, killing one."),
        ("Lille hand Bayern first defeat, 2\u20131",
         "LOSC Lille end Bayern Munich's unbeaten season with a 2\u20131 win."),
        ("EU leaders weigh Ukraine aid",
         "Leaders discuss financial assistance for Ukraine amid security and economy fears."),
        ("UK to pay fee to deliver EU deals",
         "Britain agrees to pay a \u201cparticipation\u201d fee to unlock EU agreements."),
        ("France's mainstream faces vote debacle",
         "No clear presidential candidate as France's political centre risks a rout."),
    ]),
    ("MIDDLE EAST", BLUE, [
        ("Hamas weighs reply as Israel kills 10 in Gaza",
         "Hamas considers its response after Israeli strikes kill 10 people in Gaza."),
        ("Shin Bet \u2018tortures for confessions\u2019",
         "Israeli rights group says Shin Bet tortures Palestinians as death penalty looms."),
        ("Iraq blocks two Kurdistan crossings",
         "Iraq shuts border crossings in the Kurdistan region next to Syria and Iran."),
    ]),
    ("AFRICA", RED, [
        ("300+ Russians killed backing Mali junta",
         "More than 300 Russians killed as Moscow supports Mali's junta."),
        ("Ramaphosa wins court bid",
         "South Africa's president overturns an impeachment report in court."),
        ("DRC Ebola passes 12,000 cases",
         "Epidemic crosses 12,000 confirmed cases and more than 5,900 deaths."),
    ]),
    ("ASIA", RED, [
        ("Marathon draw in World Chess, Game 3",
         "Gukesh and Sindarov draw a marathon Game 3; the match stands 1.5\u20131.5."),
        ("Kim vows more nuclear weapons",
         "North Korea's Kim pledges a bigger arsenal after ignoring Trump's overture."),
        ("Massive fire at Bangkok oil refinery",
         "Blaze leaves several injured; Bangchak shuts all refinery units."),
        ("India court: judge must sit on PMLA bench",
         "Supreme Court says a judicial member must confirm PMLA attachments."),
        ("India court quashes Anand Mohan release",
         "Supreme Court voids the premature release of former MP Anand Mohan."),
        ("India approves \u20b911,000-crore factory push",
         "Cabinet backs a scheme to boost domestic construction-equipment making."),
        ("Sri Lanka A reach Rising Stars final",
         "Sri Lanka A beat India A to reach the Asia Cup Rising Stars final."),
        ("India\u2013China border \u2018generally stable\u2019",
         "China says the situation along the border areas remains generally stable."),
        ("Politician hosts 400,000-guest wedding",
         "Indian politician facing murder charges hosts a wedding for 400,000 guests."),
        ("Mecca-alliance talks open in Islamabad",
         "Pakistan, Saudi Arabia and Turkey meet in Islamabad, 27\u201328 Nov."),
    ]),
    ("SOUTH AMERICA", BLUE, [
        ("US, Qatar to help Venezuela clear arrears",
         "Bridge loans to help Venezuela clear regional development-bank arrears."),
        ("Argentina Senate suspends 2027 primaries",
         "Senate suspends primaries; Congress bars central-bank funding of government."),
    ]),
    ("OCEANIA", RED, [
        ("NZ final results: slim coalition majority",
         "Final election results revealed; ~400,000 special votes decide a slim majority."),
        ("Barrett to captain All Blacks first time",
         "Geordie Barrett captains the All Blacks for the first time vs England on Sunday."),
        ("Sinner out of Australian Open 2027",
         "Jannik Sinner withdraws from the 2027 Australian Open with a knee injury."),
        ("NZ v India 2nd Test starts in Christchurch",
         "Second Test begins; Gurnoor Brar makes his Test debut for India."),
        ("Black Friday warning in NZ",
         "One in three NZ retailers raising prices; half of tracked goods cheaper elsewhere."),
    ]),
    ("SCIENCE", BLUE, [
        ("Hints of a giant planet beyond Neptune",
         "New astronomical evidence raises the possibility of a giant planet beyond Neptune."),
    ]),
]

LEFT = SECTIONS[:4]   # NA 6, Europe 7, Middle East 3, Africa 3 = 19
RIGHT = SECTIONS[4:]  # Asia 10, S. America 2, Oceania 5, Science 1 = 18


def draw_section_header(draw, x, y, w, color, label, count):
    f = font(BOLD_PATHS, 14)
    # speech bubble: rounded rect + tail
    bh = 24
    draw.rounded_rectangle([x, y, x + w, y + bh], radius=8, fill=color,
                           outline=BLACK, width=3)
    draw.polygon([(x + 18, y + bh - 1), (x + 30, y + bh - 1),
                  (x + 20, y + bh + 8)], fill=color, outline=BLACK)
    draw.line([(x + 18, y + bh - 1), (x + 20, y + bh + 8)], fill=BLACK, width=3)
    draw.line([(x + 30, y + bh - 1), (x + 20, y + bh + 8)], fill=BLACK, width=3)
    draw.text((x + 12, y + 4), f"{label}  \u2605 {count} STORIES",
              font=f, fill=WHITE)
    return y + bh + 10


def draw_column(draw, sections, x, y_top, y_bottom, w, hf_size, sf_size):
    hf = font(BOLD_PATHS, hf_size)
    sf = font(REG_PATHS, sf_size)
    y = y_top
    for label, color, stories in sections:
        y = draw_section_header(draw, x, y, w, color, label, len(stories))
        for head, summ in stories:
            hl = wrap(draw, head, hf, w - 8)
            sl = wrap(draw, summ, sf, w - 8)
            for ln in hl:
                draw.text((x + 4, y), ln, font=hf, fill=INK)
                y += hf_size + 2
            for ln in sl:
                draw.text((x + 4, y), ln, font=sf, fill=(40, 40, 40))
                y += sf_size + 2
            y += 2
    return y


def build():
    img = Image.new("RGB", (W, H), YELLOW)
    d = ImageDraw.Draw(img)

    # halftone field
    halftone(d, 0, 122, W, 290, step=30, r=2)
    halftone(d, 0, 990, W, H, step=30, r=2)

    # masthead
    d.rectangle([0, 0, W, 80], fill=RED)
    d.rectangle([0, 80, W, 84], fill=BLACK)
    tf = font(BOLD_PATHS, 48)
    title = "POP! THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 12), title, font=tf, fill=WHITE,
           stroke_width=2, stroke_fill=BLACK)
    # date strip
    d.rectangle([0, 84, W, 114], fill=WHITE)
    d.rectangle([0, 114, W, 118], fill=BLACK)
    df = font(BOLD_PATHS, 20)
    date = "FRIDAY 27 NOVEMBER 2026"
    dw = d.textlength(date, font=df)
    d.text(((W - dw) / 2, 89), date, font=df, fill=BLACK)

    # lead starburst
    starburst(d, 512, 206, 490, 90, 24, WHITE, BLACK, 5)
    kf = font(BOLD_PATHS, 15)
    kick = "\u2605 TOP STORY \u2605"
    kw = d.textlength(kick, font=kf)
    d.text(((W - kw) / 2, 142), kick, font=kf, fill=RED)
    lf = font(BOLD_PATHS, 22)
    lines = wrap(d, LEAD[0], lf, 640)
    y = 166
    for ln in lines:
        lw = d.textlength(ln, font=lf)
        d.text(((W - lw) / 2, y), ln, font=lf, fill=INK)
        y += 26
    sf = font(REG_PATHS, 16)
    slines = wrap(d, LEAD[1], sf, 780)
    for ln in slines:
        lw = d.textlength(ln, font=sf)
        d.text(((W - lw) / 2, y), ln, font=sf, fill=(40, 40, 40))
        y += 20

    # body columns
    y_end = draw_column(d, LEFT, 16, 304, 996, 476, 12, 10)
    y_end2 = draw_column(d, RIGHT, 532, 304, 996, 476, 12, 10)
    assert max(y_end, y_end2) <= 998, f"column overflow: {y_end} {y_end2}"

    # footer
    d.rectangle([0, 1000, W, H], fill=BLACK)
    ff = font(BOLD_PATHS, 14)
    foot = "ALL 38 STORIES REPORTED ON 27 NOVEMBER 2026  \u2022  POP! THE WORLD IN ONE DAY"
    fw = d.textlength(foot, font=ff)
    d.text(((W - fw) / 2, 1005), foot, font=ff, fill=WHITE)
    return img


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    img = build()
    path = out_dir / "entry.png"
    img.save(path, format="PNG", optimize=True)
    print(f"wrote {path} {img.size} {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
