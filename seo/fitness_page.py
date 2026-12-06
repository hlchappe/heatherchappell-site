"""Builds the private /fitness section: the page and two printable handouts.

Run:  python3 seo/fitness_page.py
Writes fitness/index.html, fitness/protein-score/index.html,
fitness/three-tiny-workouts/index.html and how-i-lost-weight/index.html.
The PDFs are made from the handout pages by seo/fitness_pdf.js.

This section is not linked from the homepage, is marked noindex and is
left out of the sitemap and llms files on purpose.
"""
from pathlib import Path
from html import escape
import sys

sys.path.insert(0, str(Path(__file__).parent))
from fitness_art import figure, icon, food  # noqa: E402

D = Path(__file__).resolve().parent.parent
OUT = D / "fitness"

# --------------------------------------------------------------------------
# Labels
# --------------------------------------------------------------------------
LABELS = {
    "booster": ("Booster", "15 or more", "Lifts the whole day. Build meals around these."),
    "onpace": ("On Pace", "12 to 14.9", "Right on track."),
    "pairit": ("Pair It", "8 to 11.9", "Good food. Add a Booster alongside."),
    "enjoy": ("Just Enjoy It", "under 8",
              "Fine sometimes. Eat it, enjoy it, pair it with protein when you can. "
              "Sometimes you just have to eat something."),
    "omega": ("Omega-3 Must-Have", "any score",
              "My mackerel meals. They're where my omega-3s come from, so they never get rated low. "
              "They're required, so they skip the grading."),
}
NAME2KEY = {v[0]: k for k, v in LABELS.items()}


def lbl(key, small=False):
    name = LABELS[key][0]
    return f'<span class="lbl lbl-{key}{" sm" if small else ""}">{icon(key)}<span>{name}</span></span>'


def lbl_n(name, small=True):
    return lbl(NAME2KEY[name], small)


# --------------------------------------------------------------------------
# Content
# --------------------------------------------------------------------------
NAV = [
    ("rules", "The four rules"), ("numbers", "My numbers"), ("day", "A typical day"), ("recipes", "Meal prep"), ("cart", "Cart file"),
    ("score", "Protein Score"), ("workout", "The workout"), ("holds", "Why holds?"),
    ("cardio", "Cardio snacks"), ("fats", "Fats"), ("sleep", "Sleep + stress"),
    ("yours", "Your version"), ("sources", "Sources"),
]

RULES = [
    ("egg", "Eat the right amount of protein for your size.",
     "Protein first, every meal. It keeps me full and it tells my body to hang on to muscle while the fat goes. <b>For me that number is high, and eating that much is super hard. Accepting that and planning for it was the hardest part.</b>"),
    ("kettlebell", "Strength train a little bit every day.",
     "I was surprised to find how much strength and mobility I had lost! Muscle lifts metabolism, and I had work to do. Short sets, held positions, mostly butt and tendons. Two or three tiny workouts a day beat one big one I keep skipping."),
    ("plate", "Eat a little less than you burn.",
     "A real calorie deficit. Because protein takes up a lot of the calories, fat gets lower to make room. That's the trade. <b>I AM HUNGRY. Do not feed me. :D</b>"),
    ("fish", "Get your omega-3s.",
     "Fatty fish (mackerel, for me) plus a C15:0 supplement. C15:0 (pentadecanoic acid) is a saturated fat found in small amounts in dairy fat that researchers are studying as a possible essential fatty acid."),
]

STATS = [
    ("Protein", "170", "g a day", True),
    ("Calories", "~1,400", "a day", False),
    ("Fat", "45", "g", False),
    ("Net carbs", "90", "g", False),
    ("Weekly calorie range", "9,800–10,500", "Monday to Sunday", False),
    ("Protein Score pace line", "12", "grams of protein per 100 calories", False),
]

MEALS = [
    ("fish", "Breakfast", "Mackerel bagel + half a protein shake",
     "King Oscar mackerel on a Thomas' whole wheat bagel with light cream cheese and a spoon of cottage cheese, "
     "plus half a ready-made Premier Protein 30 g shake.", 556, "49", "Omega-3 Must-Have"),
    ("wrap", "Lunch", "Chicken Caesar wrap",
     "Mission Carb Balance tortilla, 3 oz Tyson grilled chicken strips, lettuce, parmesan, about 1 Tbsp light Caesar.",
     235, "29.5", "On Pace"),
    ("yogurt", "Afternoon snack", "Greek yogurt + blueberries",
     "Oikos Triple Zero vanilla with ½ cup blueberries.", 122, "15.5", "On Pace"),
    ("shaker", "After a workout", "Isopure",
     "Two scoops of Isopure protein powder in water.", 220, "50", "Booster"),
    ("bowl", "Dinner", "Protein cereal and milk",
     "1 cup Premier Protein cereal with 1 cup Fairlife fat-free milk.", 260, "33", "On Pace"),
]

SWAPS = [
    "Dinner some nights is a freezer meal prep: chicken, rice, black bean and corn burritos, or turkey chili.",
    "Ghost protein cereal (Peanut Butter is my favorite) with a whole Premier shake poured on as the milk: 330 kcal / 48 g.",
    "Cottage cheese with 2 Tbsp PBfit stirred in: 150 kcal / 21 g.",
    "Sugar-free Snack Pack pudding with a scoop of Isopure mixed in: 180 kcal / 26 g. Dessert that pulls its weight.",
    "Thanksgiving happened. I ate the pie. The week still landed.",
]

RECIPES = [
    ("Salmon Patties", "Baked, not fried", "2 patties: 300 kcal / 44 g", 300, 44, "On Pace"),
    ("Chicken & White Bean Bowl", "No grain, tomato, beans and greens", "309 kcal / 39 g", 309, 39, "On Pace"),
    ("Spinach-Artichoke Chicken over Brown Rice", "Creamy, mostly from cottage cheese", "330 kcal / 37 g", 330, 37, "Pair It"),
    ("Chicken Pozole Verde", "Creamy green-chile chicken soup", "367 kcal / 40 g", 367, 40, "Pair It"),
    ("Healthy Jambalaya Bake", "Cajun chicken and brown rice in one pan", "399 kcal / 37 g", 399, 37, "Pair It"),
    ("Creamy Pesto Chicken & Barley Bowls", "Pesto flavor, a fraction of the fat", "385 kcal / 35 g", 385, 35, "Pair It"),
    ("Chicken Pot Pie Filling", "The cozy one", "460 kcal / 40 g", 460, 40, "Pair It"),
    ("Mackerel Bagel", "My 3-minute breakfast", "476 kcal / 34 g", 476, 34, "Omega-3 Must-Have"),
]
PDF_RECIPES = "/fitness/meal-prep-recipe-booklet.pdf"
CART_MD = "/fitness/meal-prep-amazon-fresh-cart.md"
CART_STEPS = [
    "Download the file below.",
    "Open Claude with the Claude in Chrome extension, make sure you're signed in to Amazon, and drop the file into the chat.",
    "Tell Claude which recipes you want, like \u201cRecipes 1, 3 and 4, one batch each.\u201d Claude asks what you already have, fills your Amazon Fresh cart, and stops. You look it over and check out yourself.",
]

FOODS = [
    ("Isopure Zero Carb powder, 1 scoop", "110 / 25 g", "22.7", "Booster"),
    ("Premier Protein powder, 2 scoops", "150 / 30 g", "20.0", "Booster"),
    ("Premier Protein 30 g shake, ready-made", "160 / 30 g", "18.8", "Booster"),
    ("Oikos Triple Zero yogurt", "80 / 15 g", "18.8", "Booster"),
    ("Fairlife fat-free milk, 1 cup", "80 / 13 g", "16.3", "Booster"),
    ("Tyson Grilled & Ready chicken strips", "—", "about 19", "Booster"),
    ("Egg whites", "—", "about 20", "Booster"),
    ("2% cottage cheese, ½ cup", "90 / 12–13 g", "13–14", "On Pace"),
    ("PBfit peanut butter powder, 2 Tbsp", "60 / 8 g", "13.3", "On Pace"),
    ("Premier Protein cereal, 1 cup", "180 / 20 g", "11.1", "Pair It"),
    ("Ghost protein cereal, 1 cup", "170 / 17–18 g", "10.0–10.6", "Pair It"),
    ("Mission Carb Balance tortilla", "70 / 6 g", "8.6", "Pair It"),
    ("Premier frozen pancakes or oatmeal", "190–210 / 13–15 g", "about 7", "Just Enjoy It"),
    ("Sugar-free Snack Pack pudding", "70 / 1 g", "1.4", "Just Enjoy It"),
]

COMBOS = [
    ("Oikos + 1 scoop Isopure", "190 / 40 g", "21.1", "Booster"),
    ("Cottage cheese + 2 scoops Premier powder", "240 / 43 g", "17.9", "Booster"),
    ("Oikos + ½ cup blueberries + 1 scoop Premier powder", "197 / 30.5 g", "15.5", "Booster"),
    ("Ghost cereal + a whole Premier shake as the milk", "330 / 47–48 g", "14.2–14.5", "On Pace"),
    ("Sugar-free Snack Pack + 1 scoop Isopure", "180 / 26 g", "14.4", "On Pace"),
    ("Cottage cheese + 2 Tbsp PBfit", "150 / 21 g", "14.0", "On Pace"),
    ("Carb Balance wrap + 2 oz deli chicken + light string cheese", "170 / 22 g", "12.9", "On Pace"),
    ("Premier cereal + 1 cup Fairlife fat-free", "260 / 33 g", "12.7", "On Pace"),
    ("Chicken Caesar wrap", "235 / 29.5 g", "12.6", "On Pace"),
    ("Chicken quesadilla on a Carb Balance tortilla", "290 / 33 g", "11.4", "Pair It"),
    ("Mackerel bagel", "476 / 34 g", "7.1", "Omega-3 Must-Have"),
]

TIPS = [
    ("Chew some of it.", "Shakes score great but don't fill you up like food. Stir powder into yogurt, or have the shake with an apple."),
    ("Add volume and fiber.", "Berries, broccoli and salad are a lot of food for not many calories."),
    ("Anchor every meal.", "One Booster at each meal, about 40 g of protein, then the rest can be whatever sounds good."),
    ("Lift a Pair It.", "Cereal with a shake for milk. Chicken in the quesadilla. Powder in the pudding."),
]

STEPS = [
    "Pick today's pair (one lower, one upper).",
    "Hold the lower move, 60 seconds. Hold the upper move, 60 seconds.",
    "Rest a minute. Do it all once more. Done.",
]

# key, name, each_side, setup, hold, watch, handout setup line, handout cue line
PAIRS = [
    ("Hinge + Push", [
        ("rdl", "Single-leg Romanian deadlift hold, back foot on the wall", True,
         "Stand about two feet in front of a wall, facing away, kettlebell in the hand opposite your standing leg. Press the sole of your other foot flat against the wall behind you.",
         "Soft standing knee. Push your hips back and lower the kettlebell along your standing leg until the back of that thigh stretches deep. Hold.",
         "Flat back, hips square, keep pressing the back foot into the wall. One set = one hold each leg.",
         "Back to a wall, free foot flat on it, bell in the opposite hand.",
         "Hips back, bell down the standing leg, flat back."),
        ("chest", "Door chest press, stretched hold", False,
         "Band anchored in the door at chest height (hinge side, door shut). Face away, a handle in each hand, short staggered step forward until the band pulls.",
         "Hands at your chest, elbows just behind your body, so the band pulls you open and your chest stretches. Hold.",
         "Shoulders down, ribs tucked. Step forward for more tension, back for less.",
         "Band at chest height in the door; face away, staggered step.",
         "Hands at chest, elbows just behind you. Let it open you up."),
    ]),
    ("Squat + Row", [
        ("goblet", "Goblet squat hold, heels on the slant board", False,
         "Heels on the slant board, feet hip-width, kettlebell held by the horns at your chest, elbows tucked.",
         "Sit straight down only as far as your knees feel steady. Hold the bottom.",
         "Bell against your chest. Stop above any sharp knee or ankle pain. Depth comes over weeks.",
         "Heels on the slant board, bell at your chest.",
         "Sit down only as far as your knees feel steady."),
        ("row", "Row hold", False,
         "Stand on the band and hinge forward with a flat back (or use a single dumbbell with one hand on a stool).",
         "Pull the handles to your ribs and squeeze your shoulder blades together. Hold.",
         "No shrugging.",
         "Stand on the band, hinge forward, flat back.",
         "Handles to ribs, squeeze shoulder blades. No shrug."),
    ]),
    ("Glute bridge + Triceps", [
        ("bridge", "Long-lever bridge hold", False,
         "Lie on your back, heels on the floor far from your hips, legs nearly straight.",
         "Drive your heels down and lift your hips. Hold with your glutes and hamstrings tight.",
         "Heels farther away = harder. Go single-leg when two is easy.",
         "On your back, heels far from hips, legs nearly straight.",
         "Drive heels down, lift hips. Farther heels = harder."),
        ("triceps", "Overhead triceps hold", False,
         "Stand on one end of a band with your back foot, other end held behind your head (or a dumbbell in both hands), arms overhead.",
         "Let your hands drop behind your head until the backs of your arms stretch. Hold.",
         "Elbows point forward and stay close to your head.",
         "Band under your back foot, other end behind your head.",
         "Hands drop behind your head; elbows forward and close."),
    ]),
    ("Split squat + Pulldown", [
        ("split", "Rear-foot-elevated split squat hold", True,
         "Back foot on a stool, front foot far enough out that you can sink straight down. Hand on something for balance.",
         "Lower until your back knee nearly touches the floor. Hold, chest up.",
         "Front knee going over the toes is fine.",
         "Back foot on a stool, a hand on something steady.",
         "Sink until the back knee nearly touches. Chest up."),
        ("pulldown", "Seated door pulldown hold", False,
         "Band anchored at the top of the door. Sit on the floor facing the door, legs out, scoot back until the band is tight.",
         "Pull your elbows down and back to your sides. Hold with your lats tight.",
         "Chest up, don't lean back much.",
         "Band at the top of the door; sit facing it, legs out.",
         "Elbows down and back to your sides. Chest up."),
    ]),
]

# key, name, page text, handout line, each side
EXTRAS = [
    ("spanish", "Knee tendon pushes (Spanish squat)",
     "Straps or a band looped behind both knees, sit back until your shins are upright. Push hard into the floor 3 seconds, ease off 3 seconds. 4 pushes = 1 round. Do 4 rounds. Effort, not pain.",
     "Band behind knees, shins upright. Push 3 s, ease 3 s. 4 rounds of 4.", False),
    ("stepdown", "Slow step-downs",
     "Stand on a low step by a rail. Lower the free heel toward the floor over 3–5 seconds, bending the standing knee forward. Tap, stand back up. Start very low.",
     "Low step by a rail. Lower the free heel over 3–5 s, tap, stand.", True),
    ("calf", "Calf holds",
     "Balls of your feet on a step. Rise up and hold; then knees bent, sink into the bottom stretch for 5 seconds and rise.",
     "Rise on a step and hold; then sink into the stretch 5 s.", False),
    ("kickback", "Door kickback hold (glutes)",
     "Band anchored at the bottom of the door, ankle strap on. Press the leg straight back and squeeze that glute. Hold 60 seconds each side.",
     "Ankle strap, press the leg straight back. 60 s each side.", True),
    ("carry", "Suitcase carry",
     "One kettlebell in one hand. Stand or walk tall without leaning. Switch hands.",
     "One bell, one hand. Walk tall, no lean. Switch.", True),
    ("pallof", "Pallof press hold (core)",
     "Band at chest height, stand sideways to it, press your hands straight out and don't let it turn you.",
     "Band at chest height, sideways. Press out; don't turn.", True),
    ("hipflexor", "Half-kneeling hip-flexor stretch",
     "One knee down, tuck your pelvis, squeeze the back glute. Hold.",
     "One knee down, tuck pelvis, squeeze the back glute.", True),
]

SNACKS = [("swing", "Kettlebell swings", ""), ("squat", "Goblet squats", "Bodyweight squats count too."),
          ("box", "Carries", "Pick up something heavy and walk around the house."),
          ("dance", "Dancing in the kitchen", "Counts.")]

HOLDS = [
    ("Muscle is what you want to keep.",
     "When you eat less, your body loses some muscle along with fat unless you give it a reason not to. Resistance training plus enough protein is that reason.",
     [("Morton 2018", "#src-morton"), ("Wycherley 2012", "#src-wycherley")]),
    ("Holds are joint-friendly.",
     "Holding a position (an isometric) loads the muscle hard without a lot of bouncing and pounding. That makes them easier to do at home, in work clothes, with a cranky knee, between meetings.",
     [("Edwards 2023", "#src-edwards")]),
    ("Holds are good for tendons.",
     "A small study on painful knee tendons found that heavy holds reduced pain right away, which is part of why physical therapists use them. Later studies are mixed on how long that relief lasts.",
     [("Rio 2015", "#src-rio")]),
    ("Holds are good for your heart, too.",
     "A large 2023 review of exercise and blood pressure found isometric training (think wall sits) lowered resting blood pressure the most of any exercise type studied.",
     [("Edwards 2023", "#src-edwards")]),
]

SOURCES = [
    ("Protein", [
        ("morton", "Morton RW et al.", "A systematic review, meta-analysis and meta-regression of the effect of protein supplementation on resistance training-induced gains in muscle mass and strength in healthy adults.", "British Journal of Sports Medicine, 2018.", "https://pubmed.ncbi.nlm.nih.gov/28698222/"),
        ("wycherley", "Wycherley TP et al.", "Effects of energy-restricted high-protein, low-fat compared with standard-protein, low-fat diets: a meta-analysis of randomized controlled trials.", "American Journal of Clinical Nutrition, 2012.", "https://pubmed.ncbi.nlm.nih.gov/23097268/"),
        ("leidy", "Leidy HJ et al.", "The role of protein in weight loss and maintenance.", "American Journal of Clinical Nutrition, 2015.", "https://pubmed.ncbi.nlm.nih.gov/25926512/"),
    ]),
    ("Strength training and holds", [
        ("pag", "U.S. Dept. of Health and Human Services.", "Physical Activity Guidelines for Americans, 2nd edition (adults, via CDC).", "", "https://www.cdc.gov/physical-activity-basics/guidelines/adults.html"),
        ("edwards", "Edwards JJ et al.", "Exercise training and resting blood pressure: a large-scale pairwise and network meta-analysis of randomised controlled trials.", "British Journal of Sports Medicine, 2023.", "https://bjsm.bmj.com/content/bjsports/57/20/1317.full.pdf"),
        ("rio", "Rio E et al.", "Isometric exercise induces analgesia and reduces inhibition in patellar tendinopathy.", "British Journal of Sports Medicine, 2015.", "https://pubmed.ncbi.nlm.nih.gov/25979840/"),
    ]),
    ("Cardio snacks", [
        ("jenkins", "Jenkins EM et al.", "Do stair climbing exercise “snacks” improve cardiorespiratory fitness?", "Applied Physiology, Nutrition, and Metabolism, 2019.", "https://pubmed.ncbi.nlm.nih.gov/30649897/"),
    ]),
    ("Omega-3s and C15:0", [
        ("ods", "NIH Office of Dietary Supplements.", "Omega-3 Fatty Acids fact sheet.", "", "https://ods.od.nih.gov/factsheets/Omega3FattyAcids-Consumer/"),
        ("venn", "Venn-Watson S et al.", "Efficacy of dietary odd-chain saturated fatty acid pentadecanoic acid parallels broad associated health benefits in humans: could it be essential?", "Scientific Reports, 2020.", "https://pmc.ncbi.nlm.nih.gov/articles/PMC7235264/"),
    ]),
    ("Sleep", [
        ("cdcsleep", "CDC.", "About Sleep.", "", "https://www.cdc.gov/sleep/about/index.html"),
        ("nedeltcheva", "Nedeltcheva AV et al.", "Insufficient sleep undermines dietary efforts to reduce adiposity.", "Annals of Internal Medicine, 2010.", "https://pubmed.ncbi.nlm.nih.gov/20921542/"),
    ]),
]

PROMPT = """Help me set up a simple fat-loss plan built on these principles:
1. Eat the right amount of protein for my size.
2. Strength train a little every day, mostly with isometric holds, focused on glutes, hamstrings and tendons (knees, ankles, Achilles).
3. Eat a moderate calorie deficit, with fat lower to make room for protein.
4. Get enough omega-3s.
Plus: enough sleep, managing stress, and short "cardio snacks" (squats, kettlebell swings, carries) instead of long walks.

About me: [age], [height], [current weight], [sex], [activity level], [foods I like and don't like], [equipment I have at home], [any injuries or health conditions, medications], [how much time I have each day].

Please:
1. Give me a daily protein target in grams using an evidence-based range (about 1.2–1.6 g per kg of body weight). If I have a lot of weight to lose, explain whether to base it on my goal or adjusted body weight instead, and why.
2. Estimate my maintenance calories and suggest a moderate daily deficit and a weekly calorie range (Monday to Sunday). Don't go below what's safe for me without medical supervision.
3. Give me daily targets for fat and net carbs that fit around the protein.
4. Work out my "Protein Score pace line": daily protein ÷ daily calories × 100. Then rate foods by grams of protein per 100 calories: Booster (15+), On Pace (12–14.9), Pair It (8–11.9), Just Enjoy It (under 8). Adjust those cutoffs if my pace line is very different from 12. Make a table of 10–15 foods I like, and 8 combos that turn Pair It foods into On Pace or Booster.
5. Build one realistic typical day of eating that hits my targets, with calories and protein for each meal.
6. Build a home workout of 4 supersets (one lower-body hold paired with one upper-body hold, 2 sets × 60 seconds each) using my equipment, with glute and tendon focus, plus a few tendon extras. Plan for 2–3 short supersets a day.
7. Suggest how I can get omega-3s from food, and tell me what to ask my doctor about supplements.
8. Give me 3 small habits for sleep and stress.
Keep it encouraging, not judgy. Flag anything I should check with a doctor first."""

NOT_ADVICE = ("This is what worked for me, shared because people asked. I'm not a doctor, dietitian or trainer, "
              "and this isn't medical advice. Check with your doctor before changing how you eat, starting a new "
              "exercise program or adding supplements — especially if you have a health condition or take medication.")

SITE = "heatherchappell.com"
PDF_SCORE = "/fitness/protein-score.pdf"
PDF_WORKOUT = "/fitness/three-tiny-workouts.pdf"

FONT_FACES = """@font-face{font-family:"Fraunces";font-style:normal;font-weight:100 900;font-display:swap;src:url(/fitness/fonts/fraunces-latin-full-normal.woff2) format("woff2")}
@font-face{font-family:"Fraunces";font-style:italic;font-weight:100 900;font-display:swap;src:url(/fitness/fonts/fraunces-latin-full-italic.woff2) format("woff2")}
@font-face{font-family:"DM Sans";font-style:normal;font-weight:100 1000;font-display:swap;src:url(/fitness/fonts/dm-sans-latin-opsz-normal.woff2) format("woff2")}
@font-face{font-family:"DM Sans";font-style:italic;font-weight:100 1000;font-display:swap;src:url(/fitness/fonts/dm-sans-latin-opsz-italic.woff2) format("woff2")}"""

# Shared design tokens + label styles (page and handouts)
BASE_CSS = FONT_FACES + """
:root{--paper:#F7F2E8;--card:#FFFDF8;--ink:#1D2A23;--soft:#4E5C53;--sage:#2F4A3A;--sage2:#5D7A67;--wash:#E2EADD;
--clay:#A9481F;--clay2:#C4673F;--claywash:#F6E0D2;--butter:#F4E2A6;--line:#DCD3C3;
--serif:"Fraunces",Georgia,"Times New Roman",serif;--sans:"DM Sans",system-ui,-apple-system,"Segoe UI",sans-serif}
*{box-sizing:border-box}
.lbl{display:inline-flex;align-items:center;gap:.35em;font:700 .78rem/1 var(--sans);letter-spacing:.06em;text-transform:uppercase;
padding:.45em .7em .42em;border-radius:999px;white-space:nowrap;border:2px solid transparent;
-webkit-print-color-adjust:exact;print-color-adjust:exact}
.lbl .ic{width:1.15em;height:1.15em;fill:none;stroke:currentColor;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round;flex:none}
.lbl .ic .fill{fill:currentColor;stroke:none}
.lbl.sm{font-size:.68rem}
.lbl-booster{background:var(--sage);color:#fff;border-color:var(--sage)}
.lbl-onpace{background:var(--wash);color:var(--sage);border:2px solid var(--sage)}
.lbl-pairit{background:var(--butter);color:#4A3A05;border:2px dashed #6B5410}
.lbl-enjoy{background:#fff;color:var(--ink);border:2px dotted #6E675C}
.lbl-omega{background:var(--clay);color:#fff;border-color:var(--clay);
background-image:repeating-linear-gradient(135deg,rgba(255,255,255,.0) 0 6px,rgba(255,255,255,.13) 6px 9px)}
"""

ROBOTS = '<meta name="robots" content="noindex, nofollow, noarchive">'


# --------------------------------------------------------------------------
# Page
# --------------------------------------------------------------------------
PAGE_CSS = """
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important;animation:none!important}}
body{margin:0;background:var(--paper);color:var(--ink);font:400 1.0625rem/1.6 var(--sans)}
a{color:var(--sage);text-decoration-thickness:1.5px;text-underline-offset:.18em}
a:hover{color:var(--clay)}
:focus-visible{outline:3px solid var(--clay2);outline-offset:3px;border-radius:6px}
.skip{position:absolute;left:-999px;top:8px;background:var(--ink);color:#fff;padding:.6em 1em;border-radius:8px;z-index:50}
.skip:focus{left:8px}
.wrap{max-width:1160px;margin:0 auto;padding:0 20px}
h1,h2,h3{font-family:var(--serif);font-variation-settings:"SOFT" 100,"WONK" 1;color:var(--sage);margin:0;line-height:1.05;letter-spacing:-.01em}
p{margin:0 0 1em}
.mast{display:flex;justify-content:space-between;align-items:center;padding-top:14px;padding-bottom:10px;font-size:.85rem}
.mast a{color:var(--soft);text-decoration:none}
.mast a:hover{color:var(--clay)}
.mast .home b{font-family:var(--serif);font-size:1.05rem;color:var(--sage);font-weight:600}
.mast .private{font:700 .68rem/1 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--soft);border:1.5px solid var(--line);border-radius:999px;padding:.5em .8em}
/* jump menu */
.jump{position:sticky;top:0;z-index:20;background:rgba(247,242,232,.94);backdrop-filter:saturate(1.2) blur(8px);-webkit-backdrop-filter:blur(8px);border-bottom:1.5px solid var(--line)}
.jump .wrap{display:flex;align-items:center;gap:10px}
.jump-label{font:700 .68rem/1 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--soft);flex:none}
.jump ol{list-style:none;margin:0;padding:9px 0;display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;flex:1;
mask-image:linear-gradient(90deg,#000 92%,transparent);-webkit-mask-image:linear-gradient(90deg,#000 92%,transparent)}
.jump ol::-webkit-scrollbar{display:none}
.jump li{flex:none}
.jump a{display:inline-flex;align-items:baseline;gap:.4em;text-decoration:none;color:var(--ink);font-size:.86rem;font-weight:500;padding:.42em .8em;border-radius:999px;border:1.5px solid transparent;white-space:nowrap}
.jump a span{font-family:var(--serif);font-weight:700;color:var(--clay);font-size:.82rem}
.jump a:hover{border-color:var(--line);color:var(--ink)}
.jump a[aria-current="true"]{background:var(--sage);color:#fff}
.jump a[aria-current="true"] span{color:var(--butter)}
section{scroll-margin-top:64px}
/* hero */
.hero{padding-top:22px;padding-bottom:30px;display:grid;gap:18px 40px;grid-template-areas:"h" "sub" "rules" "intro"}
.hero h1{grid-area:h;margin:0}
.hero h1 .pre{display:block;font-size:clamp(1.35rem,4.6vw,1.9rem);font-weight:600;font-style:italic;color:var(--sage);margin-bottom:.25em;letter-spacing:0}
.hero h1 .big{display:block;font-size:clamp(2.9rem,12.5vw,6rem);font-weight:900;line-height:.9;letter-spacing:-.02em;color:var(--sage)}
.hero h1 em{font-style:italic;font-weight:900;color:var(--clay)}
.hero .sub{grid-area:sub;font-size:1.06rem;color:var(--soft);max-width:36em;margin:0}
.hero .intro{grid-area:intro;margin:0;padding:16px 18px;border-left:4px solid var(--clay2);background:var(--card);border-radius:0 14px 14px 0}
.hero .intro p{margin:0}
.rules{grid-area:rules;list-style:none;margin:0;padding:0;display:grid;gap:12px;counter-reset:r}
.rule{position:relative;background:var(--card);border:1.5px solid var(--line);border-radius:18px;padding:16px 16px 16px 66px;
box-shadow:0 1px 0 rgba(29,42,35,.04)}
.rule .n{position:absolute;left:14px;top:12px;font:800 2.5rem/1 var(--serif);color:var(--clay2);font-variation-settings:"SOFT" 100,"WONK" 1}
.rule h2{font-size:1.18rem;line-height:1.15;margin:0 0 .35em;font-weight:700}
.rule p{margin:0;font-size:.95rem;color:var(--soft);line-height:1.45}
.rule p b{color:var(--ink);font-weight:700}
.rule .food{display:none}
.plus{grid-area:auto;margin:0;font-size:.95rem;color:var(--soft)}
.plus b{color:var(--sage)}
@media (min-width:900px){
 .hero{grid-template-columns:1.25fr 1fr;grid-template-areas:"h intro" "sub intro" "rules rules" "plus plus";padding-top:30px;padding-bottom:24px;align-items:end}
 .hero .plus{grid-area:plus}
 .rules{grid-template-columns:repeat(4,1fr);gap:14px}
 .rule{padding:18px 18px 18px;display:flex;flex-direction:column}
 .rule .n{position:static;font-size:2.6rem;margin-bottom:6px}
 .rule .food{display:block;position:absolute;right:14px;top:16px;width:40px;height:40px}
}
/* section shell */
.sec{padding:56px 0 18px;border-top:1.5px solid var(--line)}
.kicker{display:flex;align-items:center;gap:12px;margin-bottom:14px}
.kicker .no{font:800 .78rem/1 var(--sans);letter-spacing:.16em;color:#fff;background:var(--clay);padding:.45em .7em;border-radius:6px;transform:rotate(-2deg)}
.kicker .rule-l{height:2px;background:var(--line);flex:1}
.sec h2{font-size:clamp(2rem,6.5vw,3.3rem);font-weight:750;margin-bottom:.4em;max-width:18em}
.lede{font-size:1.1rem;max-width:40em;color:var(--ink)}
.prose{max-width:40em}
.note{font-size:.9rem;color:var(--soft);max-width:44em}
.note.box{background:var(--card);border:1.5px dashed var(--line);border-radius:14px;padding:14px 16px}
.card{background:var(--card);border:1.5px solid var(--line);border-radius:18px}
/* stats */
.stats{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin:22px 0 26px}
.stat{padding:18px 16px 16px;display:flex;flex-direction:column;justify-content:space-between;min-height:150px}
.stat .k{font:700 .72rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--soft)}
.stat .v{font:800 clamp(2.3rem,9vw,3.6rem)/1 var(--serif);color:var(--sage);font-variation-settings:"SOFT" 100,"WONK" 0;margin:.25em 0 .12em;letter-spacing:-.02em}
.stat .u{font-size:.9rem;color:var(--soft);line-height:1.3}
.stat.hot{background:var(--sage);border-color:var(--sage)}
.stat.hot .k,.stat.hot .u{color:#D5E2D7}.stat.hot .v{color:#fff}
.stat.wide .v{font-size:clamp(1.9rem,7.6vw,3rem)}
@media (min-width:760px){.stats{grid-template-columns:repeat(3,1fr);gap:14px}}
.two{display:grid;gap:4px 40px}
@media (min-width:900px){.two{grid-template-columns:1fr 1fr}}
.pull{font:500 italic clamp(1.4rem,4.4vw,1.9rem)/1.2 var(--serif);color:var(--clay);margin:6px 0 18px;max-width:22em}
/* day */
.day{list-style:none;margin:22px 0 0;padding:0;display:grid;gap:14px}
.meal{display:grid;grid-template-columns:52px 1fr;gap:4px 14px;padding:16px;position:relative}
.meal .food{width:52px;height:52px;grid-row:span 3;color:var(--sage)}
.meal .when{font:700 .72rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--clay)}
.meal h3{font-size:1.3rem;font-weight:700;line-height:1.15}
.meal p{margin:.2em 0 .6em;font-size:.95rem;color:var(--soft)}
.meal .facts{grid-column:1/-1;display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;padding-top:10px;border-top:1.5px dashed var(--line)}
.meal .nums{font-weight:700;font-variant-numeric:tabular-nums}
.meal .nums small{font-weight:500;color:var(--soft)}
@media (min-width:1000px){
 .day{grid-template-columns:repeat(5,1fr);gap:12px}
 .meal{grid-template-columns:1fr;align-content:start}
 .meal .food{grid-row:auto;width:44px;height:44px;margin-bottom:6px}
 .meal .facts{grid-column:auto;margin-top:auto}
 .meal{display:flex;flex-direction:column}
}
.total{margin:14px 0 0;padding:16px 18px;border-radius:16px;background:var(--sage);color:#fff;display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center}
.total b{font:700 1.25rem/1.1 var(--serif)}
.total .lbl-onpace{background:#fff}
.swaps{margin-top:26px;padding:18px 20px}
.swaps h3{font-size:1.25rem;margin-bottom:.5em}
.swaps ul{margin:0;padding-left:1.1em}
.swaps li{margin:.35em 0}
.swaps li::marker{color:var(--clay2)}
/* recipes */
.recipes{list-style:none;margin:22px 0 0;padding:0;display:grid;gap:14px}
@media (min-width:760px){.recipes{grid-template-columns:repeat(2,minmax(0,1fr))}}
.recipe{display:flex;flex-direction:column;padding:18px 18px 16px}
.recipe .rh{display:flex;gap:16px;align-items:flex-start;margin-bottom:12px}
.recipe .rn{flex:none;font:800 2.6rem/1 var(--serif);color:var(--clay2);font-variation-settings:"SOFT" 100,"WONK" 1;min-width:1.4em}
.recipe h3{font-size:1.3rem;line-height:1.15;font-weight:700;padding-right:4px}
.recipe .rd{margin:.3em 0 0;color:var(--soft);font-size:.97rem}
.recipe .rf{margin-top:auto;display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;padding-top:10px;border-top:1.5px dashed var(--line)}
.recipe .rk{font-weight:700;font-variant-numeric:tabular-nums}
.recipe .rk small{font-weight:500;color:var(--soft);white-space:nowrap}
.recipe .lbl{transform:rotate(-3deg)}
.cart-steps li{line-height:1.45}
.addon{margin:18px 0 0;font:500 italic 1.15rem/1.35 var(--serif);color:var(--sage)}
.bigdl{margin:16px 0 4px;display:flex;flex-direction:column;align-items:flex-start;gap:8px}
.bigdl .btn{font-size:1.1rem;padding:1em 1.4em}
.bigdl small{color:var(--soft);font-size:.9rem}
/* score */
.formula{display:grid;gap:16px;margin:22px 0}
.fx{padding:22px 20px;background:var(--card);border:2.5px solid var(--sage);border-radius:20px;position:relative}
.fx .tag{position:absolute;top:-12px;left:18px;background:var(--paper);padding:0 8px;font:700 .72rem/1.6 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--sage)}
.fx .eq{font:700 clamp(1.4rem,5.6vw,2.2rem)/1.2 var(--serif);color:var(--sage)}
.fx .eq .op{color:var(--clay2);padding:0 .15em}
.fx p{margin:.6em 0 0;color:var(--soft)}
.pace{padding:20px;background:var(--clay);color:#fff;border-radius:20px;display:flex;gap:16px;align-items:center}
.pace .big{font:800 4.2rem/1 var(--serif);flex:none}
.pace p{margin:0;font-size:.98rem}
@media (min-width:900px){.formula{grid-template-columns:1.4fr 1fr}}
.legend{list-style:none;padding:0;margin:20px 0;display:grid;gap:10px}
.legend li{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;align-items:start;padding:14px 16px}
.legend .rng{font-weight:700;font-variant-numeric:tabular-nums;color:var(--sage)}
.legend p{grid-column:1/-1;margin:0;font-size:.95rem;color:var(--soft)}
@media (min-width:900px){.legend{grid-template-columns:repeat(5,1fr)}.legend li{grid-template-columns:1fr;align-content:start}.legend p{grid-column:auto}}
.legend-note{font:500 italic 1.2rem/1.3 var(--serif);color:var(--sage);margin:4px 0 26px}
/* calculator */
.calc{padding:20px;background:var(--wash);border:0;border-radius:20px;display:grid;gap:14px;margin:0 0 30px}
.calc h3{font-size:1.35rem}
.calc .row{display:flex;flex-wrap:wrap;gap:12px;align-items:end}
.calc label{display:flex;flex-direction:column;gap:4px;font-weight:600;font-size:.9rem;color:var(--sage)}
.calc input{font:700 1.35rem var(--sans);width:8.5em;max-width:100%;padding:.4em .55em;border:2px solid var(--sage2);border-radius:12px;background:#fff;color:var(--ink)}
.calc input:focus{outline:3px solid var(--clay2);outline-offset:1px}
.calc .out{display:flex;align-items:center;gap:12px;min-height:56px;flex-wrap:wrap}
.calc .out .score{font:800 2.6rem/1 var(--serif);color:var(--sage);font-variant-numeric:tabular-nums}
.calc .out .hint{color:var(--soft);font-size:.95rem}
/* tables */
.tbl-wrap{margin:14px 0 30px}
.tbl{width:100%;border-collapse:separate;border-spacing:0;background:var(--card);border:1.5px solid var(--line);border-radius:18px;overflow:hidden;font-size:.97rem}
.tcap{font:700 1.35rem/1.2 var(--serif);color:var(--sage);margin:0 0 10px}
.tbl th{font:700 .7rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--soft);text-align:left;padding:12px 14px;border-bottom:1.5px solid var(--line);background:#FBF7EE}
.tbl td{padding:11px 14px;border-bottom:1px solid #EEE7DA;vertical-align:middle}
.tbl tr:last-child td{border-bottom:0}
.tbl td.num{font-variant-numeric:tabular-nums;white-space:nowrap}
.tbl td.sc{font:700 1.05rem var(--serif);color:var(--sage);white-space:nowrap}
@media (max-width:640px){
 .tbl thead{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
 .tbl,.tbl tbody,.tbl tr,.tbl td{display:block}
 .tbl tr{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 12px;align-items:center;padding:12px 14px;border-bottom:1px solid #EEE7DA}
 .tbl td.num{grid-column:1;grid-row:2}
 .tbl td.sc{grid-column:1;grid-row:3}
 .tbl td.lb{grid-column:2;grid-row:2/4}
 .tbl tr:last-child{border-bottom:0}
 .tbl td{padding:0;border:0}
 .tbl td.f{grid-column:1/-1;font-weight:600}
 .tbl td.lb{justify-self:end;min-width:0}
 .tbl td.lb .lbl{white-space:nowrap}
 .tbl td.num::before{content:attr(data-h) " ";color:var(--soft);font-size:.8rem}
 .tbl td.sc::before{content:"Score ";font:500 .8rem var(--sans);color:var(--soft)}
}
.tips{list-style:none;padding:0;margin:14px 0 10px;display:grid;gap:12px}
.tips li{padding:16px 18px}
.tips b{display:block;font:700 1.15rem/1.2 var(--serif);color:var(--sage);margin-bottom:.2em}
@media (min-width:760px){.tips{grid-template-columns:repeat(2,1fr)}}
@media (min-width:1100px){.tips{grid-template-columns:repeat(4,1fr)}}
.dl{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:20px 0 6px;padding:16px 18px;border-radius:18px;background:var(--card);border:2px solid var(--sage)}
.dl .what{flex:1 1 220px;font-weight:600;color:var(--sage)}
.dl .what small{display:block;font-weight:400;color:var(--soft)}
.btn{display:inline-flex;align-items:center;gap:.5em;font:700 .95rem/1 var(--sans);padding:.8em 1.1em;border-radius:999px;border:2px solid var(--sage);background:var(--sage);color:#fff;text-decoration:none;cursor:pointer}
.btn .ic{width:1.15em;height:1.15em;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.btn:hover{background:var(--clay);border-color:var(--clay);color:#fff}
.btn.ghost{background:transparent;color:var(--sage)}
.btn.ghost:hover{background:var(--sage);color:#fff;border-color:var(--sage)}
/* workout */
.steps{list-style:none;margin:22px 0;padding:0;display:grid;gap:10px;counter-reset:s}
.steps li{display:flex;gap:14px;align-items:flex-start;padding:14px 16px;position:relative}
.steps .sn{flex:none;width:46px;height:46px;border-radius:50%;display:grid;place-items:center;background:var(--clay);color:#fff;font:800 1.5rem/1 var(--serif)}
@media (min-width:860px){.steps{grid-template-columns:repeat(3,1fr);gap:14px}.steps li:not(:last-child)::after{content:"";position:absolute;right:-12px;top:50%;width:10px;height:2px;background:var(--clay2)}}
.tracker{margin:6px 0 30px;padding:18px;border-radius:20px;background:var(--sage);color:#fff}
.tracker h3{color:#fff;font-size:1.3rem}
.tracker p{margin:.2em 0 12px;color:#D5E2D7;font-size:.92rem}
.tracker .slots{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.slot{appearance:none;border:2px solid #9FB8A6;background:transparent;color:#fff;border-radius:14px;padding:12px 6px;font:600 .92rem/1.2 var(--sans);cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:6px}
.slot .box{width:26px;height:26px;border-radius:8px;border:2px solid #CFE0D3;display:grid;place-items:center}
.slot .box .ic{width:18px;height:18px;fill:none;stroke:var(--sage);stroke-width:3;stroke-linecap:round;stroke-linejoin:round;opacity:0}
.slot[aria-pressed="true"]{background:var(--butter);color:var(--ink);border-color:var(--butter)}
.slot[aria-pressed="true"] .box{background:#fff;border-color:#fff}
.slot[aria-pressed="true"] .box .ic{opacity:1}
.tracker .status{margin:12px 0 0;font-weight:600;color:#fff;min-height:1.4em}
.pairs{display:grid;gap:18px}
.pair{padding:16px;border-radius:22px}
.pair-h{display:flex;align-items:baseline;gap:12px;margin:2px 4px 14px}
.pair-h .pn{white-space:nowrap;font:800 .74rem/1 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:#fff;background:var(--clay);padding:.45em .65em;border-radius:6px}
.pair-h h3{font-size:1.45rem}
@media (max-width:640px){.pair-h h3{font-size:1.25rem}}
.ex-row{display:grid;gap:12px}
@media (min-width:700px){.ex-row{grid-template-columns:1fr 1fr}}
.ex{background:var(--paper);border-radius:16px;padding:14px;display:flex;flex-direction:column}
.ex .fig{width:100%;max-width:220px;height:auto;align-self:center;color:var(--sage)}
.fig{fill:none;stroke:currentColor;stroke-width:3.2;stroke-linecap:round;stroke-linejoin:round}
.fig .fill{fill:currentColor;stroke:none}
.fig .band{stroke:var(--clay2);stroke-width:2;stroke-dasharray:4 3.5}
.fig .prop{stroke:#9AA79E;stroke-width:2.4}
.fig .ground{stroke:#BFB6A6;stroke-width:2}
.fig .thin{stroke-width:2}
.ex .tags{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0 4px}
.chip{white-space:nowrap;font:700 .66rem/1 var(--sans);letter-spacing:.1em;text-transform:uppercase;padding:.45em .6em;border-radius:6px;background:var(--wash);color:var(--sage)}
.chip.side{background:var(--claywash);color:var(--clay)}
.ex h4{font:700 1.08rem/1.25 var(--sans);margin:4px 0 8px;color:var(--ink)}
details.how{margin-top:auto;border-top:1.5px dashed var(--line);padding-top:8px}
details.how summary{cursor:pointer;font-weight:700;color:var(--sage);list-style:none;display:flex;align-items:center;gap:.4em;padding:4px 0}
details.how summary::-webkit-details-marker{display:none}
details.how summary::before{content:"+";display:inline-grid;place-items:center;width:1.4em;height:1.4em;border-radius:50%;background:var(--sage);color:#fff;font-size:.9rem;line-height:1}
details.how[open] summary::before{content:"–"}
details.how dl{margin:8px 0 0;font-size:.95rem}
details.how dt{font:700 .7rem/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--clay);margin-top:8px}
details.how dd{margin:2px 0 0}
.extras-h{margin:34px 0 6px;font-size:1.5rem}
.extras{list-style:none;padding:0;margin:12px 0 0;display:grid;gap:12px;grid-template-columns:1fr}
@media (min-width:600px){.extras{grid-template-columns:repeat(2,1fr)}}
@media (min-width:1000px){.extras{grid-template-columns:repeat(4,1fr)}}
.extra{padding:14px;display:flex;flex-direction:column;gap:6px}
.extra .fig{width:96px;height:auto;color:var(--sage)}
.extra h4{margin:0;font:700 1rem/1.25 var(--sans)}
.extra p{margin:0;font-size:.92rem;color:var(--soft)}
/* holds */
.points{list-style:none;padding:0;margin:20px 0;display:grid;gap:14px;counter-reset:p}
.points li{padding:18px 18px 16px;counter-increment:p;position:relative}
.points li::before{content:counter(p,upper-alpha);position:absolute;right:16px;top:12px;font:800 2rem/1 var(--serif);color:var(--wash)}
.points b{display:block;font:700 1.2rem/1.2 var(--serif);color:var(--sage);margin-bottom:.35em;padding-right:1.6em}
.points p{margin:0 0 .5em}
.points .src{font-size:.85rem}
@media (min-width:900px){.points{grid-template-columns:repeat(2,1fr)}}
/* snacks */
.snacks{list-style:none;padding:0;margin:20px 0;display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
.snack{padding:16px 14px;text-align:center;border-radius:20px;position:relative}
.snack:nth-child(odd){transform:rotate(-1deg)}.snack:nth-child(even){transform:rotate(1deg)}
.snack .fig{width:100%;max-width:150px;height:auto;color:var(--sage)}
.snack b{display:block;font:700 1.12rem/1.2 var(--serif);color:var(--sage)}
.snack span{font-size:.88rem;color:var(--soft)}
.snack .price{position:absolute;top:10px;right:10px;font:700 .64rem/1 var(--sans);letter-spacing:.1em;text-transform:uppercase;color:var(--clay);border:1.5px solid var(--clay2);border-radius:999px;padding:.4em .55em;background:#fff}
@media (min-width:860px){.snacks{grid-template-columns:repeat(4,1fr);gap:16px}}
/* fats + sleep */
.duo{display:grid;gap:14px;margin:20px 0}
.duo .card{padding:20px}
.duo h3{font-size:1.5rem;margin-bottom:.4em;display:flex;align-items:center;gap:10px}
.duo h3 .food{width:40px;height:40px;color:var(--clay2)}
@media (min-width:900px){.duo{grid-template-columns:1fr 1fr}}
.food{fill:none;stroke:currentColor;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}
.food .fill{fill:currentColor;stroke:none}
.sleepbox{display:grid;gap:18px;margin-top:10px}
.contrast{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:10px 0 18px;max-width:560px}
.contrast div{padding:16px;border-radius:16px;text-align:center}
.contrast .a{background:var(--sage);color:#fff}
.contrast .b{background:var(--card);border:1.5px solid var(--line)}
.contrast b{display:block;font:800 2.4rem/1 var(--serif)}
.contrast span{font-size:.88rem}
/* prompt */
.prompt{margin:20px 0 14px;border-radius:20px;background:#16211B;color:#E9EFE6;overflow:hidden}
.prompt .bar{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 12px 10px 18px;background:#22322A}
.prompt .bar > span{font:700 .72rem/1 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:#B9CBBE}
.prompt .btn{background:var(--butter);color:var(--ink);border-color:var(--butter);font-size:1rem;padding:.75em 1.2em}
.prompt .btn:hover{background:#fff;border-color:#fff;color:var(--ink)}
.prompt pre{margin:0;padding:18px;max-height:420px;overflow:auto;white-space:pre-wrap;word-wrap:break-word;font:400 .9rem/1.55 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.prompt pre:focus-visible{outline-offset:-3px}
.copied{color:var(--sage);font-weight:700;min-height:1.4em}
/* sources */
.srcs{display:grid;gap:18px 40px;margin:16px 0}
@media (min-width:900px){.srcs{grid-template-columns:1fr 1fr}}
.srcs h3{font:700 .78rem/1.2 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--clay);margin:0 0 8px}
.srcs ol{margin:0;padding-left:1.2em;font-size:.94rem}
.srcs li{margin:0 0 .7em}
.srcs li:target{background:var(--butter);border-radius:6px}
.disclaimer{margin:30px 0 0;padding:20px 0 0;border-top:1.5px solid var(--line);font-size:.92rem;color:var(--soft);max-width:48em}
.foot{padding-top:30px;padding-bottom:44px;color:var(--soft);font-size:.85rem;display:flex;flex-wrap:wrap;gap:8px 20px;justify-content:space-between}
.foot a{color:var(--soft)}
.toTop{position:fixed;right:14px;bottom:14px;z-index:15;width:46px;height:46px;border-radius:50%;background:var(--sage);color:#fff;display:grid;place-items:center;text-decoration:none;font-size:1.3rem;box-shadow:0 4px 14px rgba(0,0,0,.18);opacity:0;pointer-events:none;transition:opacity .2s}
.toTop.on{opacity:1;pointer-events:auto}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
@media print{
 .jump,.toTop,.tracker,.calc,.dl,.prompt .btn,.skip{display:none!important}
 body{background:#fff}
 .sec{break-inside:auto}
 details.how{display:block}
}
"""

PAGE_JS = r"""
(function(){
  // jump menu: highlight the section in view
  var links=[].slice.call(document.querySelectorAll('.jump a'));
  var map={};links.forEach(function(a){map[a.getAttribute('href').slice(1)]=a});
  var list=document.querySelector('.jump ol');
  function setCur(id){links.forEach(function(a){a.removeAttribute('aria-current')});var a=map[id];if(!a)return;a.setAttribute('aria-current','true');
    var l=a.offsetLeft-list.offsetLeft, r=l+a.offsetWidth; if(l<list.scrollLeft||r>list.scrollLeft+list.clientWidth){list.scrollTo({left:l-24,behavior:'smooth'})}}
  if('IntersectionObserver' in window){
    var vis={};var io=new IntersectionObserver(function(es){es.forEach(function(e){vis[e.target.id]=e.isIntersecting?e.boundingClientRect.top:null});
      var best=null,bt=1e9;Object.keys(vis).forEach(function(k){var t=vis[k];if(t!==null&&Math.abs(t-70)<bt){bt=Math.abs(t-70);best=k}});if(best)setCur(best)},{rootMargin:'-60px 0px -55% 0px'});
    Object.keys(map).forEach(function(id){var s=document.getElementById(id);if(s)io.observe(s)});
  }
  var top=document.querySelector('.toTop');
  window.addEventListener('scroll',function(){top.classList.toggle('on',window.scrollY>900)},{passive:true});

  // Protein Score calculator
  var p=document.getElementById('calc-p'),c=document.getElementById('calc-c'),out=document.getElementById('calc-out');
  var L={booster:['Booster','Lifts the whole day.'],onpace:['On Pace','Right on track.'],pairit:['Pair It','Good food. Add a Booster alongside.'],enjoy:['Just Enjoy It','Eat it, enjoy it, pair it with protein when you can.']};
  var icons={};document.querySelectorAll('#lbl-tpl .lbl').forEach(function(e){icons[e.dataset.k]=e.outerHTML});
  function calc(){var pv=parseFloat(p.value),cv=parseFloat(c.value);
    if(!(pv>=0)||!(cv>0)){out.innerHTML='<span class="hint">Type in protein grams and calories from any label.</span>';return}
    var s=pv/cv*100,k=s>=15?'booster':s>=12?'onpace':s>=8?'pairit':'enjoy';
    out.innerHTML='<span class="score">'+(Math.round(s*10)/10).toFixed(1)+'</span>'+icons[k]+'<span class="hint">'+L[k][1]+'</span>'}
  [p,c].forEach(function(i){i.addEventListener('input',calc)});calc();

  // Copy the prompt
  var cb=document.getElementById('copy-btn'),pre=document.getElementById('prompt-text'),msg=document.getElementById('copy-msg');
  function done(ok){msg.textContent=ok?'Copied. Paste it into Claude and fill in the brackets.':'Select the text in the box and copy it.';cb.querySelector('.t').textContent=ok?'Copied':'Copy';setTimeout(function(){cb.querySelector('.t').textContent='Copy'},2500)}
  cb.addEventListener('click',function(){var t=pre.innerText;
    if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(function(){done(true)},function(){fallback(t)})}else fallback(t)});
  function fallback(t){var ta=document.createElement('textarea');ta.value=t;ta.setAttribute('readonly','');ta.style.position='fixed';ta.style.opacity='0';document.body.appendChild(ta);ta.select();var ok=false;try{ok=document.execCommand('copy')}catch(e){}document.body.removeChild(ta);done(ok)}

  // Superset tracker: today only, kept on this device, nothing personal
  var key='hc-supersets', today=new Date().toDateString(), state={};
  try{var s=JSON.parse(localStorage.getItem(key)||'{}');if(s.d===today)state=s.v||{}}catch(e){}
  var slots=[].slice.call(document.querySelectorAll('.slot')),st=document.getElementById('track-status');
  function paint(){var n=0;slots.forEach(function(b){var on=!!state[b.dataset.s];b.setAttribute('aria-pressed',on);if(on)n++});
    st.textContent=n===0?'Nothing yet today.':n===1?'1 down. Two is the minimum.':n===2?'2 done. Minimum hit. One more is the goal.':'3 of 3. That’s the whole day.'}
  slots.forEach(function(b){b.addEventListener('click',function(){state[b.dataset.s]=!state[b.dataset.s];try{localStorage.setItem(key,JSON.stringify({d:today,v:state}))}catch(e){}paint()})});
  paint();
})();
"""


def kicker(n):
    return f'<div class="kicker"><span class="no">No. {n:02d}</span><span class="rule-l"></span></div>'


def sec(n, id_, title, body):
    n = [i for i, _ in NAV].index(id_) + 1
    return (f'<section class="sec" id="{id_}" aria-labelledby="{id_}-h"><div class="wrap">{kicker(n)}'
            f'<h2 id="{id_}-h">{title}</h2>{body}</div></section>')


def table(caption, rows, cid):
    h = (f'<div class="tbl-wrap"><h3 class="tcap" id="{cid}-h">{caption}</h3><table class="tbl" id="{cid}" aria-labelledby="{cid}-h">'
         '<thead><tr><th scope="col">Food</th><th scope="col">kcal / protein</th><th scope="col">Score</th>'
         '<th scope="col">Label</th></tr></thead><tbody>')
    for f, kp, s, l in rows:
        kp_cell = kp if kp != "—" else '<span aria-label="not listed">—</span>'
        h += (f'<tr><td class="f">{escape(f)}</td><td class="num" data-h="">{kp_cell}</td>'
              f'<td class="sc">{s}</td><td class="lb">{lbl_n(l)}</td></tr>')
    return h + '</tbody></table></div>'


SIDE_CHIP = ' <span class="chip side">Each side</span>'


def build_page():
    nav = "".join(f'<li><a href="#{i}"><span>{n:02d}</span>{t}</a></li>' for n, (i, t) in enumerate(NAV, 1))
    rules = "".join(
        f'<li class="rule">{food(ic)}<span class="n" aria-hidden="true">{n}</span>'
        f'<h2><span class="sr">Rule {n}: </span>{escape(t)}</h2><p>{b}</p></li>'
        for n, (ic, t, b) in enumerate(RULES, 1))

    hero = f'''<section id="rules" class="wrap hero" aria-labelledby="top-h">
<h1 id="top-h"><span class="pre">What Worked for Me</span><span class="big">Spoiler! It's <em>BORING</em></span></h1>
<p class="sub">My fitness and eating plan. Here's the whole thing — what I eat, how I move, and how to set it up for your own body. No magic, no meal kits, no 5 a.m. boot camp.</p>
<ol class="rules" aria-label="The four rules">{rules}</ol>
<div class="intro"><p>I didn't do anything secret. I did four boring things on purpose, every day, and let them add up. The trick was making each one small enough that I'd actually do it — and tracking enough to know it was working.</p></div>
<p class="plus"><b>Plus:</b> sleep, and keeping stress from running the show. Those two make the other four work.</p>
</section>'''

    stats = "".join(
        f'<div class="card stat{" hot" if hot else ""}{" wide" if len(v) > 6 else ""}"><span class="k">{k}</span>'
        f'<span class="v">{v}</span><span class="u">{u}</span></div>'
        for k, v, u, hot in STATS)
    s2 = sec(2, "numbers", "My numbers", f'''
<p class="lede">These are my daily targets. Yours will be different (see <a href="#yours">“Do it for your own body”</a> below), but here's what mine look like.</p>
<div class="stats">{stats}</div>
<div class="two"><div class="prose">
<p class="pull">Protein is the number I actually chase. Calories are the fence.</p>
<p>I set protein first, then calories, and let fat and carbs fill in around them.</p></div>
<div class="prose"><p>I think in weeks, not days. If Tuesday runs high, Wednesday runs a little lower, and the week still lands in range. One “bad” day doesn't mean anything. A bad month would.</p>
<p>I log everything in <a href="https://cronometer.com/" target="_blank" rel="noopener">Cronometer<span class="sr"> (opens in a new window)</span></a> and weigh in on a smart scale, mostly so I can see the trend instead of guessing. The numbers are just information.</p></div></div>''')

    meals = ""
    for ic, when, name, desc, kcal, prot, lab in MEALS:
        sc = float(prot) / kcal * 100
        meals += (f'<li class="card meal">{food(ic)}<span class="when">{when}</span><h3>{escape(name)}</h3>'
                  f'<p>{escape(desc)}</p><div class="facts"><span class="nums">{kcal} kcal / {prot} g protein '
                  f'<small>· score {sc:.1f}</small></span>{lbl_n(lab)}</div></li>')
    swaps = "".join(f"<li>{escape(s)}</li>" for s in SWAPS)
    s3 = sec(3, "day", "A typical day", f'''
<p class="lede">This is a real, normal weekday built from my food log. Days change, but the shape doesn't: a big protein anchor at every meal, then whatever else sounds good.</p>
<ol class="day">{meals}</ol>
<p class="total"><b>Day total: about 1,390 kcal / 177 g protein.</b> <span>Protein Score for the day: 12.7</span> {lbl("onpace", True)}</p>
<div class="card swaps"><h3>Swaps I use a lot</h3><ul>{swaps}</ul></div>''')

    recs = "".join(
        f'<li class="card recipe"><div class="rh"><span class="rn" aria-hidden="true">{i:02d}</span>'
        f'<div><h3><span class="sr">Recipe {i}: </span>{escape(n)}</h3><p class="rd">{escape(d)}</p></div></div>'
        f'<div class="rf"><span class="rk">{escape(k)} protein <small>· score {pr / kc * 100:.1f}</small></span>{lbl_n(l)}</div></li>'
        for i, (n, d, k, kc, pr, l) in enumerate(RECIPES, 1))
    s3b = sec(0, "recipes", "My meal prep recipes", f'''
<p class="lede">Most of my lunches and dinners come out of the freezer. I prep in big rounds, and every container is built protein-first with no added oil. These are the ones I make most.</p>
<ol class="recipes">{recs}</ol>
<p class="addon">Each recipe page shows one easy add-on that brings a Pair It meal up to On Pace.</p>
<div class="bigdl"><a class="btn" href="{PDF_RECIPES}" download>{icon("download")}Download the recipe booklet (PDF)</a>
<small>11 pages, US Letter, prints fine in black and white</small></div>''')

    csteps = "".join(f'<li class="card"><span class="sn" aria-hidden="true">{i}</span><span><span class="sr">Step {i}: </span>{escape(t)}</span></li>'
                     for i, t in enumerate(CART_STEPS, 1))
    s3c = sec(0, "cart", "Let Claude fill your cart", f'''
<p class="lede">I buy my meal prep groceries on Amazon Fresh. This file tells Claude exactly what I buy for each recipe in the booklet, so it can fill your cart for you.</p>
<h3 class="sr">How to use it</h3>
<ol class="steps cart-steps">{csteps}</ol>
<p class="note">Claude picks the cheapest in-stock match for each item, usually the Amazon store brand. It never places the order or changes your payment or address.</p>
<div class="bigdl"><a class="btn" href="{CART_MD}" download="meal-prep-amazon-fresh-cart.md" type="text/markdown">{icon("download")}Download the Amazon Fresh cart file (for Claude)</a>
<small>Markdown file, made for Claude</small></div>''')

    legend = "".join(
        f'<li class="card">{lbl(k)}<span class="rng">{r}</span><p>{escape(m)}</p></li>'
        for k, (n, r, m) in LABELS.items())
    tips = "".join(f'<li class="card"><b>{t}</b>{escape(b)}</li>' for t, b in TIPS)
    tpl = "".join(f'<span data-k="{k}" class="lbl lbl-{k}">{icon(k)}<span>{LABELS[k][0]}</span></span>'
                  for k in ("booster", "onpace", "pairit", "enjoy"))
    s4 = sec(4, "score", "The Protein Score", f'''
<p class="lede">I needed a fast way to answer “is this a good protein choice?” without doing math at the fridge. So I rate food by one number: grams of protein per 100 calories.</p>
<div class="formula">
 <div class="fx"><span class="tag">How to get it</span>
  <div class="eq">protein (g) <span class="op">÷</span> calories <span class="op">×</span> 100</div>
  <p>Example: a Premier shake is 30 g protein and 160 calories. 30 ÷ 160 × 100 = <b>18.8</b>.</p></div>
 <div class="pace"><span class="big" aria-hidden="true">12</span><p><b>My pace line is 12.</b> 170 g of protein in about 1,400 calories works out to about 12 per 100. Anything at 12 or above keeps me on track. Below 12 is fine, it just needs a partner.</p></div>
</div>
<h3 class="sr">The ratings</h3>
<ul class="legend">{legend}</ul>
<p class="legend-note">The rule that makes it work: the whole day averages out. One Booster carries a Just Enjoy It.</p>
<div class="calc" role="group" aria-labelledby="calc-h"><h3 id="calc-h">Try it: score any food</h3>
 <div class="row"><label for="calc-p">Protein (g)<input id="calc-p" type="number" inputmode="decimal" min="0" step="0.5" placeholder="30"></label>
 <label for="calc-c">Calories<input id="calc-c" type="number" inputmode="decimal" min="1" step="1" placeholder="160"></label></div>
 <div class="out" id="calc-out" aria-live="polite"></div>
 <div id="lbl-tpl" hidden>{tpl}</div>
</div>
{table("My go-to foods and their scores", FOODS, "t-foods")}
{table("Combos that turn a Pair It into a win", COMBOS, "t-combos")}
<h3 style="font-size:1.35rem">Staying full</h3>
<ul class="tips">{tips}</ul>
<p class="note">Numbers come from product labels (December 2026) and my own food log, rounded. Labels change, so check yours.</p>
<div class="dl"><span class="what">The Protein Score handout<small>One page, US Letter. Prints fine in black and white.</small></span>
<a class="btn" href="{PDF_SCORE}" download>{icon("download")}Download PDF</a>
<a class="btn ghost" href="/fitness/protein-score/">{icon("print")}Print it</a></div>''')

    steps = "".join(f'<li class="card"><span class="sn" aria-hidden="true">{i}</span><span><span class="sr">Step {i}: </span>{escape(s)}</span></li>'
                    for i, s in enumerate(STEPS, 1))
    pairs = ""
    for pn, (pname, exs) in enumerate(PAIRS, 1):
        tiles = ""
        for k, name, side, setup, hold, watch, _, _ in exs:
            chips = '<span class="chip">Lower</span>' if k in ("rdl", "goblet", "bridge", "split") else '<span class="chip">Upper</span>'
            chips += '<span class="chip">2 × 60 s</span>'
            if side:
                chips += '<span class="chip side">Each side</span>'
            tiles += (f'<div class="ex">{figure(k)}<div class="tags">{chips}</div><h4>{escape(name)}</h4>'
                      f'<details class="how"><summary>How to</summary><dl><dt>Setup</dt><dd>{escape(setup)}</dd>'
                      f'<dt>The hold</dt><dd>{escape(hold)}</dd><dt>Watch for</dt><dd>{escape(watch)}</dd></dl></details></div>')
        pairs += (f'<article class="card pair" aria-labelledby="pair{pn}"><div class="pair-h"><span class="pn">Pair {pn}</span>'
                  f'<h3 id="pair{pn}">{pname}</h3></div><div class="ex-row">{tiles}</div></article>')
    extras = "".join(
        f'<li class="card extra">{figure(k)}<h4>{escape(n)}{SIDE_CHIP if side else ""}</h4><p>{escape(t)}</p></li>'
        for k, n, t, _, side in EXTRAS)
    s5 = sec(5, "workout", "The workout: supersets, all day", f'''
<div class="two"><div class="prose">
<p class="lede">I don't do long workouts. I do supersets: one lower-body hold and one upper-body hold, back to back, about four or five minutes total. I aim for three a day — one in the morning, one at lunch, one after work. <b>Two is the minimum. Three is the goal.</b></p></div>
<div class="prose"><p>Almost everything is a hold: get into the hard position and stay there. Most holds are 2 sets of 60 seconds (one-leg moves: 60 seconds each side). I do it at home with a couple of kettlebells, resistance bands with a door anchor, a slant board, a low step and a stool. No gym.</p>
<p>My focus is my butt (glutes and hamstrings, the whole back of the body) and my tendons — knees, ankles, Achilles — because strong tendons are what let you keep training without getting hurt.</p></div></div>
<h3 style="font-size:1.35rem;margin-top:10px">How a superset works</h3>
<ol class="steps">{steps}</ol>
<div class="tracker" role="group" aria-labelledby="track-h"><h3 id="track-h">Today's supersets</h3>
<p>Tap one when it's done. Resets every day and only lives on your phone.</p>
<div class="slots">
<button type="button" class="slot" data-s="am" aria-pressed="false"><span class="box">{icon("check")}</span>Morning</button>
<button type="button" class="slot" data-s="noon" aria-pressed="false"><span class="box">{icon("check")}</span>Lunch</button>
<button type="button" class="slot" data-s="pm" aria-pressed="false"><span class="box">{icon("check")}</span>After work</button>
</div><p class="status" id="track-status" aria-live="polite"></p></div>
<div class="pairs">{pairs}</div>
<h3 class="extras-h">Tendon and glute extras</h3>
<p class="note">Add one when you have a spare two minutes.</p>
<ul class="extras">{extras}</ul>
<div class="dl"><span class="what">3 Tiny Workouts a Day — NO GYM<small>One page, US Letter, with a week check-off grid.</small></span>
<a class="btn" href="{PDF_WORKOUT}" download>{icon("download")}Download PDF</a>
<a class="btn ghost" href="/fitness/three-tiny-workouts/">{icon("print")}Print it</a></div>''')

    points = "".join(
        f'<li class="card"><b>{t}</b><p>{escape(b)}</p><span class="src">Source: '
        + ", ".join(f'<a href="{h}">{n}</a>' for n, h in srcs) + '</span></li>'
        for t, b, srcs in HOLDS)
    s6 = sec(6, "holds", "Why holds?", f'''
<ul class="points">{points}</ul>
<p class="note box">The general guidelines say adults should do muscle-strengthening work at least 2 days a week (<a href="#src-pag">source</a>). I do a little every day because small and frequent is what I'll actually stick with.</p>''')

    snacks = "".join(
        f'<li class="card snack"><span class="price" aria-hidden="true">2–5 min</span>{figure(k)}<b>{n}</b>'
        f'<span>{escape(d)}</span></li>' for k, n, d in SNACKS)
    s7 = sec(7, "cardio", "Cardio snacks (I hate cardio)", f'''
<p class="lede">I hate cardio. I also don't have a treadmill, and it's cold here half the year. So instead of a long walk, I do “cardio snacks”: a few minutes of something that gets my heart rate up, a few times a day.</p>
<h3 class="sr">My menu</h3>
<ul class="snacks" aria-label="My cardio snack menu">{snacks}</ul>
<p class="prose">A small study on short bursts of stair climbing spread through the day found they improved fitness in people who weren't exercising before (<a href="#src-jenkins">source</a>). You don't have to love it. You just have to do a little bit, a lot.</p>''')

    s8 = sec(8, "fats", "The fats I don't skip", f'''
<p class="lede">Because I eat low-fat to make room for protein, I'm picky about the fat I do eat.</p>
<div class="duo">
<div class="card"><h3>{food("fish")}Omega-3s</h3><p>I get mine from fatty fish — canned mackerel, a few times a week, usually on a bagel. That's why mackerel meals get their own label on my Protein Score: they're required, so they never get rated low. Most of us don't eat much fatty fish, and omega-3s matter for your heart and brain (<a href="#src-ods">source</a>).</p></div>
<div class="card"><h3><span class="lbl lbl-onpace" style="font-size:.95rem;letter-spacing:.04em">C15:0</span></h3><p>I also take a C15:0 (pentadecanoic acid) supplement. It's a saturated fatty acid found in small amounts in dairy fat, and researchers have been studying it as a possible essential fatty acid (<a href="#src-venn">source</a>). The research is newer and still growing, and much of it so far comes from scientists tied to a company that sells a C15:0 supplement. So file this under “what I do” while the science keeps working it out.</p></div>
</div>
<p class="note box">Talk to your doctor before adding supplements, especially if you take blood thinners or other medications.</p>''')

    s9 = sec(9, "sleep", "Sleep and stress <em style=\"font-weight:500\">(the part everybody skips)</em>", f'''
<div class="two"><div class="prose">
<p class="lede">This is the least exciting section and maybe the most important. In one study, people on the same diet lost much less fat — and more muscle — when they slept 5.5 hours a night than when they slept 8.5 (<a href="#src-nedeltcheva">source</a>). Same food. Different sleep.</p>
<div class="contrast" aria-hidden="true"><div class="a"><b>8.5</b><span>hours a night</span></div><div class="b"><b>5.5</b><span>hours a night</span></div></div>
</div><div class="prose">
<p>Adults need 7 or more hours a night (<a href="#src-cdcsleep">source</a>). My schedule moves around with my family's, so I don't always get them at the same time of day, but I protect the total.</p>
<p>Stress makes everything harder: sleep, hunger, motivation. I don't have a perfect answer. Short workouts during the day help me. So does not treating one off day like a disaster. I judge the week.</p></div></div>''')

    s10 = sec(10, "yours", "Want to do this for your body? Ask Claude.", f'''
<p class="lede">My numbers are mine. Yours depend on your size, your activity and your health. Copy the prompt below into Claude, fill in the brackets, and it'll help you build your own version.</p>
<div class="prompt"><div class="bar"><span>Copy this into Claude</span>
<button type="button" class="btn" id="copy-btn">{icon("copy")}<span class="t">Copy</span></button></div>
<pre id="prompt-text" tabindex="0" aria-label="Prompt to copy into Claude">{escape(PROMPT)}</pre></div>
<p class="copied" id="copy-msg" aria-live="polite"></p>
<p class="note box">If you have kidney disease, diabetes, are pregnant, or have a history of disordered eating, talk to your doctor before tracking calories or upping protein. If counting numbers makes food stressful for you, skip the counting and focus on the protein-first habit.</p>''')

    srcs = ""
    for grp, items in SOURCES:
        lis = "".join(
            f'<li id="src-{i}">{escape(a)} <a href="{u}" rel="noopener">{escape(t)}</a>{" " + escape(j) if j else ""}</li>'
            for i, a, t, j, u in items)
        srcs += f'<div><h3>{grp}</h3><ol>{lis}</ol></div>'
    s11 = sec(11, "sources", "Sources", f'''<div class="srcs">{srcs}</div>
<p class="disclaimer"><b>Not medical advice.</b> {escape(NOT_ADVICE)}</p>''')

    s1note = ""
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>What Worked for Me · Heather Chappell</title>
{ROBOTS}
<meta name="description" content="What I eat, how I move, and how to set it up for your own body: protein first, tiny strength workouts, a small calorie deficit and omega-3s.">
<meta property="og:title" content="What Worked for Me (Spoiler! It's boring)">
<meta property="og:description" content="The whole thing: what I eat, how I move, and how to set it up for your own body.">
<meta property="og:type" content="article">
<meta name="theme-color" content="#F7F2E8">
<link rel="preload" href="/fitness/fonts/fraunces-latin-full-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fitness/fonts/dm-sans-latin-opsz-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%232F4A3A'/%3E%3Cpath d='M9 18l7-7 7 7M9 24l7-7 7 7' fill='none' stroke='%23F4E2A6' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E">
<style>{BASE_CSS}{PAGE_CSS}</style>
</head>
<body>
<a class="skip" href="#main">Skip to the page</a>
<header class="wrap mast"><a class="home" href="/"><b>Heather Chappell</b></a><span class="private">For friends &amp; family</span></header>
<nav class="jump" aria-label="Jump to a section"><div class="wrap"><span class="jump-label" aria-hidden="true">Jump to</span><ol>{nav}</ol></div></nav>
<main id="main">
{hero}{s1note}{s2}{s3}{s3b}{s3c}{s4}{s5}{s6}{s7}{s8}{s9}{s10}{s11}
</main>
<footer class="wrap foot"><span>{SITE}</span><a href="#top-h">Back to the top</a></footer>
<a class="toTop" href="#top-h" aria-label="Back to the top">↑</a>
<script>{PAGE_JS}</script>
</body>
</html>
'''


# --------------------------------------------------------------------------
# Handouts
# --------------------------------------------------------------------------
SHEET_CSS = """
html,body{margin:0;background:#E9E3D6;color:var(--ink);font:400 10pt/1.38 var(--sans)}
.bar{max-width:8.5in;margin:0 auto;padding:16px 0;display:flex;gap:10px;flex-wrap:wrap;align-items:center;font-size:14px}
.bar a,.bar button{font:700 14px/1 var(--sans);padding:.75em 1.1em;border-radius:999px;border:2px solid var(--sage);background:var(--sage);color:#fff;text-decoration:none;cursor:pointer}
.bar a.ghost{background:transparent;color:var(--sage)}
.bar a:focus-visible,.bar button:focus-visible{outline:3px solid var(--clay2);outline-offset:2px}
.sheet{width:8.5in;height:11in;margin:0 auto 30px;background:#fff;padding:.45in .5in .4in;box-shadow:0 6px 30px rgba(0,0,0,.12);display:flex;flex-direction:column;overflow:hidden}
@media (max-width:8.6in){.sheet{transform-origin:top left}}
h1,h2,h3{font-family:var(--serif);font-variation-settings:"SOFT" 100,"WONK" 1;color:var(--sage);margin:0;line-height:1.05}
.top{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:2.5pt solid var(--sage);padding-bottom:8pt;margin-bottom:12pt}
.top h1{font-size:34pt;font-weight:800;letter-spacing:-.01em}
.top .by{font:700 7.5pt/1.3 var(--sans);letter-spacing:.16em;text-transform:uppercase;color:var(--soft);text-align:right}
.top .by b{display:block;font:600 italic 11pt/1.2 var(--serif);letter-spacing:0;text-transform:none;color:var(--clay)}
h2{font-size:13.5pt;font-weight:700;margin:0 0 5pt}
.kick{font:800 7pt/1 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--clay);margin:0 0 4pt}
.foot{margin-top:auto;padding-top:7pt;border-top:1pt solid #BDB5A6;font-size:7.6pt;color:var(--soft);display:flex;justify-content:space-between;gap:12pt}
.foot b{color:var(--sage)}
.fig{fill:none;stroke:currentColor;stroke-width:3.4;stroke-linecap:round;stroke-linejoin:round;color:var(--sage)}
.fig .fill{fill:currentColor;stroke:none}
.fig .band{stroke:#555;stroke-width:2.2;stroke-dasharray:4 3.5}
.fig .prop{stroke:#888;stroke-width:2.4}
.fig .ground{stroke:#aaa;stroke-width:2}
.lbl{font-size:7.2pt;padding:.4em .6em .37em;border-width:1.5pt}
table{border-collapse:collapse;width:100%}
@page{size:letter;margin:0}
@media print{
 html,body{background:#fff}
 .bar{display:none}
 .sheet{margin:0;box-shadow:none;width:8.5in;height:11in;page-break-after:avoid;break-after:avoid}
 *{-webkit-print-color-adjust:exact;print-color-adjust:exact}
}
"""

SCORE_CSS = """
.row1{display:grid;grid-template-columns:1.45fr 1fr;gap:12pt;margin-bottom:12pt}
.fx{border:2.5pt solid var(--sage);border-radius:12pt;padding:12pt 14pt 11pt}
.fx .eq{font:800 22pt/1.05 var(--serif);color:var(--sage);margin:2pt 0 6pt}
.fx .eq .op{color:var(--clay2)}
.fx p{margin:0;font-size:9pt;color:var(--soft)}
.pace{border-radius:12pt;padding:12pt 14pt;background:var(--clay);color:#fff;display:flex;gap:10pt;align-items:center;
background-image:repeating-linear-gradient(135deg,transparent 0 7pt,rgba(255,255,255,.12) 7pt 10pt)}
.pace .big{font:800 44pt/1 var(--serif)}
.pace b{display:block;font:700 7pt/1 var(--sans);letter-spacing:.14em;text-transform:uppercase;margin-bottom:4pt}
.pace p{margin:0;font-size:9pt;line-height:1.3}
.labels{display:grid;grid-template-columns:repeat(5,1fr);gap:7pt;margin-bottom:12pt}
.labels div{border:1pt solid #CFC7B8;border-radius:9pt;padding:8pt 8pt 7pt;display:flex;flex-direction:column;gap:4pt}
.labels .lbl{align-self:flex-start;white-space:normal;line-height:1.1}
.labels .r{font:700 10.5pt/1 var(--serif);color:var(--sage)}
.labels p{margin:0;font-size:7.7pt;line-height:1.3;color:var(--soft)}
.combo th{font:700 6.8pt/1 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--soft);text-align:left;padding:0 6pt 5pt;border-bottom:1.5pt solid var(--sage)}
.combo td{padding:5.2pt 6pt;border-bottom:.75pt solid #D9D2C4;font-size:9pt}
.combo td.s{font:700 10pt var(--serif);color:var(--sage);white-space:nowrap}
.combo td.n{white-space:nowrap;font-variant-numeric:tabular-nums}
.combo tr:nth-child(even) td{background:#F8F5EE}
.tips{display:grid;grid-template-columns:repeat(2,1fr);gap:7pt 14pt;margin:12pt 0 0;padding:0;list-style:none;counter-reset:t}
.tips li{counter-increment:t;padding-left:22pt;position:relative;font-size:8.8pt;line-height:1.35}
.tips li::before{content:counter(t);position:absolute;left:0;top:-1pt;width:15pt;height:15pt;border-radius:50%;border:1.5pt solid var(--sage);display:grid;place-items:center;font:700 8pt/1 var(--serif);color:var(--sage)}
.tips b{color:var(--sage)}
"""

WORK_CSS = """
.sheet{padding-top:.38in;padding-bottom:.34in}
.top{margin-bottom:9pt}
.top h1{font-size:26pt;white-space:nowrap}
.top h1 .dash{color:var(--clay2);padding:0 .08em}
.top h1 .nogym{color:var(--clay);font-style:italic}
.top .by{max-width:1.9in}
.intro{display:grid;grid-template-columns:1fr auto;gap:10pt;align-items:center;margin-bottom:6pt}
.intro p{margin:0;font-size:9.3pt}
.goal{border:2pt solid var(--clay);border-radius:999px;padding:5pt 11pt;font:700 9pt/1.2 var(--sans);color:var(--clay);text-align:center;white-space:nowrap}
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:7pt;list-style:none;margin:0 0 8pt;padding:0}
.steps li{display:flex;gap:7pt;align-items:center;border:1pt solid #CFC7B8;border-radius:9pt;padding:6pt 8pt;font-size:8.6pt;line-height:1.28}
.steps .n{flex:none;width:19pt;height:19pt;border-radius:50%;background:var(--clay);color:#fff;display:grid;place-items:center;font:800 10.5pt/1 var(--serif)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:8pt}
.pair{border:1.5pt solid var(--sage);border-radius:11pt;padding:7pt 9pt 8pt}
.pair h2{font-size:11.5pt;margin:0 0 4pt;display:flex;gap:6pt;align-items:baseline}
.pair h2 span{font:800 6.6pt/1 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:#fff;background:var(--sage);padding:3pt 4pt;border-radius:3pt}
.ex{display:grid;grid-template-columns:52pt 1fr;gap:6pt;align-items:center;padding:3pt 0}
.ex + .ex{border-top:.75pt dashed #C9C1B2;padding-top:5pt;margin-top:2pt}
.ex .fig{width:52pt;height:auto}
.ex b{display:block;font-size:8.6pt;line-height:1.2;color:var(--ink)}
.ex b i{white-space:nowrap;font-style:normal;font:700 6.4pt/1 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--clay);border:1pt solid var(--clay);border-radius:3pt;padding:1pt 3pt;margin-left:3pt;vertical-align:1pt}
.ex span{display:block;font-size:7.8pt;line-height:1.3;color:var(--soft)}
.ex span em{font-style:normal;font-weight:700;color:var(--sage)}
.extras{margin:8pt 0 0;display:grid;grid-template-columns:repeat(4,1fr);gap:4pt 10pt;list-style:none;padding:0}
.extras li{font-size:7.6pt;line-height:1.3;color:var(--soft)}
.extras b{display:block;color:var(--ink);font-size:8.1pt}
.week{margin-top:10pt;display:grid;grid-template-columns:1fr auto;gap:12pt;align-items:start}
.wk th{font:700 6.8pt/1 var(--sans);letter-spacing:.1em;text-transform:uppercase;color:var(--soft);padding:0 0 4pt;text-align:center}
.wk th.r{text-align:left;padding-right:6pt}
.wk td{text-align:center;padding:1.6pt 0}
.wk td.r{text-align:left;font-size:8.2pt;font-weight:600;color:var(--sage);padding-right:6pt;white-space:nowrap}
.wk .bx{display:inline-block;width:14pt;height:14pt;border:1.4pt solid var(--sage);border-radius:3pt}
.equip{width:2.15in;border:1pt dashed #A9A190;border-radius:9pt;padding:7pt 9pt;font-size:8pt;line-height:1.35}
.equip b{display:block;font:800 6.8pt/1 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--clay);margin-bottom:4pt}
"""


def sheet(title, css, body, pdf):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Heather Chappell</title>
{ROBOTS}
<style>{BASE_CSS}{SHEET_CSS}{css}</style></head>
<body>
<div class="bar"><button type="button" onclick="window.print()">Print</button>
<a class="ghost" href="{pdf}" download>Download PDF</a>
<a class="ghost" href="/fitness/">Back to the page</a></div>
<main class="sheet">{body}</main>
</body></html>
'''


def build_score():
    labels = "".join(
        f'<div>{lbl(k)}<span class="r">{r}</span><p>{escape(short)}</p></div>'
        for k, (n, r, m), short in zip(LABELS.keys(), LABELS.values(), [
            "Lifts the whole day. Build meals around these.",
            "Right on track.",
            "Good food. Add a Booster alongside.",
            "Fine sometimes. Pair it with protein when you can.",
            "Mackerel meals. Required, so they skip the grading."]))
    rows = "".join(
        f'<tr><td>{escape(f)}</td><td class="n">{kp}</td><td class="s">{s}</td><td>{lbl_n(l)}</td></tr>'
        for f, kp, s, l in COMBOS[:8])
    tips = "".join(f"<li><b>{t}</b> {escape(b)}</li>" for t, b in TIPS)
    body = f'''
<div class="top"><h1>The Protein Score</h1><div class="by">How I rate food at the fridge<b>Heather Chappell</b></div></div>
<div class="row1">
 <div class="fx"><p class="kick">The formula</p><div class="eq">protein <span class="op">÷</span> calories <span class="op">×</span> 100</div>
 <p>Grams of protein per 100 calories. Example: a 30 g, 160-calorie shake → 30 ÷ 160 × 100 = <b>18.8</b>.</p></div>
 <div class="pace"><span class="big">12</span><div><b>Pace line</b><p>Find your own pace line: your daily protein ÷ your daily calories × 100.</p></div></div>
</div>
<p class="kick">The five labels</p>
<div class="labels">{labels}</div>
<p class="kick">Combos that turn a Pair It into a win</p>
<table class="combo"><thead><tr><th>Combo</th><th>kcal / protein</th><th>Score</th><th>Label</th></tr></thead><tbody>{rows}</tbody></table>
<p class="kick" style="margin-top:12pt">Staying full</p>
<ul class="tips">{tips}</ul>
<p style="margin:10pt 0 0;font:500 italic 10.5pt/1.3 var(--serif);color:var(--sage)">The whole day averages out. One Booster carries a Just Enjoy It.</p>
<div class="foot"><span><b>{SITE}</b></span><span>Not medical advice. Check with your doctor before changing how you eat.</span></div>'''
    return sheet("The Protein Score", SCORE_CSS, body, PDF_SCORE)


def build_workout():
    steps = "".join(f'<li><span class="n">{i}</span>{escape(s)}</li>' for i, s in enumerate(STEPS, 1))
    grid = ""
    for pn, (pname, exs) in enumerate(PAIRS, 1):
        inner = ""
        for k, name, side, _, _, _, su, cue in exs:
            short = {"rdl": "Single-leg RDL hold, back foot on wall", "chest": "Door chest press, stretched hold",
                     "goblet": "Goblet squat hold, heels on slant board", "row": "Row hold",
                     "bridge": "Long-lever bridge hold", "triceps": "Overhead triceps hold",
                     "split": "Rear-foot-elevated split squat hold", "pulldown": "Seated door pulldown hold"}[k]
            inner += (f'<div class="ex">{figure(k, alt=True)}<div><b>{short}{"<i>each side</i>" if side else ""}</b>'
                      f'<span><em>Setup:</em> {escape(su)}</span><span><em>Cue:</em> {escape(cue)}</span></div></div>')
        grid += f'<div class="pair"><h2><span>Pair {pn}</span>{pname}</h2>{inner}</div>'
    extras = "".join(f"<li><b>{escape(n)}</b>{escape(line)}</li>" for _, n, _, line, _ in EXTRAS)
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    wk = '<table class="wk" aria-label="Week check-off grid"><thead><tr><th class="r"></th>' + "".join(f"<th>{d}</th>" for d in days) + "</tr></thead><tbody>"
    for slot in ["Morning", "Lunch", "After work"]:
        wk += f'<tr><td class="r">{slot}</td>' + '<td><span class="bx"></span></td>' * 7 + "</tr>"
    wk += "</tbody></table>"
    body = f'''
<div class="top"><h1>3 Tiny Workouts a Day<span class="dash">—</span><span class="nogym">NO GYM</span></h1><div class="by">Supersets of holds, at home<b>Heather Chappell</b></div></div>
<div class="intro"><p>One lower-body hold and one upper-body hold, back to back: about four or five minutes. Most holds are 2 sets of 60 seconds (one-leg moves: 60 seconds each side).</p>
<div class="goal">2 is the minimum. 3 is the goal.</div></div>
<p class="kick">How a superset works</p>
<ol class="steps">{steps}</ol>
<div class="grid">{grid}</div>
<p class="kick" style="margin-top:10pt">Tendon and glute extras · add one when you have a spare two minutes</p>
<ul class="extras" style="margin-top:0">{extras}</ul>
<div class="week"><div><p class="kick">This week · 2 is the minimum, 3 is the goal</p>{wk}</div>
<div class="equip"><b>Equipment</b>Kettlebell, resistance bands + door anchor, slant board or a folded towel under your heels, a step, a stool.</div></div>
<div class="foot"><span><b>{SITE}</b></span><span>Stop anything that causes sharp pain. Check with your doctor or physical therapist before starting a new program, especially with joint or heart issues.</span></div>'''
    return sheet("3 Tiny Workouts a Day — No Gym", WORK_CSS, body, PDF_WORKOUT)


REDIRECT = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>What Worked for Me</title>
<meta name="robots" content="noindex, nofollow">
<meta http-equiv="refresh" content="0; url=/fitness/">
<link rel="canonical" href="/fitness/"></head>
<body><p><a href="/fitness/">Go to the page</a></p>
<script>location.replace('/fitness/'+location.hash)</script></body></html>
'''

HTACCESS = '''# /fitness is a private page for friends and family: keep it (and the PDFs) out of search engines.
<IfModule mod_headers.c>
Header set X-Robots-Tag "noindex, nofollow, noarchive"
</IfModule>
AddType "text/markdown; charset=UTF-8" .md
<IfModule mod_headers.c>
<FilesMatch "\\.md$">
Header set Content-Disposition "attachment"
</FilesMatch>
</IfModule>
'''


def main():
    (OUT / "protein-score").mkdir(parents=True, exist_ok=True)
    (OUT / "three-tiny-workouts").mkdir(parents=True, exist_ok=True)
    (D / "how-i-lost-weight").mkdir(exist_ok=True)
    (OUT / "index.html").write_text(build_page())
    (OUT / "protein-score" / "index.html").write_text(build_score())
    (OUT / "three-tiny-workouts" / "index.html").write_text(build_workout())
    (OUT / ".htaccess").write_text(HTACCESS)
    (D / "how-i-lost-weight" / "index.html").write_text(REDIRECT)
    (D / "how-i-lost-weight" / ".htaccess").write_text(HTACCESS)
    print("wrote /fitness")


if __name__ == "__main__":
    main()
