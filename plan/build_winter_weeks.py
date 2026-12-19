"""Winter weeks 2–6 (28 Dec 2026 – 31 Jan 2027). Imported by build_winter.py.

Same rules as week 1 (see build_winter.py), plus:
- Cheese rotation: halloumi weeks (W53, W02, W04) and labneh weeks (W01, W03).
  Labneh is homemade from plain kefir + salt, so labneh weeks buy kefir, never labneh.
- Period weeks (W53, W04): spinach and iron-rich food.
- Max one chicken dish a week; eggs on 3 mornings at most.
- Shopping list in English with Bonpreu prices (Bonpreu, Carrer d'Ausiàs Marc 23; she no longer shops at Mercadona).
  Bonpreu's online shop blocks automated reads, so prices not checked by hand are Mercadona's +5%, marked "~".
  "~" marks an estimate (loose produce, Syrian shop).
"""
import datetime as dt
import re

from build_winter import (S, meal, leftover, B, L, D, T, PORK, LENTIL, cycle_day, phase, FOCUS)

# ---------------------------------------------------------------- price catalogue
# key: (English name, what to buy, price in €, estimated?)
CAT = {
    "mushrooms": ("Sliced mushrooms", "1 tray", 2.11, False),
    "carrots": ("Carrots", "1 kg", 1.20, False),
    "onions": ("Onions (if none)", "1 kg", 1.40, False),
    "courgette": ("Courgette", "1", 0.76, False),
    "cucumber": ("Cucumber", "1", 0.35, False),
    "potato": ("Potatoes", "1", 0.30, False),
    "leaves": ("Salad leaves", "1 bag", 1.20, False),
    "spinach_baby": ("Baby spinach", "1 bag", 1.15, False),
    "banana": ("Bananas", "1", 0.23, False),
    "kiwi": ("Kiwis", "1", 0.40, False),
    "apple": ("Apple", "1", 0.42, False),
    "red_pepper": ("Red pepper", "1", 1.02, False),
    "pumpkin": ("Pumpkin chunks", "1 tray, 560 g", 2.24, False),
    "pork": ("Pork tenderloin", "1 pack", 4.84, False),
    "beef": ("Beef steaks (for frying)", "1 pack, 550 g", 10.01, False),
    "chicken": ("Boneless chicken thighs", "1 pack, 550 g", 3.74, False),
    "turkey": ("Turkey breast fillets", "1 pack", 5.16, False),
    "meatballs": ("Pork meatballs", "1 pack (14)", 4.55, False),
    "burgers": ("Beef burgers", "1 pack of 4", 5.90, False),
    "ham": ("Diced ham", "2 × 100 g", 2.65, False),
    "kefir": ("Plain kefir, for labneh", "2 × 500 g", 2.20, False),
    "cream": ("Light cooking cream", "3 × 200 ml", 1.85, False),
    "milk": ("Milk", "1 L", 0.83, False),
    "eggs": ("Eggs", "6", 1.80, False),
    "hummus": ("Hummus", "1 tub", 1.05, False),
    "feta": ("Feta cubes", "1 tub", 2.50, False),
    "burrata": ("Burrata", "1", 2.20, False),
    "olives": ("Black olives, pitted", "1 jar", 1.05, False),
    "peppers_jar": ("Roasted red peppers", "3 jars", 1.35, False),
    "white_beans": ("White beans (cooked, jar)", "1 jar", 0.75, False),
    "chickpeas": ("Chickpeas (cooked, jar)", "1 jar", 0.80, False),
    "lentils_jar": ("Lentils (cooked, jar)", "1 jar", 0.90, False),
    "crispy_onion": ("Crispy fried onions", "1 tub", 1.15, False),
    "salmon": ("Salmon fillets", "2", 5.95, False),
    "peas": ("Peas", "300 g", 1.05, False),
    "spinach_frozen": ("Spinach portions", "450 g", 0.95, False),
    "green_beans": ("Green beans", "1 kg", 1.30, False),
    "halloumi": ("Halloumi", "1 block", 3.50, True),
    "red_lentils": ("Red lentils (if none)", "500 g", 2.00, True),
    "crackers": ("Thin Lebanese bread", "1 pack", 1.50, True),
}

SECTION = {
    "Fruit & veg": ["mushrooms", "carrots", "onions", "courgette", "cucumber", "potato", "leaves", "spinach_baby",
                    "banana", "kiwi", "apple", "red_pepper", "pumpkin"],
    "Meat & fish": ["pork", "beef", "chicken", "turkey", "meatballs", "burgers", "ham"],
    "Eggs, dairy & chilled": ["kefir", "cream", "milk", "eggs", "hummus", "feta", "burrata"],
    "Cupboard": ["olives", "peppers_jar", "white_beans", "chickpeas", "lentils_jar", "crispy_onion"],
    "Frozen": ["salmon", "peas", "spinach_frozen", "green_beans"],
    "Syrian shop (you buy)": ["crackers", "halloumi", "red_lentils"],
}


# Bonpreu prices checked on 19 Dec 2026 (supermarket comparison). Everything else: Mercadona price +5%, shown with "~".
BONPREU = {
    "banana": 0.23,          # sold by the piece
    "kefir": 2.20,           # 2 × 500 g at €1.10
    "mushrooms": 1.71,       # €5.35/kg, ~320 g tray
    "pork": 5.12,            # €8.25/kg
    "salmon": 5.95, "milk": 0.83, "olives": 1.05, "peas": 1.05,
    "carrots": 1.45, "onions": 1.65, "cucumber": 0.55, "eggs": 2.05,
    "peppers_jar": 1.99,     # one bigger jar
    # checked by Leila on Bonpreu's online shop, 19 Dec 2026
    "courgette": 0.79, "potato": 0.49, "leaves": 1.15, "kiwi": 0.39, "apple": 0.59,
    "cream": 1.75,           # Bonpreu nata para cocinar, 3 × 200 ml
}
STORE = "Bonpreu"
STORE_LINE = "Bonpreu · Carrer d'Ausiàs Marc 23"
PRICE_NOTE = "~ = estimate, not yet checked at Bonpreu."


def price_of(key):
    name, unit, price, est = CAT[key]
    if key in BONPREU:
        return BONPREU[key], est
    if key in SECTION["Syrian shop (you buy)"]:
        return price, est
    return round(price * 1.05, 2), True


def euro(x):
    return "€" + f"{x:.2f}"


# Which bought item covers which recipe ingredient (first match wins; checked in this order).
MATCH = [
    ("_oil", r"olive oil"),
    ("crispy_onion", r"crispy (fried )?onion"),
    ("onions", r"\bonions?\b"),
    ("mushrooms", r"mushroom"),
    ("carrots", r"carrot"),
    ("courgette", r"courgette"),
    ("cucumber", r"cucumber"),
    ("potato", r"potato"),
    ("leaves", r"salad leaves"),
    ("spinach_frozen", r"frozen spinach|spinach portion"),
    ("spinach_baby", r"spinach"),
    ("banana", r"banana"),
    ("kiwi", r"kiwi"),
    ("apple", r"\bapple"),
    ("peppers_jar", r"roasted red pepper"),
    ("red_pepper", r"red pepper"),
    ("pumpkin", r"pumpkin(?! seed)"),
    ("pork", r"pork tenderloin"),
    ("meatballs", r"meatball"),
    ("burgers", r"burger"),
    ("beef", r"\bbeef"),
    ("chicken", r"chicken thigh"),
    ("turkey", r"turkey"),
    ("ham", r"\bham\b"),
    ("kefir", r"kefir|labneh"),
    ("cream", r"cooking cream|nata"),
    ("milk", r"\bmilk\b"),
    ("eggs", r"\beggs?\b"),
    ("hummus", r"hummus"),
    ("feta", r"\bfeta\b"),
    ("burrata", r"burrata"),
    ("olives", r"\bolives?\b"),
    ("white_beans", r"white beans?"),
    ("chickpeas", r"chickpea"),
    ("red_lentils", r"red lentil"),
    ("lentils_jar", r"lentil"),
    ("salmon", r"salmon"),
    ("peas", r"\bpeas\b"),
    ("green_beans", r"green beans?"),
    ("crackers", r"lebanese bread"),
    ("halloumi", r"halloumi"),
]

# Spanish or long recipe names -> the plain English name on the list.
RENAME = {
    "caldo de verduras": "Vegetable stock", "caldo de pollo": "Chicken stock", "nata para cocinar": "Cooking cream",
    "levadura química": "Baking powder", "sweet paprika": "Paprika", "garlic": "Garlic (1 small clove, optional)",
    "egg": "Eggs", "parsley": "Parsley (dried is fine)", "salt": "Salt & pepper",
}

QTY = re.compile(r"^(\d+(?:\.\d+)?|½)\s*(g|ml|tbsp|tsp)?$")


def _clean(name):
    base = re.sub(r"\s*\(.*?\)", "", name).strip()
    base = RENAME.get(base.lower(), base[:1].upper() + base[1:])
    if re.search(r"freezer|frozen, thawed", name.lower()):
        base += " (freezer)"
    return base


def _covered(name, buy):
    low = name.lower()
    for key, rx in MATCH:
        if re.search(rx, low):
            return key in buy and not key.startswith("_")
    return False


def _sum_qty(qtys):
    """Add up what can be added (g, ml, spoons, plain counts); otherwise show the first wording."""
    qtys = [q for q in qtys if q]
    if not qtys:
        return ""
    sums = {}
    for q in qtys:
        m = QTY.match(q)
        if not m:
            continue
        n = 0.5 if m.group(1) == "½" else float(m.group(1))
        unit = m.group(2) or ""
        if unit == "tbsp":
            unit, n = "tsp", n * 3
        sums[unit] = sums.get(unit, 0) + n
    if not sums:
        return qtys[0]
    parts = []
    for unit, n in sums.items():
        if unit == "tsp" and n >= 3:
            parts.append(f"{round(n / 3 * 2) / 2:g} tbsp")
        else:
            parts.append(f"{n:g} {unit}".strip())
    return " + ".join(parts)


def at_home(meals, buy, extra=()):
    """Every ingredient the week's recipes use that isn't bought this week, so she can tick what she has."""
    found = {}
    for day in meals:
        for m in day:
            for name, qty in m.get("ingredients", []):
                if _covered(name, buy):
                    continue
                found.setdefault(_clean(name), []).append(qty)
    for name, qty in extra:
        found.setdefault(name, []).append(qty)
    found.setdefault("Olive oil", [])
    found.setdefault("Salt & pepper", [])
    return [[n, _sum_qty(q)] for n, q in sorted(found.items(), key=lambda kv: kv[0].lower())]


def cracker_packs(meals):
    uses = sum(1 for day in meals for m in day for n, _ in m.get("ingredients", []) if n == "Thin Lebanese bread")
    return max(1, -(-uses // 12)) if uses else 0


def budget_text(total, syrian):
    return f"About €{total} at {STORE}" + (f" plus about €{syrian} at the Syrian shop." if syrian else ". Nothing needed from the Syrian shop.")


HOME = "At home: tick what you have"


def shopping(buy, meals, extra_home=()):
    """buy: {key: count or (count, note)}. Crackers are counted from the meals.
    Everything else the recipes need goes under HOME so nothing is missing from the list."""
    buy = dict(buy)
    packs = cracker_packs(meals)
    if packs:
        buy["crackers"] = packs
    if any(re.search("labneh", n.lower()) for day in meals for m in day for n, _ in m.get("ingredients", [])):
        extra_home = list(extra_home) + [("Salt (for the labneh)", "")]
    used = {k for day in meals for m in day for n, _ in m.get("ingredients", []) for k, rx in MATCH[:1] + MATCH if re.search(rx, n.lower())}
    unused = set(buy) - used
    if unused:
        print("  bought but not in any recipe:", sorted(unused))
    out, total, syrian = [], 0.0, 0.0
    for section, keys in SECTION.items():
        items = []
        for k in keys:
            if k not in buy:
                continue
            n = buy[k]
            note = ""
            if isinstance(n, tuple):
                n, note = n
            name, unit, _, _ = CAT[k]
            price, est = price_of(k)
            if k == "peppers_jar":
                unit = "1 jar"
            cost = price * n
            if section.startswith("Syrian"):
                syrian += cost
            else:
                total += cost
            if unit == "1":
                amount = str(n)
            elif unit == "1 small":
                amount = f"{n} small"
            elif n == 1:
                amount = unit
            elif unit.startswith("1 ") and "," not in unit and "(" not in unit:
                amount = f"{n} {unit[2:]}s"
            else:
                amount = f"{n} × {unit}"
            label = name + (f" ({note})" if note else "")
            items.append([label, f"{amount} · {'~' if est else ''}{euro(cost)}"])
        if items:
            out.append({"category": section, "items": items})
    out.append({"category": HOME, "items": at_home(meals, buy, extra_home)})
    return out, round(total), round(syrian)


# ---------------------------------------------------------------- extra breakfasts (halloumi weeks)
B2 = {
    "halloumi_bread": meal("Breakfast", "Air-fried halloumi with cucumber, olives & thin Lebanese bread", "Ten minutes.",
        ["Air fryer"],
        [["Halloumi", "3 slices (~60 g)"], ["Thin Lebanese bread", "½"], ["Cucumber", "½"], ["Olives", "5"], ["Za'atar", "1 tsp"], ["Olive oil", "drizzle"]],
        [S("0–2 min", "Slice the halloumi 1 cm thick. Brush with a little oil."),
         S("2–10 min", "Air fryer, 200°C, 8 min, flip halfway."),
         S("10–11 min", "Plate with cucumber, olives and bread. Za'atar and olive oil on top.")]),
    "chia_pudding": meal("Breakfast", "Chia pudding with kiwi & almonds", "Made the night before.",
        ["Jar (fridge overnight)", "Microwave (optional)"],
        [["Chia seeds", "2 tbsp"], ["Milk", "150 ml"], ["Honey", "1 tsp"], ["Cinnamon", "pinch"], ["Kiwi", "1"], ["Almonds", "10"]],
        [S("Night before", "Jar: chia, milk, honey, cinnamon. Stir, wait 2 min, stir again. Fridge."),
         S("0–2 min", "Stir. Microwave 1 min if you want it warm."),
         S("2–3 min", "Top with sliced kiwi and chopped almonds.")]),
    "oats_plain": meal("Breakfast", "Warm cinnamon oats with apple, chia & almonds", "Six minutes in the microwave.",
        ["Microwave", "Big bowl"],
        [["Oats", "50 g"], ["Milk", "250 ml"], ["Chia seeds", "1 tbsp"], ["Apple", "½"], ["Cinnamon", "½ tsp"], ["Honey", "1 tsp"], ["Almonds", "10"]],
        [S("0–1 min", "Big bowl: oats, milk, chia, cinnamon."), S("1–4 min", "Microwave 3 min. Stir halfway."),
         S("4–6 min", "Grate in the apple. Honey and chopped almonds on top.")]),
    "banana_pancakes_h": meal("Breakfast", "Banana-oat pancakes with honey & kiwi", "No flour. Ten minutes.",
        ["Hand blender + tall jug", "Non-stick frying pan"],
        [["Banana (ripe)", "1"], ["Egg", "1"], ["Oats", "40 g"], ["Chia seeds", "1 tsp"], ["Cinnamon", "pinch"], ["Butter", "for the pan"], ["Honey", "1 tsp"], ["Kiwi", "1"]],
        [S("0–2 min", "Tall jug: banana, egg, oats, chia, cinnamon. Blitz smooth with the hand blender."),
         S("2–3 min", "Non-stick pan, medium heat, a little butter."),
         S("3–9 min", "2 tbsp batter per pancake. Flip when bubbles appear, about 2 min a side."),
         S("9–10 min", "Stack. Honey and sliced kiwi on top.")],
        showRecipe=True),
    "fluffy_pancakes_h": meal("Breakfast", "Fluffy pancakes with honey & banana", "Twelve minutes.",
        ["Bowl + fork or whisk", "Non-stick frying pan"],
        [["Flour", "80 g"], ["Baking powder", "1 tsp"], ["Sugar", "1 tsp"], ["Salt", "pinch"], ["Egg", "1"], ["Milk", "120 ml"], ["Butter", "for the pan"], ["Honey", "1 tsp"], ["Banana", "½"]],
        [S("0–3 min", "Bowl: flour, baking powder, sugar, salt. Whisk in the egg and milk until just smooth."),
         S("3–4 min", "Non-stick pan, medium-low, a little butter."),
         S("4–11 min", "A small ladle per pancake. Flip when the top bubbles, about 2 min a side."),
         S("11–12 min", "Stack. Honey and sliced banana on top.")],
        showRecipe=True),
    "bulgari_toast": meal("Breakfast", "Bulgari cheese & za'atar on thin Lebanese bread", "Four minutes, no cooking.",
        ["Plate"],
        [["Bulgari cheese", "50 g"], ["Thin Lebanese bread", "½"], ["Za'atar", "1 tsp"], ["Olive oil", "1 tbsp"], ["Cucumber", "½"]],
        [S("0–4 min", "Crumble the Bulgari onto the bread. Olive oil and za'atar on top. Cucumber on the side.")]),
    "spinach_egg_toast": meal("Breakfast", "Mushroom, spinach & egg with thin Lebanese bread", "Eight minutes.",
        ["Frying pan"],
        [["Mushrooms, sliced", "80 g"], ["Baby spinach", "1 handful"], ["Butter", "10 g"], ["Egg", "1"], ["Thin Lebanese bread", "½"]],
        [S("0–4 min", "Pan, medium-high, butter. Fry the mushrooms until golden."),
         S("4–5 min", "Add the spinach. Wilt 1 min."),
         S("5–7 min", "Crack in the egg. Stir through until just set."),
         S("7–8 min", "Plate. Bread on the side.")]),
}

# ---------------------------------------------------------------- extra dinners (no cooking)
D2 = {
    "hummus_plate": meal("Dinner", "Hummus, roasted pepper, cucumber & thin Lebanese bread", "No cooking.",
        ["Plate"],
        [["Hummus", "4 tbsp"], ["Roasted red pepper (jar)", "½"], ["Cucumber", "½"], ["Thin Lebanese bread", "½"], ["Olives", "5"], ["Almonds", "10"]],
        [S("0–5 min", "Hummus on a plate, olive oil on top. Pepper strips, cucumber, olives, almonds and bread around it.")], light=True),
    "bulgari_plate": meal("Dinner", "Bulgari cheese, cucumber, olives & almonds", "No cooking.",
        ["Plate"],
        [["Bulgari cheese", "50 g"], ["Cucumber", "½"], ["Olives", "6"], ["Almonds", "10"], ["Thin Lebanese bread", "½"]],
        [S("0–5 min", "Slice the Bulgari. Plate with cucumber, olives, almonds and bread. Olive oil on the cheese.")], light=True),
    "pepper_bulgari": meal("Dinner", "Roasted pepper & Bulgari on thin Lebanese bread", "No cooking.",
        ["Plate"],
        [["Roasted red pepper (jar)", "1"], ["Bulgari cheese", "40 g"], ["Thin Lebanese bread", "½"], ["Olives", "5"]],
        [S("0–5 min", "Tear the bread. Top with pepper strips and crumbled Bulgari. Olive oil. Olives on the side.")], light=True),
    "feta_hummus": meal("Dinner", "Feta, hummus & cucumber plate", "No cooking.",
        ["Plate"],
        [["Feta", "40 g"], ["Hummus", "3 tbsp"], ["Cucumber", "½"], ["Thin Lebanese bread", "½"], ["Olives", "5"]],
        [S("0–5 min", "Hummus and feta on a plate. Olive oil and za'atar. Cucumber, olives and bread on the side.")], light=True),
    "nye": meal("Dinner", "New Year's Eve: free", "Out, or your own plan tonight.", [], [], [], light=True),
}

# ---------------------------------------------------------------- lunches
CHICKPEA_SOUP = "Chickpea & spinach soup with crispy halloumi"
BEEF = "Beef, pepper & spinach stir-fry with rice"
MUJADDARA = "Quick mujaddara: lentils, rice & crispy onion with Bulgari"
MUSH_SOUP = "Creamy mushroom & white bean soup"
CHICKEN = "Paprika chicken, potato & green bean traybake"
MEATBALLS = "Meatballs in mushroom gravy with couscous"
PEA_SOUP = "Pea & potato soup with crispy ham"
HALLOUMI_CC = "Halloumi, chickpea & roasted veg couscous"
PUMPKIN_SOUP = "Pumpkin & white bean soup"
TURKEY = "Paprika turkey with quinoa & peas"
ESPINACAS = "Spinach & chickpeas with a soft egg over couscous"
BEEF2 = "Beef, pepper & spinach stir-fry with rice"

L2 = {
    "chickpea_soup": meal("Lunch", CHICKPEA_SOUP, "This week's soup. Cook ×2. Iron for your period week.",
        ["Pot", "Hand blender", "Air fryer"],
        [["Onion", "1"], ["Butter", "15 g"], ["Chickpeas (jar)", "1 jar"], ["Frozen spinach", "4 portions (~150 g)"], ["Vegetable stock", "600 ml"],
         ["Sweet paprika", "1 tsp"], ["Halloumi", "60 g, cubed"]],
        [S("0–5 min", "Chop the onion. Pot, medium, butter. Soften 5 min."),
         S("5–7 min", "Add the drained chickpeas, frozen spinach, stock and paprika."),
         S("7–17 min", "Simmer 10 min."),
         S("8–16 min", "Air fryer, 200°C, 8 min: halloumi cubes with a drop of oil."),
         S("17–19 min", "Hand blender until completely smooth. Salt and pepper."),
         S("19–20 min", "One bowl now with half the halloumi on top. Cool and fridge the rest.")]),
    "beef": meal("Lunch", BEEF, "Cook ×2. Iron-rich. Use 300 g of the beef and freeze the rest for week 6.",
        ["Rice cooker", "Frying pan"],
        [["White rice", "150 g"], ["Beef steaks", "300 g"], ["Red pepper", "1"], ["Onion", "1"], ["Baby spinach", "1 bag (100 g)"],
         ["Soy sauce (optional)", "1 tbsp"], ["Sweet paprika", "½ tsp"]],
        [S("0–2 min", "Rinse the rice. Rice cooker, 300 ml water. Start."),
         S("2–5 min", "Slice the beef into thin strips. Slice the pepper and onion."),
         S("5–9 min", "Pan, high heat, a little oil. Sear the beef 3–4 min. Set aside."),
         S("9–15 min", "Same pan. Pepper and onion, 6 min."),
         S("15–17 min", "Beef back in with the spinach, paprika and soy. Toss until the spinach wilts."),
         S("17–20 min", "Plate half with rice. Box the other half.")]),
    "mujaddara": meal("Lunch", MUJADDARA, "Cook ×2. Lebanese classic, the quick way.",
        ["Rice cooker", "Frying pan"],
        [["Brown rice", "150 g"], ["Lentils (cooked, jar)", "1 jar"], ["Crispy fried onions", "4 tbsp"], ["Onion", "½"], ["Baby spinach", "1 handful"],
         ["Bulgari cheese", "60 g"], ["Cucumber", "1"], ["Olive oil", "2 tbsp"]],
        [S("Earlier", "Rice cooker: 150 g brown rice to the brown-rice line. Start ~45 min before lunch."),
         S("0–6 min", "Slice half an onion. Pan, medium, olive oil. Fry until soft and golden."),
         S("6–10 min", "Add the drained lentils and the cooked rice. Salt and pepper. Warm through 4 min."),
         S("10–12 min", "Stir in the spinach until it wilts."),
         S("12–14 min", "Plate half. Crispy onions and crumbled Bulgari on top, cucumber on the side. Box the rest (onions separately).")]),
    "mush_soup": meal("Lunch", MUSH_SOUP, "This week's soup. Cook ×2.",
        ["Pot", "Hand blender"],
        [["Mushrooms, sliced", "400 g"], ["Onion", "1"], ["Butter", "20 g"], ["White beans (jar)", "1 jar"], ["Chicken stock", "600 ml"],
         ["Cooking cream", "50 ml"], ["Thyme", "pinch"], ["Almonds", "20 g"], ["Labneh", "2 tbsp"]],
        [S("0–5 min", "Chop the onion. Pot, medium, butter. Soften 5 min."),
         S("5–10 min", "Add the mushrooms and thyme. Cook 5 min."),
         S("10–17 min", "Add the drained beans and stock. Simmer 7 min."),
         S("17–19 min", "Stir in the cream. Hand blender until completely smooth. Salt and pepper."),
         S("19–20 min", "One bowl with a spoon of labneh and chopped almonds. Cool and fridge the rest.")]),
    "chicken": meal("Lunch", CHICKEN, "Cook ×2. Your one chicken meal this week.",
        ["Air fryer", "Microwave"],
        [["Boneless chicken thighs", "1 pack (~550 g)"], ["Potatoes", "3 small"], ["Frozen green beans", "250 g"],
         ["Sweet paprika", "1 tsp"], ["Oregano", "1 tsp"], ["Olive oil", "1 tbsp"]],
        [S("0–3 min", "Cut potatoes into small chunks. Toss chicken and potatoes with oil, paprika, oregano, salt."),
         S("3–21 min", "Air fryer, 200°C, 18 min. Shake and turn the chicken halfway."),
         S("15–19 min", "Microwave the green beans with a splash of water, covered, 4 min."),
         S("21–22 min", "Plate half. Box the other half.")]),
    "meatballs": meal("Lunch", MEATBALLS, "Cook ×2. Use 7 meatballs and freeze the other 7 for week 5.",
        ["Frying pan with lid", "Pot or kettle"],
        [["Pork meatballs", "7"], ["Mushrooms, sliced", "200 g"], ["Onion", "1"], ["Chicken stock", "250 ml"], ["Cooking cream", "50 ml"],
         ["Sweet paprika", "½ tsp"], ["Couscous", "120 g"], ["Butter", "1 knob"]],
        [S("0–6 min", "Pan, medium-high, a little oil. Brown the meatballs all over, 6 min."),
         S("6–10 min", "Add the sliced onion and mushrooms. Cook 4 min."),
         S("10–18 min", "Add stock and paprika. Lid on, simmer 8 min."),
         S("12–17 min", "Heat 150 ml water or stock. Pour over the couscous, cover 5 min, fluff with butter."),
         S("18–20 min", "Stir the cream into the gravy. Plate half over couscous. Box the rest.")]),
    "meatballs_frozen": meal("Lunch", MEATBALLS, "Cook ×2. The meatballs are in your freezer from week 3. Thaw them in the fridge the night before.",
        ["Frying pan with lid", "Pot or kettle"],
        [["Pork meatballs (from the freezer)", "7"], ["Mushrooms, sliced", "200 g"], ["Onion", "1"], ["Chicken stock", "250 ml"], ["Cooking cream", "50 ml"],
         ["Sweet paprika", "½ tsp"], ["Couscous", "120 g"], ["Butter", "1 knob"]],
        [S("Night before", "Move the meatballs from the freezer to the fridge."),
         S("0–6 min", "Pan, medium-high, a little oil. Brown the meatballs all over, 6 min."),
         S("6–10 min", "Add the sliced onion and mushrooms. Cook 4 min."),
         S("10–18 min", "Add stock and paprika. Lid on, simmer 8 min."),
         S("12–17 min", "Heat 150 ml water or stock. Pour over the couscous, cover 5 min, fluff with butter."),
         S("18–20 min", "Stir the cream into the gravy. Plate half over couscous. Box the rest.")]),
    "pea_soup": meal("Lunch", PEA_SOUP, "This week's soup. Cook ×2.",
        ["Pot", "Hand blender", "Frying pan"],
        [["Frozen peas", "300 g"], ["Onion", "1"], ["Potato", "1 small"], ["Butter", "15 g"], ["Chicken stock", "600 ml"], ["Diced ham", "100 g"]],
        [S("0–5 min", "Chop the onion and potato small. Pot, medium, butter. Soften 5 min."),
         S("5–13 min", "Add the stock. Simmer 8 min until the potato is soft."),
         S("13–15 min", "Add the peas. Cook 2 min."),
         S("10–14 min", "Dry pan, medium-high. Crisp the ham, 3–4 min."),
         S("15–17 min", "Hand blender until completely smooth. Pepper."),
         S("17–18 min", "One bowl with half the crispy ham on top. Cool and fridge the rest.")]),
    "halloumi_cc": meal("Lunch", HALLOUMI_CC, "Cook ×2. Warm, over a few leaves.",
        ["Air fryer", "Pot or kettle"],
        [["Couscous", "120 g"], ["Chickpeas (jar)", "1 jar"], ["Halloumi", "120 g"], ["Carrots", "2"], ["Courgette", "½ small"], ["Red pepper", "1"],
         ["Vegetable stock", "150 ml"], ["Za'atar", "2 tbsp"], ["Salad leaves", "1 handful"]],
        [S("0–3 min", "Carrots into thin coins, courgette and pepper into chunks, halloumi into cubes. Drain the chickpeas."),
         S("3–15 min", "Air fryer, 200°C, 12 min: veg and chickpeas with oil and 1 tbsp za'atar. Halloumi in for the last 6 min."),
         S("5–10 min", "Heat the stock. Pour over the couscous, cover 5 min, fluff."),
         S("15–18 min", "Mix with the rest of the za'atar and a drizzle of oil. Plate half over leaves. Box the rest.")]),
    "pumpkin_soup": meal("Lunch", PUMPKIN_SOUP, "This week's soup. Cook ×2.",
        ["Pot", "Hand blender"],
        [["Pumpkin chunks", "1 tray (560 g)"], ["Onion", "1"], ["Butter", "15 g"], ["White beans (jar)", "1 jar"], ["Vegetable stock", "600 ml"],
         ["Labneh", "2 tbsp"], ["Pumpkin seeds", "1 tbsp"]],
        [S("0–5 min", "Chop the onion. Pot, medium, butter. Soften 5 min."),
         S("5–17 min", "Add the pumpkin and stock. Simmer 12 min until soft."),
         S("13–17 min", "Add the drained beans for the last 4 min."),
         S("17–19 min", "Hand blender until completely smooth. Salt and pepper."),
         S("19–20 min", "One bowl with a swirl of labneh and pumpkin seeds. Cool and fridge the rest.")]),
    "turkey": meal("Lunch", TURKEY, "Cook ×2. Cook 200 g quinoa: the extra goes in Sunday's salmon bowl.",
        ["Pot", "Frying pan"],
        [["Quinoa", "200 g"], ["Turkey breast fillets", "3 (~300 g)"], ["Frozen peas", "150 g"], ["Onion", "1"], ["Chicken stock", "100 ml"],
         ["Sweet paprika", "1 tsp"]],
        [S("0–15 min", "Rinse the quinoa. Pot with 400 ml water and salt, simmer 15 min. Drain."),
         S("2–4 min", "Cut the turkey into strips. Paprika, salt, a little oil."),
         S("4–10 min", "Pan, high heat. Turkey 5–6 min until cooked through. Set aside."),
         S("10–14 min", "Same pan. Sliced onion 3 min, then peas and stock, 2 min."),
         S("14–16 min", "Turkey back in. Toss."),
         S("16–18 min", "Plate half with quinoa. Box the other half and the spare quinoa.")]),
    "salmon_quinoa": meal("Lunch", "Salmon & quinoa bowl with cucumber & labneh", "Fresh today. Uses the spare quinoa from Friday.",
        ["Air fryer", "Microwave"],
        [["Salmon fillet (frozen, thawed)", "1"], ["Quinoa (cooked, from Friday)", "1 cup"], ["Cucumber", "½"], ["Labneh", "2 tbsp"], ["Za'atar", "1 tsp"], ["Salad leaves", "1 handful"]],
        [S("Night before", "Move a salmon fillet from the freezer to the fridge."),
         S("0–10 min", "Air fryer, 200°C, 10 min: salmon, skin-down, a drop of oil and salt."),
         S("7–9 min", "Microwave the quinoa, covered, 2 min."),
         S("10–12 min", "Bowl: leaves, warm quinoa, salmon, cucumber. Labneh and za'atar on top.")]),
    "salmon_spinach": meal("Lunch", "Air-fryer salmon with buttery spinach couscous", "Fresh today. The spare salmon fillet in your freezer.",
        ["Air fryer", "Frying pan", "Kettle"],
        [["Salmon fillet (frozen, thawed)", "1"], ["Couscous", "60 g"], ["Baby spinach", "1 handful"], ["Butter", "10 g"]],
        [S("Night before", "Move the salmon fillet from the freezer to the fridge."),
         S("0–10 min", "Air fryer, 200°C, 10 min: salmon, skin-down, a drop of oil and salt."),
         S("1–6 min", "Bowl: couscous, pinch of salt, 60 ml boiling water. Lid on 5 min."),
         S("6–8 min", "Pan, butter, spinach. Wilt 1–2 min. Fluff the couscous and stir the spinach in."),
         S("10–12 min", "Salmon on the couscous. Olive oil and a pinch of za'atar.")]),
    "burrata": meal("Lunch", "Warm mushroom & burrata salad with crispy chickpeas", "Fresh today. A Sunday treat.",
        ["Frying pan", "Air fryer"],
        [["Burrata", "1"], ["Mushrooms, sliced", "150 g"], ["Butter", "10 g"], ["Roasted red pepper (jar)", "1"], ["Salad leaves", "1 handful"],
         ["Za'atar", "1 tsp"], ["Chickpeas (jar)", "½ jar"]],
        [S("0–6 min", "Drained chickpeas with a little oil and za'atar. Air fryer, 200°C, 6 min until crispy."),
         S("0–6 min", "Pan, medium-high, butter. Fry the mushrooms until golden. Salt."),
         S("6–8 min", "Leaves and pepper strips on a plate. Hot mushrooms and crispy chickpeas on top."),
         S("8–9 min", "Burrata in the middle. Olive oil and black pepper.")]),
    "burger": meal("Lunch", "Burger with air-fryer potato wedges & warm salad", "Fresh today. Freeze the other 2 burgers for week 6.",
        ["Air fryer", "Frying pan"],
        [["Beef burgers", "2"], ["Potatoes", "2 small"], ["Salad leaves", "1 handful"], ["Cucumber", "½"]],
        [S("0–2 min", "Cut potatoes into wedges. Oil, salt, paprika."),
         S("2–20 min", "Air fryer, 200°C, 18 min. Shake halfway."),
         S("12–20 min", "Pan, medium-high. Burgers 4 min a side."),
         S("20–22 min", "Leaves and cucumber on the plate. Burgers and wedges on top. Mustard if you like.")]),
    "burger_frozen": meal("Lunch", "Burger with air-fryer potato wedges & warm spinach", "Fresh today. The 2 burgers in your freezer. Iron for your period week.",
        ["Air fryer", "Frying pan"],
        [["Beef burgers (from the freezer)", "2"], ["Potatoes", "2 small"], ["Baby spinach", "1 handful"]],
        [S("Night before", "Move the burgers from the freezer to the fridge."),
         S("0–2 min", "Cut potatoes into wedges. Oil, salt, paprika."),
         S("2–20 min", "Air fryer, 200°C, 18 min. Shake halfway."),
         S("12–20 min", "Pan, medium-high. Burgers 4 min a side. Spinach into the pan for the last minute."),
         S("20–22 min", "Plate burgers, wedges and spinach. Mustard if you like.")]),
    "espinacas": meal("Lunch", ESPINACAS, "Cook ×2. Spanish espinacas con garbanzos, mild version. Iron for your period week.",
        ["Pot", "Frying pan", "Kettle"],
        [["Couscous", "120 g"], ["Chickpeas (jar)", "1 jar"], ["Frozen spinach", "6 portions (~250 g)"], ["Onion", "1"], ["Sweet paprika", "1 tsp"], ["Vegetable stock", "100 ml"],
         ["Eggs", "2 (one each day)"]],
        [S("0–7 min", "Pot of water, boil. Eggs in for 7 min (soft). Cool one for tomorrow."),
         S("0–5 min", "Pan, medium, olive oil. Chopped onion, 5 min."),
         S("5–12 min", "Add the frozen spinach and stock. Cook 7 min, stirring, until thawed."),
         S("8–13 min", "Bowl: couscous, a pinch of salt, a knob of butter, 120 ml boiling water. Lid on 5 min, then fluff with a fork."),
         S("12–15 min", "Add the drained chickpeas and paprika. Warm 3 min. Salt."),
         S("15–16 min", "Half the couscous on a plate, half the spinach on top, a peeled egg on that. Box the rest.")]),
}
L2["beef_frozen"] = dict(L2["beef"], note="Cook ×2. The 250 g of beef in your freezer from week 2: thaw it in the fridge the night before.",
                         ingredients=[["Beef steaks (from the freezer)", "250 g"]] + L2["beef"]["ingredients"][0:1] + L2["beef"]["ingredients"][2:],
                         steps=[S("Night before", "Move the beef from the freezer to the fridge.")] + L2["beef"]["steps"])


# ---------------------------------------------------------------- training template
def week_training(holidays=None):
    holidays = holidays or {}
    base = [
        T("GAP · VivaGym Bruc", "strength", "08:00"),
        T("GAP", "strength", "07:00 / 08:00", options=["Bruc · 07:00", "Sant Joan · 08:00"]),
        T("GAP · VivaGym Bruc", "strength", "08:00"),
        T("Pilates · Sant Joan", "pilates", "08:00"),
        T("V-Power · VivaGym Bruc", "strength", "07:00"),
        T("Rest", "rest", ""),
        T("Run or cycling", "cardio", "Any time", options=["Run", "Cycling"]),
    ]
    for i, note in holidays.items():
        base[i] = dict(base[i], note=note)
    return base


NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def build_week(week_id, monday, label, index, tagline, summary, meals, shop, training):
    days = []
    for i in range(7):
        d = monday + dt.timedelta(days=i)
        cd = cycle_day(d)
        ph = phase(cd)
        days.append({"day": NAMES[i], "date": d.isoformat(), "training": training[i],
                     "cycle": {"day": cd, "phase": ph, "focus": FOCUS[ph]},
                     "meals": [dict(m) for m in meals[i]]})
    items, total, syrian = shop
    return {
        "id": week_id, "label": label, "index": index, "tagline": tagline,
        "cycle": {"mode": "natural (practice — currently on the pill)", "anchor": "Day 1 = Mon 5 Oct 2026, 28-day cycle, bleed Mon–Fri",
                  "summary": summary},
        "soupRule": "One smooth blended soup a week, eaten as lunch for 2 days.",
        "budget": budget_text(total, syrian), "store": STORE_LINE, "priceNote": PRICE_NOTE,
        "days": days, "shopping": items,
    }


def lo(name, step="Plate and eat."):
    return leftover("Lunch", name, step)


def build_weeks():
    weeks = []

    # ---- Week 2: 28 Dec – 3 Jan · period week · halloumi week
    meals = [
        [B2["halloumi_bread"], L2["chickpea_soup"], D2["bulgari_plate"]],
        [B2["chia_pudding"], lo(CHICKPEA_SOUP, "Halloumi cubes on top (30 s in the microwave)."), D2["hummus_plate"]],
        [B2["banana_pancakes_h"], L2["beef"], D2["nye"]],
        [B2["oats_plain"], lo(BEEF), D2["pepper_bulgari"]],
        [B2["fluffy_pancakes_h"], L2["mujaddara"], D2["hummus_plate"]],
        [B2["spinach_egg_toast"], lo(MUJADDARA, "Crispy onions and Bulgari on top."), D2["bulgari_plate"]],
        [B2["bulgari_toast"], L2["salmon_spinach"], D2["hummus_plate"]],
    ]
    shop = shopping(
        {"onions": 1, "cucumber": 3, "spinach_baby": 2, "banana": 2, "kiwi": 2, "apple": 1, "red_pepper": 1,
         "mushrooms": 1, "beef": 1, "milk": 1, "eggs": 1, "hummus": 2, "peppers_jar": (1, "if none left"), "chickpeas": 1,
         "lentils_jar": 1, "crispy_onion": 1, "spinach_frozen": 1, "halloumi": 1},
        meals)
    weeks.append(build_week("2026-W53", dt.date(2026, 12, 28), "28 December 2026 – 3 January 2027", "Week 53",
        "Winter week 2 · period week · halloumi week. Chickpea & spinach soup, beef stir-fry, mujaddara, salmon Sunday.",
        "Period expected Mon 28 Dec – Fri 1 Jan: iron-rich food (spinach, beef, lentils, chickpeas).",
        meals, shop, week_training({3: "New Year's Day: check the app", 4: "Check the app (holiday week)"})))

    # ---- Week 3: 4 – 10 Jan · labneh week
    meals = [
        [B["labneh_plate"], L2["mush_soup"], D2["bulgari_plate"]],
        [B["oats"], lo(MUSH_SOUP, "Spoon of labneh and almonds on top."), D["labneh_plate"]],
        [B["zaatar_bread"], L2["chicken"], D2["hummus_plate"]],
        [B["banana_pancakes"], lo(CHICKEN), D2["pepper_bulgari"]],
        [B["labneh_honey_toast"], L2["meatballs"], D["labneh_plate"]],
        [B["mushroom_egg_toast"], lo(MEATBALLS), D2["hummus_plate"]],
        [B["fluffy_pancakes"], L2["burrata"], D["labneh_piquillo"]],
    ]
    shop = shopping(
        {"mushrooms": 3, "onions": 1, "cucumber": 3, "potato": 3, "leaves": 1, "banana": 3, "kiwi": 4, "apple": 1,
         "chicken": 1, "meatballs": 1, "kefir": 1, "milk": 1, "eggs": 1, "hummus": 1, "burrata": 1, "white_beans": 1,
         "green_beans": 1},
        meals)
    weeks.append(build_week("2027-W01", dt.date(2027, 1, 4), "4 – 10 January 2027", "Week 1",
        "Winter week 3 · labneh week. Mushroom & bean soup, paprika chicken traybake, meatballs, burrata Sunday.",
        "Follicular phase: fresh meals and lean protein, good strength days.",
        meals, shop, week_training({1: "Reyes (holiday): check the app"})))

    # ---- Week 4: 11 – 17 Jan · halloumi week
    meals = [
        [B2["halloumi_bread"], L2["pea_soup"], D2["feta_hummus"]],
        [B2["chia_pudding"], lo(PEA_SOUP, "Crispy ham on top."), D2["hummus_plate"]],
        [B2["banana_pancakes_h"], L["pork"], D2["feta_hummus"]],
        [B2["oats_plain"], lo(PORK), D2["hummus_plate"]],
        [B2["spinach_egg_toast"], L2["halloumi_cc"], D2["feta_hummus"]],
        [B2["chia_pudding"], lo(HALLOUMI_CC, "Over a few leaves."), D2["hummus_plate"]],
        [B2["fluffy_pancakes_h"], L2["burger"], D2["feta_hummus"]],
    ]
    shop = shopping(
        {"mushrooms": 2, "onions": 1, "carrots": 1, "courgette": 1, "red_pepper": 1, "cucumber": 4, "potato": 3,
         "leaves": 1, "spinach_baby": 1, "banana": 3, "kiwi": 3, "apple": 1, "pork": 1, "burgers": 1, "ham": 1, "milk": 1, "eggs": 1,
         "hummus": 2, "feta": 1, "chickpeas": 1, "peas": 1, "halloumi": 1},
        meals)
    weeks.append(build_week("2027-W02", dt.date(2027, 1, 11), "11 – 17 January 2027", "Week 2",
        "Winter week 4 · halloumi week. Pea & ham soup, pork in mushroom sauce, halloumi couscous, burger Sunday.",
        "Follicular → ovulation window: colourful veg, lean protein, high energy.",
        meals, shop, week_training()))

    # ---- Week 5: 18 – 24 Jan · labneh week
    meals = [
        [B["labneh_plate"], L2["pumpkin_soup"], D2["feta_hummus"]],
        [B["oats"], lo(PUMPKIN_SOUP, "Labneh and pumpkin seeds on top."), D["labneh_plate"]],
        [B["zaatar_bread"], L2["meatballs_frozen"], D2["hummus_plate"]],
        [B["banana_pancakes"], lo(MEATBALLS), D["labneh_plate"]],
        [B["labneh_honey_toast"], L2["turkey"], D2["feta_hummus"]],
        [B["mushroom_egg_toast"], lo(TURKEY), D2["hummus_plate"]],
        [B["fluffy_pancakes"], L2["salmon_quinoa"], D["labneh_plate"]],
    ]
    shop = shopping(
        {"pumpkin": 1, "mushrooms": 1, "onions": 1, "cucumber": 4, "leaves": 1, "banana": 3, "kiwi": 4, "apple": 1,
         "turkey": 1, "kefir": 1, "milk": 1, "eggs": 1, "hummus": 2, "white_beans": 1, "salmon": 1, "peas": 1},
        meals)
    weeks.append(build_week("2027-W03", dt.date(2027, 1, 18), "18 – 24 January 2027", "Week 3",
        "Winter week 5 · labneh week. Pumpkin & bean soup, meatballs from the freezer, paprika turkey with quinoa, salmon bowl Sunday.",
        "Luteal phase: steady, warm meals with complex carbs and magnesium.",
        meals, shop, week_training()))

    # ---- Week 6: 25 – 31 Jan · period week · halloumi week
    meals = [
        [B2["halloumi_bread"], L["lentil"], D2["feta_hummus"]],
        [B2["chia_pudding"], lo(LENTIL, "Pumpkin seeds on top."), D2["hummus_plate"]],
        [B2["oats_plain"], L2["beef_frozen"], D2["feta_hummus"]],
        [B2["banana_pancakes_h"], lo(BEEF2), D2["hummus_plate"]],
        [B2["halloumi_bread"], L2["espinacas"], D2["feta_hummus"]],
        [B2["chia_pudding"], lo(ESPINACAS, "Peel the second egg and put it on top."), D2["hummus_plate"]],
        [B2["fluffy_pancakes_h"], L2["burger_frozen"], D2["feta_hummus"]],
    ]
    shop = shopping(
        {"onions": 1, "carrots": 1, "red_pepper": 1, "cucumber": 3, "potato": 2, "spinach_baby": 2,
         "banana": 3, "kiwi": 3, "apple": 1, "milk": 1, "eggs": 1, "hummus": 2, "feta": 1, "chickpeas": 1,
         "spinach_frozen": 1, "halloumi": 1, "red_lentils": 1},
        meals)
    weeks.append(build_week("2027-W04", dt.date(2027, 1, 25), "25 – 31 January 2027", "Week 4",
        "Winter week 6 · period week · halloumi week. Red lentil soup, beef stir-fry, spinach & chickpeas, burger Sunday.",
        "Period expected Mon 25 – Fri 29 Jan: iron-rich food (lentils, beef, spinach, chickpeas).",
        meals, shop, week_training()))

    return weeks
