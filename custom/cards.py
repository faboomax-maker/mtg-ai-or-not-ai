"""The STW custom cards. Art and set-symbol pictures live in custom/assets/ (not committed,
see README.md); every path below is relative to that folder."""

YODA = "—Yoda"

CARDS = {
    "plagueis": {
        "set": "STW", "rarity": "m", "number": "M 0001", "frame": "m", "legendary": True,
        "symbol": ("death_star_orange.jpg", False),
        "name": "Darth Plagueis the Wise", "cost": "{U/B}{B/R}",
        "type": "Legendary Creature — Sith Wizard", "pt": "3/2",
        "text": ["Flash", "Menace",
                 "When Darth Plagueis enters, you may cast target instant or sorcery card with "
                 "mana value 1 or less from your graveyard without paying its mana cost. If that "
                 "spell would be put into your graveyard, exile it instead."],
        "flavor": ["“The dark side of the Force is a pathway to many abilities some consider "
                   "to be unnatural.”", "—Sheev Palpatine"],
        "art": "plagueis.jpg", "crop": (0, 175, 736),
    },
    "anakin": {
        "set": "STW", "rarity": "r", "number": "R 0002", "frame": "m", "legendary": True,
        "symbol": ("death_star_tan.jpg", True), "face": "front", "blend": ["r", "w"],
        "flag": {"type": "5/5 Creature", "cost": "{3}{B}{R}", "color": "m", "variant": "dark"},
        "name": "Anakin Skywalker, Chosen One", "cost": "{1}{R}{W}",
        "type": "Legendary Creature — Human Jedi Knight", "pt": "3/3",
        "text": ["Menace, haste",
                 "Whenever Anakin Skywalker deals combat damage to a player, it deals 2 damage to any target.",
                 "Whenever Anakin Skywalker is dealt damage, transform it."],
        "flavor": ["“Fear leads to anger. Anger leads to hate. Hate leads to suffering.”", YODA],
        "art": "anakin.webp", "crop": (0, 100, 882),
    },
    "vader": {
        "set": "STW", "rarity": "r", "number": "R 0002", "frame": "m", "legendary": True,
        "symbol": ("death_star_tan.jpg", True), "face": "back", "blend": ["b", "r"],
        "flag": {"type": "3/3 Creature", "cost": "{1}{R}{W}", "color": "m", "variant": "light"},
        "name": "Darth Vader, Dark Lord of the Sith", "cost": "{3}{B}{R}",
        "type": "Legendary Creature — Human Sith Warrior", "pt": "5/5",
        "text": ["Menace",
                 "When this creature enters or transforms into Darth Vader, each opponent sacrifices a creature.",
                 "*Force Choke* — {B}, Pay 2 life: Target creature gets -2/-2 until end of turn. "
                 "Activate no more than twice each turn."],
        "flavor": ["“It seems, in your anger, you killed her.”", "—Darth Sidious"],
        "art": "vader_mustafar.png", "crop": (0, 0, 1444),          # made by compose_vader.py
    },
    "jarjar": {
        "set": "STW", "rarity": "m", "number": "M 0003", "frame": "u", "legendary": True,
        "symbol": ("death_star_tan.jpg", True), "face": "front",
        "flag": {"type": "5/5 Creature", "cost": "{4}{U}{B}", "color": "m", "variant": "dark"},
        "name": "Jar Jar Binks, Gungan Outcast", "cost": "{U}",
        "type": "Legendary Creature — Gungan", "pt": "1/1",
        "text": ["Ward {1}", "When Jar Jar Binks enters, scry 1.", "{1}{U}{B}: Transform Jar Jar Binks."],
        "flavor": ["“The ability to speak does not make you intelligent.”", "—Qui-Gon Jinn"],
        "art": "jarjar.jpg", "crop": (190, 0, 923), "grade": ((70, 120, 190), 0.28),
    },
    "darthjarjar": {
        "set": "STW", "rarity": "m", "number": "M 0003", "frame": "m", "legendary": True,
        "symbol": ("death_star_tan.jpg", True), "face": "back", "blend": ["u", "b"],
        "flag": {"type": "1/1 Creature", "cost": "{U}", "color": "u", "variant": "light"},
        "name": "Darth Jar Jar, the Phantom Menace", "cost": "{4}{U}{B}",
        "type": "Legendary Creature — Gungan Sith Lord", "pt": "5/5",
        "text": ["Hexproof, indestructible",
                 "Darth Jar Jar gets +1/+1 for each creature you control but don't own.",
                 "At the beginning of your upkeep, gain control of target creature an opponent controls.",
                 "As long as you control a creature you don't own, you can't lose the game and your "
                 "opponents can't win the game."],
        "flavor": ["“Palpatine was meesa apprentice. Vader was just the help.”", "—Darth Jar Jar"],
        "art": "darth_jarjar.jpg", "crop": (0, 120, 615), "grade": ((45, 60, 115), 0.32), "artist": "Liz Liu",
    },
}
