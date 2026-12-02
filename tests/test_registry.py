from src.tools.registry import TOOL_SCHEMAS, run_tool, _FUNCTIONS

def test_every_schema_has_a_function():
    names = [t["function"]["name"] for t in TOOL_SCHEMAS]
    assert sorted(names) == sorted(_FUNCTIONS)


def test_required_fields_exist_in_properties():
    for t in TOOL_SCHEMAS:
        params = t["function"]["parameters"]
        for r in params["required"]:
            assert r in params["properties"]


def test_unknown_tool_is_invalid():
    assert run_tool("nonsense", {})["status"] == "invalid"


def test_bad_arguments_are_invalid():
    assert run_tool("win_rate", {"wrong_arg": 1})['status']== 'invalid'