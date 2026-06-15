import re
import os

target = os.path.join("src", "intelligence", "human_intelligence", "product_knowledge_gold.py")

with open(target, "r", encoding="utf-8") as f:
    content = f.read()

# 1. lasode gunda pickle achar
content = content.replace(
    '"categories": ["pickle", "achar", "condiment", "seeds", "fruit"],',
    '"categories": ["pickle", "achar", "condiment"],'
)

# 2. mix pickle
content = content.replace(
    '"categories": ["pickle", "achar", "condiment", "fruit"],',
    '"categories": ["pickle", "achar", "condiment"],'
)

# 3. bagrry's corn flakes
content = content.replace(
    '''"bagrry\'s corn flakes": {
        "product_class": "muesli_cereal",
        "categories": ["cereal", "whole_grain", "breakfast", "high_fiber", "oats"],
        "traits": ["high_fiber"],
        "healthiness": "high",''',
    '''"bagrry\'s corn flakes": {
        "product_class": "granola_cereal",
        "categories": ["cereal", "breakfast"],
        "traits": [],
        "healthiness": "low",'''
)

# 4. kwality corn flakes
content = content.replace(
    '''"kwality corn flakes": {
        "product_class": "muesli_cereal",
        "categories": ["cereal", "whole_grain", "breakfast", "high_fiber", "oats"],
        "traits": ["high_fiber"],
        "healthiness": "high",''',
    '''"kwality corn flakes": {
        "product_class": "granola_cereal",
        "categories": ["cereal", "breakfast"],
        "traits": [],
        "healthiness": "low",'''
)

with open(target, "w", encoding="utf-8") as f:
    f.write(content)

print("Finished rewriting product_knowledge_gold.py successfully.")
