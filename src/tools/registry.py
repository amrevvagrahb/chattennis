from src.tools.stats_tools import (
    win_rate_tool, head_to_head_tool, grand_slam_record_tool,
    serve_stats_tool, recent_form_tool, top_players_tool,
)

from src.tools.doc_search import doc_search_tool

SURFACE = {"type": "string", "enum": ["Hard", "Clay", "Grass", "Carpet"]}
PLAYER = {"type": "string", "description": "Player name; nicknames and surnames are fine."}
STATS_NOTE = " Data: men's ATP tour matches, 2000-2024 only."


def _tool(name, description, properties, required=()):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": list(required),
            },
        },
    }

TOOL_SCHEMAS = [
    _tool("win_rate", "Win-loss record and win rate for one player, optionally by surface or year." + STATS_NOTE,
          {"player": PLAYER, "surface": SURFACE, "year": {"type": "integer"}}, ["player"]),
    _tool("head_to_head", "Head-to-head record between two players, optionally on one surface." + STATS_NOTE,
          {"player1": PLAYER, "player2": PLAYER, "surface": SURFACE}, ["player1", "player2"]),
    _tool("grand_slam_record", "Grand Slam match record, finals played and titles for one player." + STATS_NOTE,
          {"player": PLAYER}, ["player"]),
    _tool("serve_stats", "Aces per match, first-serve percentage and break points saved for one player." + STATS_NOTE,
          {"player": PLAYER, "surface": SURFACE}, ["player"]),
    _tool("recent_form", "Most recent matches for one player in the dataset (not today's form)." + STATS_NOTE,
          {"player": PLAYER, "n": {"type": "integer", "description": "How many matches, default 10."}}, ["player"]),
    _tool("top_players", "Leaderboard of players by win rate or wins, optionally for one surface and year." + STATS_NOTE,
          {"surface": SURFACE, "year": {"type": "integer"},
           "metric": {"type": "string", "enum": ["win_rate", "wins"]},
           "n": {"type": "integer"}}),
    _tool("doc_search", "Search the tennis documents (2026 ITF Rules of Tennis and the 2026 amendments) "
                        "for passages about rules, equipment, scoring and court specifications. "
                        "Returns passages with source and page.",
          {"query": {"type": "string", "description": "A short, specific search query."}}, ["query"]),
]

_FUNCTIONS = {
    "win_rate": win_rate_tool,
    "head_to_head": head_to_head_tool,
    "grand_slam_record": grand_slam_record_tool,
    "serve_stats": serve_stats_tool,
    "recent_form": recent_form_tool,
    "top_players": top_players_tool,
    "doc_search": doc_search_tool,
}


def run_tool(name: str, args: dict) -> dict:
    fn = _FUNCTIONS.get(name)
    if fn is None:
        return {"status": "invalid", "message": f"Unknown tool '{name}'."}
    try:
        return fn(**args)
    except TypeError as e:
        return {"status": "invalid", "message": f"Bad arguments: {e}"}