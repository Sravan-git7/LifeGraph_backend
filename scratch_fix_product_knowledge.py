"""
Rewrites only the infer_product_knowledge() function in product_knowledge.py.
Keeps _TITLE_RULES intact (lines 1-146).
"""
import os

target = os.path.join("src", "intelligence", "human_intelligence", "product_knowledge.py")

with open(target, "r", encoding="utf-8") as f:
    lines = f.readlines()

# Keep lines 1-146 (index 0-145) — the _TITLE_RULES table
header = lines[:146]

new_func = (
    "\n"
    "def infer_product_knowledge(product_id: str, title: str) -> dict:\n"
    "    title_lower = title.lower()\n"
    "\n"
    "    knowledge = {\n"
    '        "human_categories": [],\n'
    '        "traits": set(),\n'
    '        "healthiness": "medium",\n'
    '        "portability": "medium",\n'
    '        "preparation_effort": "none",\n'
    '        "perishability": "low",\n'
    '        "audience_fit": ["family", "adults"],\n'
    "    }\n"
    "\n"
    "    # Short words prone to false substring matches in brand names\n"
    "    _WORD_BOUNDARY_KWS = {\n"
    '        "nut", "nuts", "egg", "eggs", "oil", "tea", "cake", "rice", "fish",\n'
    '        "mint", "mix", "bar", "cream", "bread", "salt", "soap", "gum",\n'
    '        "cat", "dog", "dal", "ghee", "curd",\n'
    "    }\n"
    "\n"
    "    for keywords, categories, extra_traits in _TITLE_RULES:\n"
    "        rule_matched = False\n"
    "        for kw in keywords:\n"
    "            if len(kw.split()) == 1 and kw in _WORD_BOUNDARY_KWS:\n"
    "                if re.search(r'\\b' + re.escape(kw) + r'\\b', title_lower):\n"
    "                    rule_matched = True\n"
    "                    break\n"
    "            else:\n"
    "                if kw in title_lower:\n"
    "                    rule_matched = True\n"
    "                    break\n"
    "\n"
    "        if not rule_matched:\n"
    "            continue\n"
    "\n"
    "        # Chicken exclusion: flavour/noodle products are NOT real chicken\n"
    '        if "chicken" in categories:\n'
    "            if any(x in title_lower for x in [\n"
    '                "flavour", "flavor", "noodle", "ramen", "raman",\n'
    '                "instant", "soup", "cup", "masala powder",\n'
    "            ]):\n"
    '                safe_cats = [c for c in categories if c != "chicken"]\n'
    "                for cat in safe_cats:\n"
    '                    if cat not in knowledge["human_categories"]:\n'
    '                        knowledge["human_categories"].append(cat)\n'
    "                for et in extra_traits:\n"
    '                    knowledge["traits"].add(et)\n'
    "                continue\n"
    "\n"
    "        # Cake exclusion: baking ingredients/essences are NOT cakes\n"
    '        if "cake" in categories:\n'
    "            if any(x in title_lower for x in [\n"
    '                "powder", "mix", "batter", "flour",\n'
    '                "sprinkle", "decoration", "topping",\n'
    '                "syrup", "sauce", "cocoa",\n'
    '                "essence", "flavour", "flavor", "flavoring", "flavouring",\n'
    '                "baking", "for baking", "bake",\n'
    "            ]):\n"
    '                safe_cats = [c for c in categories if c not in ("cake", "birthday_cake")]\n'
    "                for cat in safe_cats:\n"
    '                    if cat not in knowledge["human_categories"]:\n'
    '                        knowledge["human_categories"].append(cat)\n'
    "                for et in extra_traits:\n"
    '                    knowledge["traits"].add(et)\n'
    "                continue\n"
    "\n"
    "        # Default: apply all tags\n"
    "        for cat in categories:\n"
    '            if cat not in knowledge["human_categories"]:\n'
    '                knowledge["human_categories"].append(cat)\n'
    "        for et in extra_traits:\n"
    '            knowledge["traits"].add(et)\n'
    "\n"
    "    # Healthiness\n"
    '    unhealthy_kw = ["sugar", "candy", "cola", "soda", "fried", "chips", "bhujia", "namkeen", "cookie", "cake"]\n'
    '    healthy_kw   = ["oats", "green tea", "protein", "fruit", "veg", "spinach", "quinoa", "millet"]\n'
    "    if any(k in title_lower for k in unhealthy_kw):\n"
    '        knowledge["healthiness"] = "low"\n'
    "    elif any(k in title_lower for k in healthy_kw):\n"
    '        knowledge["healthiness"] = "high"\n'
    "\n"
    "    # Portability (only small-pack items)\n"
    '    high_port_kw = ["chips", "biscuit", "tetra", "can", "pouch", "sachet", "chocolate bar", "protein bar"]\n'
    '    low_port_kw  = ["5kg", "10kg", "20l", "bulk", "5 litre", "5 liter"]\n'
    "    if any(k in title_lower for k in high_port_kw):\n"
    '        knowledge["portability"] = "high"\n'
    '        knowledge["traits"].add("portable")\n'
    "    elif any(k in title_lower for k in low_port_kw):\n"
    '        knowledge["portability"] = "low"\n'
    "\n"
    "    # Perishability\n"
    '    perishable_kw = ["fresh", "milk", "curd", "yogurt", "meat", "chicken", "fish", "veg", "fruit", "bread", "paneer"]\n'
    "    if any(k in title_lower for k in perishable_kw):\n"
    '        knowledge["perishability"] = "high"\n'
    '        knowledge["traits"].add("perishable")\n'
    "\n"
    "    # Children\n"
    '    children_kw = ["kinder", "gems", "lollipop", "milk bikis", "horlicks", "bournvita"]\n'
    "    if any(k in title_lower for k in children_kw):\n"
    '        knowledge["human_categories"].append("children_snack")\n'
    '        knowledge["audience_fit"].append("children")\n'
    '        knowledge["traits"].add("children_snack")\n'
    "\n"
    "    # ready_to_eat trait\n"
    "    no_cook_cats = {\n"
    '        "sweet_snack", "savory_snack", "beverage", "hydration", "party_food",\n'
    '        "children_snack", "snack", "ready_to_eat", "portable_food", "biscuit",\n'
    '        "chips", "namkeen", "nuts", "juice", "water", "protein_bar", "snack_bar",\n'
    '        "cereal", "instant_noodle",\n'
    "    }\n"
    '    if no_cook_cats.intersection(set(knowledge["human_categories"])):\n'
    '        if "requires_cooking" not in knowledge["human_categories"]:\n'
    '            knowledge["traits"].add("ready_to_eat")\n'
    "\n"
    '    knowledge["traits"] = list(knowledge["traits"])\n'
    "    return knowledge\n"
)

with open(target, "w", encoding="utf-8") as f:
    f.writelines(header)
    f.write(new_func)

print(f"Written {len(header) + len(new_func.splitlines())} lines total.")

# Quick sanity check
import py_compile
try:
    py_compile.compile(target, doraise=True)
    print("Syntax OK")
except py_compile.PyCompileError as e:
    print(f"Syntax ERROR: {e}")
