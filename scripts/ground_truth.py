from src.tools.stats import (
load_matches, win_rate, head_to_head, grand_slam_record,
    serve_stats, recent_form, top_players,
)
from src.tools.names import build_name_list, resolve_player

df = load_matches()

print(win_rate(df, "Rafael Nadal"))
print(win_rate(df, "Rafael Nadal", surface="Clay"))
print(win_rate(df, "Roger Federer", surface="Hard"))
print(win_rate(df, "Roger Federer", surface="Grass"))
print(win_rate(df, "Novak Djokovic", year=2015))

print(head_to_head(df, "Rafael Nadal", "Roger Federer"))
print(head_to_head(df, "Rafael Nadal", "Roger Federer", surface="Clay"))
print(head_to_head(df, "Novak Djokovic", "Rafael Nadal"))
print(head_to_head(df, "Carlos Alcaraz", "Jannik Sinner"))

for p in ["Rafael Nadal", "Roger Federer", "Novak Djokovic"]:
    print(grand_slam_record(df, p))

for p in ["John Isner", "Rafael Nadal", "Andy Roddick"]:
    print(serve_stats(df, p))

for p in ["Rafael Nadal", "Jannik Sinner", "Carlos Alcaraz"]:
    form = recent_form(df, p, n=10)
    print(p, "".join(r["result"] for r in form), [r["opponent"] for r in form[-3:]])

print(top_players(df, surface="Clay", year=2019, n=3))
print(top_players(df, year=2010, metric="wins", n=3))
print(top_players(df, surface="Clay", metric="wins", n=3))

names = build_name_list(df)
for q in ["zverev", "cerundolo", "murray"]:
    print(q, resolve_player(q, names))