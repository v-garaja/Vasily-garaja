"""A local stand-in for a structured assistant and an explicit review step."""


def suggest(result, catalogue):
    if result.status != "review":
        raise ValueError("An automatic match needs no suggestion")
    if len(result.candidates) < 1 or result.reason == "duplicate key":
        return {"choice": None, "evidence": "Need more product attributes"}
    item = result.candidates[0]
    return {"choice": item, "evidence": catalogue.names[item]}


def approve(row_id, result, suggestion, human_choice):
    """The reviewer can override the suggestion or leave the case unlinked."""
    if result.status != "review":
        raise ValueError("Already linked")
    if set(suggestion) != {"choice", "evidence"} or not isinstance(suggestion["evidence"], str):
        raise ValueError("Unexpected response format")
    if suggestion["choice"] is not None and suggestion["choice"] not in result.candidates:
        raise ValueError("The proposal is outside the shortlist")
    if human_choice is not None and human_choice not in result.candidates:
        raise ValueError("Invalid manual choice")
    return {"id": row_id, "suggested": suggestion["choice"], "selected": human_choice,
            "status": "confirmed" if human_choice else "unresolved"}