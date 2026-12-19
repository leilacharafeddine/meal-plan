"""Builds the winter weeks (from 21 Dec 2026) as site-ready JSON and adds them to data.json.

Run:  python3 plan/build_winter.py   (from the repo root)

Winter rules (19 Dec 2026):
- Cooking happens at lunch only. Lunch dishes ~20 min, cooked x2 (today + tomorrow).
- Dinners are no-cook little plates. One smooth soup a week, as a lunch.
- No oven: air fryer, electric hob, microwave, rice cooker, hand blender.
- No lemon, no broccoli. Garlic: one small clove at most, optional.
- Less chicken (max one chicken dish a week). Eggs max 3 mornings, mixed into something.
- Lebanese bread + labneh from the Syrian shop. One soft cheese per week (labneh week / halloumi week).
- "See recipe" shows on lunches and dinners; on breakfasts only when showRecipe is set (e.g. pancakes).
"""
import json, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ANCHOR = dt.date(2026, 10, 5)  # same anchor as the site's natural-cycle calendar


def cycle_day(d):
    return (d - ANCHOR).days % 28 + 1


def phase(cd):
    if cd <= 5: return "Bleed (menstrual)"
    if cd <= 12: return "Follicular"
    if cd <= 16: return "Ovulation window"
    if cd <= 21: return "Luteal (early)"
    return "Luteal (late)"


FOCUS = {
    "Bleed (menstrual)": "Iron-rich food (spinach, red meat, lentils), warm meals, rest if tired.",
    "Follicular": "Fresh, lighter meals, lean protein. Good strength days.",
    "Ovulation window": "Colourful veg, lean protein. High energy.",
    "Luteal (early)": "Complex carbs and steady meals.",
    "Luteal (late)": "Warm, grounding meals: complex carbs, magnesium (almonds, oats, beans).",
}


def S(at, text):
    return {"at": at, "text": text}


def meal(slot, dish, note, equipment, ingredients, steps, light=False, showRecipe=None, leftoverOf=None, swaps=None):
    m = {"slot": slot, "light": light, "dish": dish, "note": note, "equipment": equipment,
         "ingredients": ingredients, "steps": steps}
    last = steps[-1]["at"] if steps else ""
    try:
        m["minutes"] = int(last.split("–")[-1].replace("min", "").strip())
    except ValueError:
        pass
    if showRecipe is not None: m["showRecipe"] = showRecipe
    if leftoverOf: m["leftoverOf"] = leftoverOf
    if swaps: m["swaps"] = swaps
    return m


def leftover(slot, of, extra_step="Plate and eat."):
    return meal(slot, of + " (leftover)", "Second portion of yesterday's lunch.", ["Microwave"], [],
                [S("0–3 min", "Microwave 2½–3 min, covered. Stir halfway."), S("3–4 min", extra_step)],
                leftoverOf=of)


# ---------------------------------------------------------------- breakfasts
B = {
    "labneh_plate": meal("Breakfast", "Labneh plate: za'atar, olives, cucumber & Lebanese bread", "Five minutes, no cooking.",
        ["Plate"],
        [["Labneh", "4 tbsp"], ["Za'atar", "1 tsp"], ["Olive oil", "1 tbsp"], ["Cucumber", "½"], ["Olives", "6"], ["Lebanese bread", "1"], ["Almonds", "10"]],
        [S("0–5 min", "Labneh on a plate. Olive oil and za'atar on top. Cucumber, olives, almonds and bread on the side.")]),
    "oats": meal("Breakfast", "Warm cinnamon oats with apple, chia & almonds", "Six minutes in the microwave.",
        ["Microwave", "Big bowl"],
        [["Oats", "50 g"], ["Milk", "250 ml"], ["Chia seeds", "1 tbsp"], ["Apple", "½"], ["Cinnamon", "½ tsp"], ["Labneh", "1 tbsp"], ["Almonds", "10"]],
        [S("0–1 min", "Big bowl: oats, milk, chia, cinnamon."), S("1–4 min", "Microwave 3 min. Stir halfway."),
         S("4–6 min", "Grate in the apple. Top with labneh and chopped almonds.")]),
    "banana_pancakes": meal("Breakfast", "Banana-oat pancakes with labneh & honey", "No flour. Ten minutes.",
        ["Hand blender + tall jug", "Non-stick frying pan"],
        [["Banana (ripe)", "1"], ["Egg", "1"], ["Oats", "40 g"], ["Chia seeds", "1 tsp"], ["Cinnamon", "pinch"], ["Butter", "for the pan"], ["Labneh", "2 tbsp"], ["Honey", "1 tsp"], ["Kiwi", "1"]],
        [S("0–2 min", "Tall jug: banana, egg, oats, chia, cinnamon. Blitz smooth with the hand blender."),
         S("2–3 min", "Non-stick pan, medium heat, a little butter. Let the batter rest while it heats."),
         S("3–9 min", "2 tbsp batter per pancake. Flip when bubbles appear, about 2 min a side."),
         S("9–10 min", "Stack. Top with labneh, honey and sliced kiwi.")],
        showRecipe=True),
    "zaatar_bread": meal("Breakfast", "Za'atar Lebanese bread with labneh & cucumber", "Six minutes.",
        ["Air fryer"],
        [["Lebanese bread", "1"], ["Za'atar", "1 tbsp"], ["Olive oil", "1 tbsp"], ["Labneh", "3 tbsp"], ["Cucumber", "½"], ["Olives", "4"]],
        [S("0–2 min", "Mix za'atar and olive oil. Spread over the bread."), S("2–6 min", "Air fryer, 180°C, 4 min until crisp at the edges. Serve with labneh, cucumber and olives.")]),
    "fluffy_pancakes": meal("Breakfast", "Fluffy pancakes with labneh, honey & kiwi", "Christmas breakfast. Twelve minutes.",
        ["Bowl + fork or whisk", "Non-stick frying pan"],
        [["Flour", "80 g"], ["Levadura química (baking powder)", "1 tsp"], ["Sugar", "1 tsp"], ["Salt", "pinch"], ["Egg", "1"], ["Milk", "120 ml"], ["Butter", "for the pan"], ["Labneh", "2 tbsp"], ["Honey", "1 tsp"], ["Kiwi", "1"]],
        [S("0–3 min", "Bowl: flour, levadura, sugar, salt. Whisk in the egg and milk until just smooth. A few lumps are fine."),
         S("3–4 min", "Non-stick pan, medium-low, a little butter."),
         S("4–11 min", "A small ladle per pancake. Flip when the top is full of bubbles, about 2 min a side. Lower the heat if they brown too fast."),
         S("11–12 min", "Stack. Top with labneh, honey and sliced kiwi.")],
        showRecipe=True),
    "mushroom_egg_toast": meal("Breakfast", "Buttery mushrooms with egg on toasted Lebanese bread", "Eight minutes.",
        ["Frying pan", "Air fryer (toast)"],
        [["Mushrooms, sliced", "100 g"], ["Butter", "10 g"], ["Egg", "1"], ["Lebanese bread", "1"], ["Parsley", "a little"]],
        [S("0–5 min", "Pan, medium-high, butter. Fry mushrooms until golden. Salt and pepper."),
         S("0–3 min", "Air fryer, 200°C, 3 min for the bread."),
         S("5–7 min", "Crack the egg into the pan. Stir through the mushrooms until just set."),
         S("7–8 min", "Spoon onto the bread. Parsley on top.")]),
    "labneh_honey_toast": meal("Breakfast", "Labneh toast with honey, almonds & kiwi", "Five minutes.",
        ["Air fryer (toast)"],
        [["Lebanese bread", "1"], ["Labneh", "3 tbsp"], ["Honey", "1 tsp"], ["Almonds", "10"], ["Chia seeds", "1 tsp"], ["Kiwi", "1"]],
        [S("0–3 min", "Air fryer, 200°C, 3 min for the bread."), S("3–5 min", "Spread labneh. Honey, chopped almonds, chia, sliced kiwi on top.")]),
}

# ---------------------------------------------------------------- lunches (cook x2)
PORK = "Pork tenderloin in mushroom sauce with brown rice"
LENTIL = "Red lentil & carrot soup with za'atar bread"
COUSCOUS = "Za'atar couscous with warm chickpeas, roasted veg & feta"

L = {
    "pork": meal("Lunch", PORK, "Cook ×2. Tomorrow's lunch is the second portion. Start the rice cooker first.",
        ["Rice cooker", "Frying pan"],
        [["Brown rice", "150 g"], ["Pork tenderloin (solomillo de cerdo)", "1 (~450 g)"], ["Mushrooms, sliced", "250 g"], ["Garlic (optional)", "1 small clove"],
         ["Nata para cocinar", "100 ml"], ["Caldo de pollo", "100 ml"], ["Mustard (optional)", "1 tsp"], ["Frozen peas", "2 handfuls"], ["Parsley", "a little"]],
        [S("Earlier", "Rice cooker: 150 g brown rice, water to the brown-rice line. Start it ~45 min before lunch; it runs on its own."),
         S("0–3 min", "Slice the pork into 2 cm rounds. Salt and pepper."),
         S("3–9 min", "Pan, high heat, a little oil. Sear the pork 3 min a side. Set aside."),
         S("9–14 min", "Same pan, medium. Mushrooms (and the garlic, if using), 5 min."),
         S("14–18 min", "Add nata, stock, mustard and peas. Pork back in. Simmer 4 min."),
         S("18–20 min", "Parsley on top. Plate half with rice. Box the other half for tomorrow.")]),
    "lentil": meal("Lunch", LENTIL, "This week's soup. Cook ×2: tomorrow's lunch is the second bowl.",
        ["Pot", "Hand blender", "Air fryer"],
        [["Red lentils", "150 g"], ["Onion", "1"], ["Carrots", "2"], ["Butter", "20 g"], ["Caldo de verduras", "800 ml"],
         ["Lebanese bread", "1"], ["Za'atar", "1 tsp"], ["Olive oil", "1 tbsp"], ["Pumpkin seeds", "1 tbsp"]],
        [S("0–5 min", "Chop onion and carrots. Pot, medium, butter. Soften 5 min."),
         S("5–7 min", "Rinse the lentils. Add with the stock. Bring to the boil."),
         S("7–18 min", "Simmer, lid half on, 11 min, until the lentils fall apart."),
         S("12–15 min", "Brush the bread with oil and za'atar. Air fryer, 200°C, 3 min. Break into pieces."),
         S("18–20 min", "Hand blender until completely smooth. Salt and pepper. One bowl now with pumpkin seeds and the za'atar bread; cool and fridge the other.")]),
    "couscous": meal("Lunch", COUSCOUS, "Cook ×2. Warm salad, served over a few leaves.",
        ["Air fryer", "Pot or kettle"],
        [["Couscous", "120 g"], ["Chickpeas (jar)", "1 jar"], ["Carrots", "2"], ["Courgette", "½ small"], ["Onion", "1"], ["Caldo de verduras", "150 ml"],
         ["Za'atar", "2 tbsp"], ["Feta (from your fridge)", "100 g"], ["Almonds", "30 g"], ["Butter", "1 knob"], ["Salad leaves", "1 handful"]],
        [S("0–2 min", "Cut carrots into thin coins, courgette and onion into chunks. Drain the chickpeas."),
         S("2–14 min", "Air fryer, 200°C, 12 min: veg and chickpeas with olive oil and 1 tbsp za'atar. Shake halfway."),
         S("4–9 min", "Heat the stock. Pour over the couscous, cover 5 min. Fluff with butter."),
         S("14–18 min", "Mix everything with the rest of the za'atar and a drizzle of oil. Plate half over leaves; feta and almonds on top. Box the rest.")]),
    "salmon": meal("Lunch", "Air-fryer salmon with alioli, crispy potatoes & warm salad", "Fresh today, one portion. Move the frozen fillet to the fridge on Saturday night.",
        ["Air fryer"],
        [["Frozen salmon fillet (thaw in the fridge overnight)", "1 (~125 g)"], ["Potatoes", "2 small (~250 g)"], ["Olive oil", "1 tbsp"], ["Salad leaves", "1 handful"], ["Cucumber", "½"], ["Alioli", "1 tbsp"]],
        [S("0–2 min", "Cut potatoes into small chunks. Oil and salt."),
         S("2–12 min", "Air fryer, 200°C, 10 min: potatoes."),
         S("12–20 min", "Push potatoes to one side. Salmon skin-down next to them. 200°C, 8 min."),
         S("20–22 min", "Leaves and cucumber on the plate. Hot salmon and potatoes on top so they warm the salad. Spoon of alioli.")]),
}

# ---------------------------------------------------------------- dinners (no cooking)
D = {
    "feta_plate": meal("Dinner", "Feta, olives, cucumber & Lebanese bread with almonds", "No cooking.",
        ["Plate"],
        [["Feta", "50 g"], ["Olives", "6"], ["Cucumber", "½"], ["Lebanese bread", "1"], ["Almonds", "10"], ["Olive oil", "drizzle"]],
        [S("0–5 min", "Feta and cucumber on a plate. Olive oil and black pepper. Olives, almonds and bread on the side.")], light=True),
    "labneh_plate": meal("Dinner", "Labneh with za'atar, cucumber & olives", "No cooking.",
        ["Plate"],
        [["Labneh", "4 tbsp"], ["Za'atar", "1 tsp"], ["Olive oil", "1 tbsp"], ["Cucumber", "½"], ["Olives", "6"], ["Lebanese bread", "1"]],
        [S("0–5 min", "Labneh on a plate, a well in the middle. Olive oil and za'atar. Cucumber, olives and bread on the side.")], light=True),
    "pepper_feta": meal("Dinner", "Roasted pepper & feta on Lebanese bread, olives", "No cooking.",
        ["Plate"],
        [["Roasted red pepper (jar)", "1"], ["Feta", "40 g"], ["Lebanese bread", "1"], ["Olives", "6"], ["Almonds", "10"]],
        [S("0–5 min", "Tear the bread. Top with pepper strips and crumbled feta. Olive oil. Olives and almonds on the side.")], light=True),
    "out": meal("Dinner", "Christmas Eve: dinner out", "Not at home tonight.", [], [], [], light=True),
    "labneh_piquillo": meal("Dinner", "Labneh with piquillo spread & Lebanese bread", "No cooking. Uses the piquillo bruschetta (sweet, not spicy).",
        ["Plate"],
        [["Labneh", "4 tbsp"], ["Piquillo bruschetta", "2 tbsp"], ["Lebanese bread", "1"], ["Cucumber", "½"], ["Almonds", "10"]],
        [S("0–5 min", "Spread labneh on a plate. Piquillo spread on top. Bread, cucumber and almonds on the side.")], light=True),
}

# ---------------------------------------------------------------- week 1
def T(cls, typ, time, note=None):
    t = {"class": cls, "type": typ, "time": time}
    if note: t["note"] = note
    return t


def build_w52():
    mon = dt.date(2026, 12, 21)
    names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    plan = [
        (T("GAP · VivaGym Bruc", "strength", "08:00"), [B["labneh_plate"], L["pork"], D["feta_plate"]]),
        (T("GAP · Passeig de Sant Joan or Bruc", "strength", "Bruc 07:00", "Choose the night before. Half a banana before a 07:00 class."),
         [B["oats"], leftover("Lunch", PORK), D["labneh_plate"]]),
        (T("GAP · VivaGym Bruc", "strength", "08:00"), [B["banana_pancakes"], L["lentil"], D["pepper_feta"]]),
        (T("Pilates · Passeig de Sant Joan", "pilates", "08:00"), [B["zaatar_bread"], leftover("Lunch", LENTIL, "Pumpkin seeds on top. Eat."), D["out"]]),
        (T("V-Power · VivaGym Bruc", "strength", "07:00", "Christmas Day: check the gym app, classes may be cancelled."),
         [B["fluffy_pancakes"], L["couscous"], D["labneh_plate"]]),
        (T("Rest or an easy walk", "rest", ""), [B["mushroom_egg_toast"], leftover("Lunch", COUSCOUS, "Plate over a few leaves, feta on top."), D["pepper_feta"]]),
        (T("Rest", "rest", ""), [B["labneh_honey_toast"], L["salmon"], D["labneh_piquillo"]]),
    ]
    days = []
    for i, (training, meals) in enumerate(plan):
        d = mon + dt.timedelta(days=i)
        cd = cycle_day(d)
        ph = phase(cd)
        days.append({"day": names[i], "date": d.isoformat(), "training": training,
                     "cycle": {"day": cd, "phase": ph, "focus": FOCUS[ph]},
                     "meals": [json.loads(json.dumps(m)) for m in meals]})

    # Prices: Mercadona online shop (Barcelona), checked 19 Dec 2026. "est." = not online, estimated.
    shopping = [
        {"category": "Fruta y verdura", "items": [
            ["Champiñones laminados limpios", "2 trays (320 g each) · €4.22"], ["Zanahorias", "1 kg bag · €1.20"],
            ["Cebollas (if you have none)", "1 kg bag · €1.40"], ["Calabacín verde", "1 · ~€0.76"], ["Pepino", "2 · €0.70"],
            ["Patatas", "2 small, loose · ~€0.60 est."], ["Ensalada brotes tiernos", "1 bag · €1.20"],
            ["Plátano de Canarias", "3 · ~€1.32"], ["Kiwi verde", "4 · ~€1.60"], ["Manzana Golden", "1 · ~€0.42"]]},
        {"category": "Carne y pescado", "items": [["Solomillo de cerdo", "1 pack (~620 g) · ~€4.84"]]},
        {"category": "Huevos, lácteos y refrigerados", "items": [
            ["Nata ligera para cocinar Hacendado", "pack of 3 × 200 ml · €1.85"], ["Leche semidesnatada", "1 L · €0.83"],
            ["Huevos grandes L (if you're out)", "6 · €1.80"]]},
        {"category": "Despensa", "items": [["Aceitunas negras sin hueso", "1 jar · €1.05"], ["Pimientos rojos asados en tiras", "pack of 3 · €1.35"]]},
        {"category": "Congelados", "items": [
            ["Lomos de salmón sin piel Hacendado", "250 g (2 fillets: this Sunday + one spare) · €5.95"],
            ["Guisante muy tierno", "300 g · €1.05"]]},
        {"category": "Tienda siria (you buy)", "items": [
            ["Labneh", "1 large tub · ~€4 est."], ["Lebanese bread", "2 packs (freeze one) · ~€3 est."],
            ["Red lentils (not sold at Mercadona)", "500 g · ~€2 est. (skip if you have some)"]]},
        {"category": "Check pantry", "items": [
            ["Brown rice", "150 g"], ["Couscous", "120 g"], ["Chickpeas", "1 jar"],
            ["Caldo de verduras", "~1 L"], ["Caldo de pollo", "100 ml"], ["Feta (in your fridge)", "~200 g"],
            ["Za'atar", "plenty"], ["Almonds", "~100 g"], ["Pumpkin seeds", "1 tbsp"], ["Chia seeds", "a few tbsp"],
            ["Oats", "90 g"], ["Flour + levadura química", "80 g + 1 tsp"], ["Butter", "~50 g"], ["Honey, cinnamon", ""],
            ["Alioli", "1 tbsp"], ["Piquillo bruschetta", "2 tbsp"], ["Garlic (optional)", "1 small clove"],
            ["Parsley (dried is fine)", "a pinch"], ["Olive oil", ""]]},
    ]

    return {
        "id": "2026-W52",
        "label": "21 – 27 December 2026",
        "index": "Week 52",
        "tagline": "Winter week 1 · labneh week. Pork, red lentil soup, za'atar couscous, salmon Sunday. No cooking at night.",
        "cycle": {"mode": "natural (practice — currently on the pill)", "anchor": "Day 1 = Mon 5 Oct 2026, 28-day cycle, bleed Mon–Fri",
                  "summary": "Late luteal; period expected Mon 28 Dec – Fri 1 Jan, so next week is the iron week."},
        "soupRule": "One smooth blended soup a week, eaten as lunch for 2 days. No chunks in the soup; toppings go on top.",
        "budget": "About €32 at Mercadona (about €29 if you already have onions and eggs) plus about €9 at the Syrian shop.",
        "snack": "Budget: about €32 at Mercadona + ~€9 at the Syrian shop. Chia: 1 tbsp a day in oats, pancakes or on labneh. Before a 07:00 class: half a banana or 3 dates.",
        "days": days,
        "shopping": shopping,
    }


STANDING = {
    "cookingFor": "One person. Lunch is cooked ×2: today's lunch and tomorrow's. Dinners are no-cook little plates.",
    "avoid": [
        "Cooking at night: dinners are no-cook plates",
        "Chunky soups: one smooth blended soup a week, as lunch",
        "Oven dishes and pizza (no oven: air fryer, hob, microwave only)",
        "Lemon",
        "More than one small clove of garlic (low blood pressure)",
        "Broccoli (nausea)",
        "Chicken more than once a week",
        "Minced-meat dishes (meatballs and burgers are fine)",
        "Tomato sauce as the base of a dish (a little for flavour is fine)",
        "Sweet potato or courgette as the main ingredient",
        "Cold salads: side salads only some days, always with something hot on top",
        "Plain eggs every day: eggs max 3 mornings, mixed into something",
        "Lots of raw tomato, cilantro, spicy food, heavy Indian-style spice blends",
        "Canned tuna, edamame, tropical fruit, peanut butter",
    ],
    "note": "Dishes about 20 minutes. Spinach and iron-rich food in period weeks. Lebanese bread and labneh from the Syrian shop. One soft cheese per week (labneh week, then halloumi week). Shopping at Mercadona.",
}

TIMING = [
    {"meal": "Breakfast", "window": "After class", "reason": "~08:15 after a 07:00 class, ~09:15 after an 08:00 class. Half a banana before a 07:00 class."},
    {"meal": "Lunch", "window": "14:00 — 16:00", "reason": "The biggest meal, and the only one you cook."},
    {"meal": "Dinner", "window": "20:00 — 21:00", "reason": "Light, no-cook plate."},
]


def main():
    week = build_w52()
    (ROOT / "plan" / f"{week['id']}.json").write_text(json.dumps(week, ensure_ascii=False, indent=2) + "\n")
    data_path = ROOT / "data.json"
    data = json.loads(data_path.read_text())
    data["weeks"] = [w for w in data["weeks"] if w["id"] != week["id"]] + [week]
    data["standing"] = STANDING
    data["timing"] = TIMING
    data_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print("wrote", week["id"], "with", sum(len(d["meals"]) for d in week["days"]), "meals")


if __name__ == "__main__":
    main()
