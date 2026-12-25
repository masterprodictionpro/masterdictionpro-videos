import math, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from music import make_track
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# SHORT videos (from video 30 on, changed 2026-12-19): 4-6 second videos, the tongue twister is on
# screen from the very first frame (no separate hook screen), so even people who swipe fast
# watch to the end, and people who try it watch it again and again. Keep twisters to 8-12 words.
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/truetype/google-fonts/Poppins-"
font = lambda w, s: ImageFont.truetype(F + w + ".ttf", s)

# level -> (color, seconds)
LV = {"EASY":((46,204,113),4),"MEDIUM":((52,152,219),5),"HARD":((255,165,0),5),"SUPER HARD":((255,70,90),6)}
BGS = [((20,40,70),(60,20,80)),((70,30,20),(20,30,70)),((15,15,30),(80,10,40)),((10,50,50),(30,20,70)),((40,20,60),(10,40,60))]
# 01-29: old style, 15-25s videos (posted). From 30 on: short videos, ALTERNATING short twisters
# (8-12 words, 4-6s) and long twisters (20-30 words, 7s): odd numbers long, even numbers short.
RAW = [
 ("bricks","EASY","Big Brad the builder bought a batch of brown bricks, but the brown bricks Brad bought were broken, so Brad brought back the broken brown bricks and bought better bricks."),
 ("trucker","HARD","Tired Trent the trucker towed twelve tons of tangled timber through the twisting town, trying to take the tight turn twice before the traffic trapped his truck."),
 ("office","SUPER HARD","Thirty-three thoughtful managers thought through the thick quarterly sheets, but the sixth sheet's statistics showed six thousand shipping shortfalls, so the shift supervisor swiftly switched the system."),
 ("pizza","EASY","Patty's pizza place packs plenty of peppers, but Paul prefers plain pizza, so Patty packs Paul a plain pizza with no peppers."),
 ("coffee","MEDIUM","Kate keeps a cup of cold coffee in the kitchen cabinet, but Carl keeps confusing Kate's cold coffee with his cold cocoa."),
 ("fishermen","HARD","Five fearless fishermen flew from Florida to fish for flat flounder, but the frisky flounder flipped, flopped, and fled from the freezing fleet."),
 ("excavator","SUPER HARD","Dan the digger driver dragged dark dirt down the deep ditch, dropping dozens of dusty drums, while the dump truck driver dodged the dangerous drop."),
 ("weather","MEDIUM","Whether the weather is warm or whether the weather is wet, Wendy wears her worn white wool wrap wherever she wanders."),
 ("dog","EASY","Daisy the dizzy dog dug a deep ditch to dodge her daily bath, but Dad dragged dirty Daisy right back to the bathtub."),
 ("mechanic","HARD","Craig the crafty mechanic cleaned the cracked clutch and greased the grinding gears, but the crooked crankshaft kept clanking and clicking."),
 ("gym","MEDIUM","Steve stretched, squatted, and struggled through sixty strict sit-ups, then stood still and stared at the stairs he still had to step up."),
 ("letters","SUPER HARD","Rachel really rarely reads long legal letters, but lately Larry leaves loads of lengthy legal letters lying around Rachel's little room."),
 ("chef","EASY","Cheerful Chuck the chef chopped cheap cherries and chunky chocolate, then chose to chill the cheesecake in the chilly kitchen."),
 ("waiter","HARD","Vincent, the very vocal waiter, wisely served warm vegetable soup while Victor viewed the wine with wide, worried eyes."),
 ("goalie","MEDIUM","Gary the goalie grabbed the greasy ball, but it glided through his gloves, and the grinning guys got another goal."),
 ("thrift","SUPER HARD","Thrifty Theo thought through three thousand things he thought he'd throw out, then thoughtfully threw out thirty-three things and thanked the thrift store."),
 ("muffins","EASY","Mike's mom made mini muffins on Monday morning, and Mike munched many more muffins than Mom meant him to."),
 ("pickup","HARD","Blake bravely blasted the brakes on the bright blue pickup, but the brittle plastic plate broke and the problem proved pretty pricey."),
 ("shopping","MEDIUM","Sharon shopped for cheap shoes and short shirts, but the shop's cheerful cashier charged Sharon for six shirts she should not have chosen."),
 ("airport","SUPER HARD","The swift Swiss pilot slowly slid six sleek silver suitcases past the strict security staff, who suspiciously searched each stylish suitcase."),
 ("baker","EASY","Bella the baker baked a big blueberry pie, but the big blueberry pie burned, so Bella baked a better blueberry pie for her brother Ben."),
 ("laundry","MEDIUM","Lily lifts the light linen onto the long laundry line, and the lovely little lace towels lie low until the late afternoon sun lets them dry."),
 ("traffic","HARD","Trevor tried to drive his dented truck through the dreadful downtown traffic, but three trams and twenty drivers tried to take the same tight track."),
 ("printer","SUPER HARD","The proud printer's pricey printer printed plenty of pretty purple pages, but the printer's plastic tray broke, so the pretty pages piled up on Priscilla's brown desk."),
 ("kitten","EASY","Kim's kitten kicked the kite, and the kite caught on the kitchen curtain, so Kim cut the kite free and gave the kitten a kiss."),
 ("library","MEDIUM","Laura rarely returns her library books, so the library lady wrote Laura a really long letter about the rules for returning rare library books."),
 ("farmer","HARD","Fred the farmer fixed five frozen fences, then fed forty fluffy sheep, while his feisty father fought with the very old van in the far field."),
 ("jazz","SUPER HARD","Jazzy Jessie's jazz band jams on Thursdays, but Jessie's sax squeaks, so Jessie switches to the shiny xylophone, and the jazzy jam sounds surprisingly zesty."),
 ("bus","EASY","Ben's bus was busy, so Ben stood by the back seat, but the bumpy bus bounced Ben right into a big bag of bananas."),
 ("garden","MEDIUM","Grandma Grace grows great green grapes in her garden."),
 ("stove","HARD","Scott scraped the sticky stuff off the scratched steel stove, but the sticky stuff stuck, so Scott spent sixty seconds scrubbing it with a strong sponge."),
 ("robot","SUPER HARD","Ruby the round robot rarely writes really weird words."),
 ("notebooks","EASY","Nina needs nine new notebooks, but her neighbor Ned has only nine old notebooks, so Nina and Ned walk to the new newsstand nearby."),
 ("doctor","MEDIUM","Doctor Dot told Tom to take two tiny tablets daily."),
 ("violin","HARD","Vera's violin was very valuable, but Bob, Vera's brother, broke the violin's bow, so Bob bravely bought Vera a brand-new bow with his birthday money."),
 ("rocket","SUPER HARD","Clara's crew crafted a clean, clear, crimson rocket."),
 ("sandcastle","EASY","Bobby built a big sandcastle by the beach, but a big blue wave broke Bobby's big sandcastle, so Bobby built a bigger and better one."),
 ("jam","MEDIUM","Jenny the judge chose a giant jar of cherry jam."),
 ("computer","HARD","Carl clicked, copied, and pasted complex computer code, but the clunky computer crashed, and Carl's careful coworker quickly cleared the cluttered screen."),
 ("snails","SUPER HARD","Six slippery snails slid slowly down the snowy slope."),
 ("kayak","EASY","Kelly kept her kayak by the creek, but a cold current carried Kelly's kayak away, so Kelly called her cousin Cole to come catch it."),
 ("pancakes","MEDIUM","Polly piled plenty of plump pancakes on Peter's purple plate."),
 ("tailor","HARD","Theo the tailor threaded thin thread through thick tweed, then trimmed three torn trousers, though the thread kept tangling every time Theo tugged it tight."),
 ("ship","SUPER HARD","Sixty shy sheep sat still on the shaky ship's shiny deck."),
 ("melon","MEDIUM","Molly bought a massive melon at the Monday market, but the melon was much too heavy, so Molly's mother made Max carry the massive melon home."),
 ("goat","EASY","Gus the goat got a good gift from Grandpa."),
 ("lighthouse","SUPER HARD","Lewis the lighthouse keeper rarely lets little red lights linger, but last night lightning really rattled the lonely lighthouse, leaving Lewis lighting lamps until late."),
 ("frogs","HARD","Four freckled frogs fried fresh fish for Friday's feast."),
 ("taxi","EASY","Tina took a tiny taxi to town, but the tiny taxi took too long, so Tina told the taxi driver to turn toward the train station."),
 ("cupcakes","MEDIUM","Cora cut cool cupcakes for her cousin's crowded class."),
 ("plumber","HARD","Phil the plumber fixed a flimsy pipe, but the flimsy pipe flooded the floor, so Phil fetched five fluffy towels and flipped off the faucet fast."),
 ("whales","SUPER HARD","Which wet whale went west while the white waves whirled?"),
 ("bicycle","MEDIUM","Billy's bicycle bell broke on the bumpy bridge, so Billy borrowed Betty's blue bicycle, but Betty's blue bicycle had a bent back wheel too."),
 ("socks","EASY","Sam sold six soft socks at the small shop."),
 ("museum","SUPER HARD","Sheila surely shows the museum's unusual treasures at leisure, but she usually shuffles past the shiny azure seashells, since she says she's seen sixty such shells."),
 ("cookies","HARD","Clever Cliff crunched crisp cookies in the cramped kitchen."),
 ("puppy","EASY","Penny's playful puppy pulled Penny's purple pillow off the porch, so Penny put the pillow back, but the puppy pulled it off again and played."),
 ("drums","MEDIUM","Drew drums daily, but Drew's drummer brother drums much louder."),
 ("astronaut","HARD","Stella the astronaut strapped strong straps on the stray steel station, then struggled to steer straight past the strange stars streaking through the stormy sky."),
 ("thistles","SUPER HARD","Thirty thin thistles thrive through thick and thin."),
]

# LONG twisters (more than 14 words, about 20-30) are allowed too, but the video stays short:
# LONG_SECS seconds. Too fast to read in one go on purpose - people pause or watch again.
LONG_SECS = 7
secs_for = lambda l, t: LONG_SECS if len(t.split()) > 14 else LV[l][1]
VIDEOS = [dict(name=f"{i+1:02d}_{n}_{l.lower().replace(' ','')}", level="LEVEL: "+l, lv=l, day=i+1, color=LV[l][0], secs=secs_for(l, t), bg=BGS[i%5], text=t) for i,(n,l,t) in enumerate(RAW)]
# optional args: only render videos whose number matches, e.g. `python3 make_videos.py 41 42`
if sys.argv[1:]:
    VIDEOS = [v for v in VIDEOS if v["name"].split("_")[0] in sys.argv[1:]]

LEFT, RIGHT = 90, 150  # right margin larger: Reels buttons sit there

def wrap(draw, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    return lines

def centered(d, y, text, f, fill):
    tw = d.textlength(text, font=f)
    x = LEFT + (W - LEFT - RIGHT - tw) // 2
    d.text((x, y), text, font=f, fill=fill)

def text_layer(v):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    maxw = W - LEFT - RIGHT
    centered(d, 250, f"DAY {v['day']}  ·  @masterdictionpro", font("Medium", 40), (255, 255, 255, 190))
    y = 340
    head = "READ IT ALL IN TIME!" if v["secs"] == LONG_SECS else "SAY IT 3X FAST!"
    hs = 96
    while d.textlength(head, font=font("Bold", hs)) > maxw: hs -= 4
    centered(d, y + (96 - hs) // 2, head, font("Bold", hs), (255, 214, 0)); y += 140
    lf = font("Bold", 44)
    tw = d.textlength(v["level"], font=lf)
    x0 = LEFT + (maxw - tw - 52) // 2
    d.rounded_rectangle((x0, y, x0 + tw + 52, y + 72), 36, fill=v["color"])
    d.text((x0 + 26, y + 9), v["level"], font=lf, fill=(15, 15, 15))
    y += 140
    size = 84
    while True:
        bf = font("Bold", size)
        lines = wrap(d, v["text"], bf, maxw)
        if len(lines) <= 5 or size <= 60: break
        size -= 4
    lh = int(size * 1.32)
    for line in lines:
        centered(d, y, line, bf, (255, 255, 255)); y += lh
    y += 80  # (no countdown bar since 2026-12-19, Wagner)
    centered(d, y, "Watch again and try!", font("Medium", 46), (220, 220, 230))
    centered(d, y + 66, "How many tries? Comment below", font("Medium", 40), (190, 190, 205))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda a: int(a * 0.6)))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(sh, (4, 6)); out.alpha_composite(img)
    return out

def bg_frame(c1, c2, t, secs):
    # drifting diagonal gradient; one full cycle per video, so the loop is seamless
    small = Image.new("RGB", (54, 96))
    px = small.load()
    shift = 0.5 + 0.5 * math.sin(t * 2 * math.pi / secs)
    for yy in range(96):
        for xx in range(54):
            k = min(1, max(0, (yy / 96) * 0.8 + (xx / 54) * 0.2 + (shift - 0.5) * 0.6))
            px[xx, yy] = tuple(int(c1[i] * (1 - k) + c2[i] * k) for i in range(3))
    return small.resize((W, H), Image.BILINEAR)

os.makedirs("/home/claude/out/previews", exist_ok=True)
for v in VIDEOS:
    layer = text_layer(v)
    total = v["secs"]
    out = f"/home/claude/out/{v['name']}.mp4"
    song = make_track(total, v["day"] % 4, f"/home/claude/out/{v['name']}.wav")  # original background music
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", song,
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-t", str(total),  # no audio fade (Wagner, 2026-12-19)
                          "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    n = int(FPS * total)
    for i in range(n):
        t = i / FPS
        fr = bg_frame(*v["bg"], t, total).convert("RGBA")
        fr.alpha_composite(layer)  # text is visible from frame 1
        p.stdin.write(fr.convert("RGB").tobytes())
        if i == FPS:
            fr.convert("RGB").save(f"/home/claude/out/previews/{v['name']}.png")
    p.stdin.close(); p.wait()
    print("done", out)
