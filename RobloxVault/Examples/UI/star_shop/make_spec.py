#!/usr/bin/env python3
"""Original cartoon-simulator shop ("Star Shop"). Run: python3 make_spec.py  -> spec.json"""
import json
tok = {"ink": "#14142b", "panel": "#1d1b3a", "white": "#ffffff", "gold": "#ffd23f", "pink": "#ff5fa8", "violet": "#8a5bff", "lime": "#7be04a", "aqua": "#33c9e8", "red": "#ef3340", "redDark": "#b81f2b",
       "green": "#3fd23a", "greenDark": "#249b22", "bar": "#2b2952", "purple": "#a044ff", "purpleDark": "#6a2bd6", "rose": "#ff6b81", "orange": "#ffa23f", "tab": "#ffb52e", "tabDark": "#f08a1c"}
E = [{"id": "root", "pos": [0, 0, 0, 0], "size": [1, 0, 1, 0], "transparent": True, "bg": "panel"},
 {"id": "panel", "parent": "root", "anchor": [.5, .5], "pos": [.5, 0, .5, 0], "size": [.92, 0, .94, 0], "aspect": 1.5, "bg": "panel", "radius": 20, "stroke": ["ink", 5]},
 {"id": "header", "parent": "panel", "pos": [0, 0, 0, 0], "size": [1, 0, .17, 0], "gradient": ["pink", "violet", 0], "radius": 20, "stroke": ["ink", 5], "bg": "violet"},
 {"id": "title", "parent": "header", "pos": [.03, 0, .1, 0], "size": [.5, 0, .8, 0], "text": "STAR SHOP", "text_scaled": True, "text_size": 34, "fg": "white", "bg": "ink", "text_stroke": "ink", "transparent": True},
 {"id": "close", "parent": "header", "anchor": [1, .5], "pos": [.985, 0, .5, 0], "size": [.1, 0, .82, 0], "gradient": ["red", "redDark", 90], "radius": 10, "stroke": ["ink", 4], "text": "X", "text_scaled": True, "fg": "white", "bg": "redDark", "text_stroke": "ink", "interactive": True, "focusable": True}]
def card(i, x, y, w, h, grad, title, sub, price, tag=None, icon="star", icol="gold"):
    c = f"card{i}"
    E.append({"id": c, "parent": "panel", "pos": [x, 0, y, 0], "size": [w, 0, h, 0], "gradient": grad, "radius": 14, "stroke": ["ink", 4], "bg": grad[1], "icon": icon, "icon_color": icol, "interactive": True, "focusable": True})
    E.append({"id": c + "_title", "parent": c, "pos": [.06, 0, .58, 0], "size": [.88, 0, .16, 0], "text": title, "text_scaled": True, "text_size": 20, "fg": "white", "bg": "ink", "text_stroke": "ink", "transparent": True})
    if sub: E.append({"id": c + "_sub", "parent": c, "pos": [.06, 0, .05, 0], "size": [.5, 0, .14, 0], "text": sub, "text_scaled": True, "text_size": 14, "fg": "white", "bg": "redDark", "gradient": ["redDark", "redDark", 90], "radius": 8, "stroke": ["ink", 3]} if tag else {"id": c + "_sub", "parent": c, "pos": [.06, 0, .05, 0], "size": [.88, 0, .13, 0], "text": sub, "text_scaled": True, "text_size": 14, "fg": "gold", "bg": "ink", "text_stroke": "ink", "transparent": True})
    E.append({"id": c + "_buy", "parent": c, "anchor": [.5, 1], "pos": [.5, 0, .97, 0], "size": [.8, 0, .2, 0], "gradient": ["green", "greenDark", 90], "radius": 10, "stroke": ["ink", 4], "text": price, "text_scaled": True, "text_size": 18, "fg": "white", "bg": "greenDark", "text_stroke": "ink"})
card(0, .03, .2, .5, .44, ["lime", "aqua", 0], "MEGA LUCKY  x5", "BEST VALUE", "R$ 399", tag=True, icon="star")
card(1, .55, .2, .29, .44, ["purple", "purpleDark", 90], "LUCKY  x2", "on every roll", "R$ 149", icon="gem", icol="aqua")
E.append({"id": "info", "parent": "panel", "pos": [.03, 0, .66, 0], "size": [.81, 0, .07, 0], "bg": "bar", "radius": 10, "stroke": ["ink", 3], "text": "LUCKY x2  +  MEGA x5  =  x10 LUCK", "text_scaled": True, "text_size": 16, "fg": "gold", "text_stroke": "ink"})
card(2, .03, .75, .26, .225, ["pink", "rose", 90], "VIP", None, "R$ 299", icon="star", icol="gold")
card(3, .305, .75, .26, .225, ["violet", "purpleDark", 90], "2x SPEED", None, "R$ 99", icon="gem", icol="aqua")
card(4, .58, .75, .26, .225, ["rose", "red", 90], "+3 HEARTS", None, "R$ 49", icon="heart", icol="white")
for i, name in enumerate(["Featured", "Mystery", "Passes"]):
    E.append({"id": f"tab{i}", "parent": "panel", "pos": [.865, 0, .2 + i * .2, 0], "size": [.12, 0, .18, 0], "gradient": ["tab", "tabDark", 90] if i == 0 else ["purple", "purpleDark", 90], "radius": 12, "stroke": ["ink", 4], "icon": ["star", "gem", "heart"][i], "icon_color": "white", "text": name, "text_scaled": True, "text_size": 12, "fg": "white", "bg": "purpleDark", "text_stroke": "ink", "interactive": True, "focusable": True})
order = ["close", "tab0", "tab1", "tab2", "card0", "card1", "card2", "card3", "card4"]
focus = {"card0": {"right": "card1", "down": "card2", "up": "close"}, "card1": {"left": "card0", "right": "tab0", "down": "card4", "up": "close"},
         "card2": {"up": "card0", "right": "card3"}, "card3": {"left": "card2", "right": "card4", "up": "card0"}, "card4": {"left": "card3", "up": "card1", "right": "tab2"},
         "tab0": {"left": "card1", "down": "tab1", "up": "close"}, "tab1": {"up": "tab0", "down": "tab2", "left": "card1"}, "tab2": {"up": "tab1", "left": "card4"}, "close": {"down": "tab0", "left": "card0"}}
json.dump({"name": "StarShop", "tokens": tok, "backdrop": "#3b3f7a", "viewports": [{"name": "phone_landscape", "w": 844, "h": 390, "touch": True, "safe": [47, 47, 0, 21]}, {"name": "tablet", "w": 1024, "h": 768, "touch": True},
    {"name": "desktop", "w": 1280, "h": 720}, {"name": "tv_gamepad", "w": 1920, "h": 1080, "gamepad": True, "safe": [96, 96, 54, 54]}], "elements": E, "focus": focus, "focus_start": "card0"}, open("spec.json", "w"), indent=1)
