from src.tools.stats import load_matches, win_rate

df = load_matches()
m = df[((df.winner_name == "Rafael Nadal") & (df.loser_name == "Roger Federer"))
       | ((df.winner_name == "Roger Federer") & (df.loser_name == "Rafael Nadal"))]
print(len(m))
print(m.sort_values("tourney_date")[["tourney_date", "tourney_name", "tourney_level", "round", "winner_name", "score"]].to_string())
print(win_rate(df, "Rafael Nadal", surface="Clay"))
print(df.duplicated(subset=["tourney_id", "match_num"]).sum(), "duplicate matches")
print(df["tourney_level"].value_counts())