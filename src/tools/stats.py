from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

# matches csvs to 1 big table
def load_matches() -> pd.DataFrame:
    files = sorted(DATA_DIR.glob("atp_matches_[0-9][0-9][0-9][0-9].csv"))
    if not files:
        raise FileNotFoundError(f"No match CSVs found in {DATA_DIR}")
    df = pd.concat((pd.read_csv(f) for f in files), ignore_index=True)

    # walkovers and defaults were never played, so they shouldn't count as matches
    played = ~df["score"].fillna("").str.contains("W/O|DEF")
    df = df[played].reset_index(drop=True)

    df["tourney_date"] = pd.to_datetime(df["tourney_date"], format="%Y%m%d")
    df["year"] = df["tourney_date"].dt.year
    return df


# get a table for a particular player
def player_matches(df: pd.DataFrame, player: str)-> pd.DataFrame:
    played = df[(df["winner_name"] == player) | (df["loser_name"] == player)].copy()
    played["won"] = played["winner_name"] == player
    return played

# get a players win rate
def win_rate(df: pd.DataFrame, player: str, surface: str | None = None, year: int | None = None) -> dict:
    m = player_matches(df, player)
    if surface:
        m = m[m["surface"] == surface]
    if year:
        m = m[m["year"] == year]

    wins = int(m["won"].sum())
    total = len(m)
    return {
        "player": player,
        "surface": surface,
        "year": year,
        "wins": wins,
        "losses": total - wins,
        "matches": total,
        "win_rate": round(wins / total, 3) if total else None
    }

# get head to head between two players
def head_to_head(df: pd.DataFrame, player1: str, player2: str,  surface: str | None = None) -> dict:
    m= df[
        ((df["winner_name"] == player1) & (df["loser_name"] == player2))
        | ((df["winner_name"] == player2) & (df["loser_name"] == player1))
    ]
    if surface:
        m = m[m["surface"] == surface]

    p1_wins = int((m["winner_name"] == player1).sum())
    p2_wins = int((m["winner_name"] == player2).sum())
    return {
        "player1": player1,
        "player2": player2,
        "surface": surface,
        "player1_wins": p1_wins,
        "player2_wins": p2_wins,
        "matches": len(m),
    }

# get a players grand slam stats
def grand_slam_record(df: pd.DataFrame, player: str) -> dict:
    slams = df[df["tourney_level"] == "G"]
    m = player_matches(slams, player)

    wins = int(m["won"].sum())
    finals = m[m["round"] == "F"]
    return {
        "player": player,
        "wins": wins,
        "losses": len(m) - wins,
        "finals_played": len(finals),
        "titles": int(finals["won"].sum()),
    }
# get a players serving stats
def serve_stats(df: pd.DataFrame, player: str, surface: str|None = None) -> dict:
    m = player_matches(df, player)
    if surface:
        m = m[m["surface"] == surface]
    m = m.dropna(subset=["w_svpt", "l_svpt"])  

    def mine(col):
        return m[f"w_{col}"].where(m["won"], m[f"l_{col}"])

    n = len(m)
    svpt = mine("svpt").sum()
    bp_faced = mine("bpFaced").sum()
    return {
        "player": player,
        "surface": surface,
        "matches_with_stats": n,
        "aces_per_match": round(mine("ace").sum() / n, 2) if n else None,
        "first_serve_pct": round(mine("1stIn").sum() / svpt, 3) if svpt else None,
        "bp_saved_pct": round(mine("bpSaved").sum() / bp_faced, 3) if bp_faced else None,
    }

# get a players recent form
def recent_form(df: pd.DataFrame, player: str, n: int = 10) -> list[dict]:
    m = player_matches(df, player)
    m = m.sort_values(["tourney_date", "match_num"]).tail(n)

    results = []
    for _, row in m.iterrows():
        won = bool(row["won"])
        results.append({
            "date": row["tourney_date"].strftime("%Y-%m-%d"),
            "tournament": row["tourney_name"],
            "round": row["round"],
            "surface": row["surface"],
            "opponent": row["loser_name"] if won else row["winner_name"],
            "result": "W" if won else "L",
            "score": row["score"],
        })
    return results

# get stats of top players
def top_players(
    df: pd.DataFrame,
    surface: str | None = None,
    year: int | None = None,
    metric: str = "win_rate",
    n: int = 5,
    min_matches: int = 10,
) -> list[dict]:
    if metric not in ("win_rate", "wins"):
        raise ValueError("metric must be 'win_rate' or 'wins'")

    m = df
    if surface:
        m = m[m["surface"] == surface]
    if year:
        m = m[m["year"] == year]

    wins = m["winner_name"].value_counts().rename("wins")
    losses = m["loser_name"].value_counts().rename("losses")
    table = pd.concat([wins, losses], axis=1).fillna(0)
    table["matches"] = table["wins"] + table["losses"]
    table = table[table["matches"] >= min_matches]
    table["win_rate"] = table["wins"] / table["matches"]

    top = table.sort_values(metric, ascending=False).head(n)
    return [
        {
            "player": name,
            "wins": int(row["wins"]),
            "losses": int(row["losses"]),
            "matches": int(row["matches"]),
            "win_rate": round(float(row["win_rate"]), 3),
        }
        for name, row in top.iterrows()
    ]