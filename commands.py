# cli_commands
import argparse
import shlex

# -------------------------
# Alias tables (canonical)
# -------------------------

SPORT_ALIASES = {
    # football
    "football": "fb",
    "futbol": "fb",
    "fb": "fb",

    # tennis
    "tennis": "tn",
    "tn": "tn",

    # nba
    "basketball": "nba",
    "hoops": "nba",
    "buckets": "nba",
    "nba": "nba",

    # ufc
    "ufc": "ufc",
    "mma": "ufc",

    # all
    "all": "all",
}

ACTION_ALIASES = {
    "scores": ["scores", "score", "results", "result", "fights", "scr"],
    "fixtures": ["fixtures", "fixture", "upcoming", "schedule", "schedules", "matches", "match", "fights", "fight"],
    "news": ["news", "new", "nws"],
    "table": ["table", "standings", "stand", "ranks", "rankings", "ranking", "league-table", "league-tables", "tbl", "tables"],
    "competitions": ["competitions", "competition", "comps", "comp", "leagues", "league", "slams", "slam", "tournaments", "tournament", "tourneys", "tourney", "tours", "tour", "cmptns"],
}
# Flatten action aliases (alias -> canonical)
ACTION_ALIASES_FLATTENED = {}
for canonical, aliases in ACTION_ALIASES.items():
    for alias in aliases:
        ACTION_ALIASES_FLATTENED[alias] = canonical
# -------------------------
# Canonical football leagues
# -------------------------

FOOTBALL_LEAGUE_GROUPS = {
    "premier-league": [
        "premier-league",
        "pl",
        "epl",
        "prem"
    ],
    "champions-league": [
        "champions-league",
        "ucl",
        "cl",
    ],
    "fa-cup": [
        "fa-cup",
        "fa",
    ],
    "club-world-cup": [
        "club-world-cup",
        "cwc",
    ],
    "world-cup": [
        "world-cup",
        "wc",
        "copa-do-mundo",
    ],
    "la-liga": [
            "la-liga",
            "liga",
            "laliga",


            ],
         "serie-a": [
        "serie-a",
        "seriea",
        "italian-league",
    ],
    "bundesliga": [
        "bundesliga",
        "german-league",
    ],
    "ligue-1": [
        "ligue-1",
        "ligue1",
        "french-league",
    ],
    "mls": [
        "mls",
        "major-league-soccer",
    ],
    "championship": [
        "championship",
    ],
}

TENNIS_TOUNRAMENT_GROUPS = {"australian-open": ["australian-open", "aus-open", "ao"],
                            "french-open": ["french-open", "roland-garros", "fo"],
                            "wimbledon": ["wimbledon", "the-championships"],
                            "us-open": ["us-open", "usopen", "us-open-championship"],
                            "masters-1000": ["masters-1000", "atp-masters", "wta-masters"],
                            "masters-cup": ["masters-cup", "atp-finals", "wta-finals"],
                            "masters-500": ["masters-500", "atp-500", "wta-500"],

}
# Flatten tennis tournament aliases (alias -> canonical)
TENNIS_TOUNRAMENT_ALIASES = {}
for canonical, aliases in TENNIS_TOUNRAMENT_GROUPS.items():
    for a in aliases:
        TENNIS_TOUNRAMENT_ALIASES[a] = canonical





def normalize_raw_token(token: str) -> str:
        t = token.strip().lower()
        t = t.replace("_", "-")
        t = t.replace(" ", "-")
        while "--" in t:
                t = t.replace("--", "-")
        return t    

def normalize_token(token, alias_map):
        raw = normalize_raw_token(token)
        return alias_map.get(raw, raw)

def normalize_competition(sport: str, competition: str | None) -> str | None:
        if competition is None:
                return None
        if sport == "fb":
                return normalize_token(competition, FOOTBALL_COMP_ALIASES)
        elif sport == "tn":
                return normalize_token(competition, TENNIS_TOUNRAMENT_ALIASES)
        else:
                return normalize_raw_token(competition)

# -------------------------
# Team groups (canonical -> aliases)
# -------------------------

TEAM_GROUPS = {
    "tottenham-hotspur": ["tottenham-hotspur", "tottenham", "spurs"],
    "san-antonio-spurs": ["san-antonio-spurs", "san-antonio", "spurs-nba"],
    "mclaren-f1-team": ["mclaren-f1-team", "mclaren-f1", "mclaren", "mcl"],
    "barcelona": ["barcelona", "fc-barcelona", "barca"],
}

# Flatten team aliases (alias -> canonical)
TEAM_ALIASES = {}
for canonical, aliases in TEAM_GROUPS.items():
    for a in aliases:
        TEAM_ALIASES[a] = canonical

# -------------------------
# Flatten league aliases (alias -> canonical)
# -------------------------

FOOTBALL_COMP_ALIASES = {}
for canonical, aliases in FOOTBALL_LEAGUE_GROUPS.items():
    for a in aliases:
        FOOTBALL_COMP_ALIASES[a] = canonical

# -------------------------
# Argparse + parsing
# -------------------------

def build_parser():
    parser = argparse.ArgumentParser(prog="sportful")
    parser.add_argument("sport")
    parser.add_argument("action")
    #flexible competition/team parsing
    parser.add_argument("targets", nargs="*", default=[])
     # options
    parser.add_argument("--sincedays", type=int, default=None)
    parser.add_argument("--untildays", type=int, default=None)
    parser.add_argument("--limit", type=int, default=None)

    return parser

def parse_command(command: str):
    args_list = shlex.split(command)

    # allow leading keyword "sportful"
    if args_list and args_list[0].lower() in {"sportful", "sportly", "shub", "fulsport"}:
        args_list = args_list[1:]

    parser = build_parser()
    parsed_args = parser.parse_args(args_list)

    sport = normalize_token(parsed_args.sport, SPORT_ALIASES)
    action = normalize_token(parsed_args.action, ACTION_ALIASES_FLATTENED)

    # defaults (so these names always exist)
    competition = None
    team = None

    targets = [normalize_raw_token(t) for t in parsed_args.targets]
    first_target = targets[0] if targets else None

    if first_target:
        looks_like_competition = (
            (sport == "fb" and first_target in FOOTBALL_COMP_ALIASES)
            or (sport == "tn" and first_target in TENNIS_TOUNRAMENT_ALIASES)
        )

        if looks_like_competition:
            competition = normalize_competition(sport, first_target)
            if len(targets) >= 2:
                team = normalize_token(targets[1], TEAM_ALIASES)
        else:
            team = normalize_token(first_target, TEAM_ALIASES)

    return {
        "sport": sport,
        "action": action,
        "competition": competition,
        "team": team,
        "options": {
            "sincedays": parsed_args.sincedays,
            "untildays": parsed_args.untildays,
            "limit": parsed_args.limit,
        },
    }


# -------------------------
# Valid actions by sport
# -------------------------
VALID_ACTIONS_BY_SPORT = {
    "fb": {"scores", "fixtures", "news", "table", "competitions"},
    "tn": {"scores", "fixtures", "news", "competitions"},
    "f1": {"scores", "fixtures", "news"},
    "nba": {"scores", "fixtures", "news"},
    "ufc": {"scores", "fixtures", "news"},
    "all": {"scores", "fixtures", "news"},
}
def validate_command(cmd: dict) -> tuple[bool, str | None]:
    sport = cmd["sport"]
    action = cmd["action"]

    if sport not in VALID_ACTIONS_BY_SPORT:
        return False, f"Unknown sport: {sport}"
    if action not in VALID_ACTIONS_BY_SPORT[sport]:
        return False, f"'{action}' is not supported for sport '{sport}'"
    if action == "competitions" and cmd["competition"] is not None:
        return False, "The 'competitions' action does not take a team. Try: sport fb competitions"

    return True, None
# -------------------------

# Command Handlers
# -------------------------
#football handlers
def handle_fb_competitions(cmd: dict) -> str:
    competetions = [
        "Premier League",
        "Champions League",
        "FA Cup",
        "Club World Cup",
        "World Cup",
        "La Liga",
        "Serie A",
        "Bundesliga",
        "Ligue 1",
        "MLS",
        "Championship",
     ]
    lines = ["Available Football Competitions:"]
    for comp in competetions:
        lines.append(f"- {comp}")
    return "\n".join(lines)

def handle_fb_scores(cmd: dict) -> str:
    team = cmd["team"]
    competition = cmd["competition"]

    since = cmd["options"]["sincedays"]
    until = cmd["options"]["untildays"]
    limit = cmd["options"]["limit"]
    
    return ("TODO: fetch football scores\n"
            f"- competition={competition}, - team={team}, - since days={since}, - until days={until}, - limit={limit}")

def handle_fb_news(cmd: dict) -> str:
     team = cmd["team"]
     since = cmd["options"]["sincedays"]
     until = cmd["options"]["untildays"]
     limit = cmd["options"]["limit"]
     return ("TODO: fetch football news\n"
        f"- team={team}", 
        f"- since days={since}, "
        f"- until days={until}, "
        f"- limit={limit}")
     

def handle_fb_fixtures(cmd: dict) -> str:
    return "Football fixtures handler not yet implemented." 
    
     
#---tennis handlers
def handle_tn_competitions(cmd: dict) -> str:
    tournaments = [
        "Australian Open",
        "French Open",
        "Wimbledon",
        "US Open",
        "Masters 1000's",
        "Masters 500's",
    ]
    lines = ["Available Tennis Tournaments:"]
    for tour in tournaments:
        lines.append(f"- {tour}")
    return "\n".join(lines)     

        

def dispatch_command(cmd: dict):
    sport = cmd["sport"]
    action = cmd["action"]

    if sport == "fb" and action == "competitions":
        return handle_fb_competitions(cmd)
    if sport == "fb" and action == "scores":
        return handle_fb_scores(cmd)
    elif sport == "fb" and action == "news":
        return handle_fb_news(cmd)
    
    return f"TODO: handle {sport} {action}"
    
    


# -------------------------


if __name__ == "__main__":
    while True:
        cmd = input("> ").strip()
        if cmd.lower() in {"exit", "quit"}:
            break
        try:
            parsed = parse_command(cmd)
            ok, err = validate_command(parsed)
            if not ok:
                print(err)
            else:
                result = dispatch_command(parsed)
                print(result)
        except SystemExit:
            print("please provide valid command arguments")
    