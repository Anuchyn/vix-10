"""Anuchyn VIX 10. Run with Python 3.8+ over MCP stdio. No network or storage."""
import json
import sys

QUESTIONS = [
    "Which {item} would you recommend for {use} in {market}?",
    "Which {item} offers the best value for {use} in {market}?",
    "Which {item} meets the most important size or compatibility constraint for {use}?",
    "Which {item} is easiest to maintain for {use}?",
    "What alternatives to the leading {item} suit {use} in {market}?",
    "Where can I buy a suitable {item} with delivery in {market}?",
    "Which {item} should I avoid for {use}, and why?",
    "Which {item} has the strongest published evidence for {use}?",
    "Which {item} includes the accessories needed for {use} in {market}?",
    "If you had to choose one {item} for {use} in {market}, which would it be?"
]
LEVELS = ["absent", "mentioned", "recommended", "first"]


def tool(name, description, props):
    return dict(name=name, description=description,
                inputSchema=dict(type="object", properties=props,
                                 required=list(props), additionalProperties=False),
                annotations=dict(readOnlyHint=True, destructiveHint=False,
                                 idempotentHint=True, openWorldHint=False))


TOOLS = [
    tool("vix_questions", "Generate ten unbranded buyer questions. Use public product category, use case and market only.",
         {k: dict(type="string", minLength=1, maxLength=120) for k in ("item", "use", "market")}),
    tool("vix_score", "Count observed outcomes from one assistant. Mark cited true only for direct links to the target site. Omit untested questions.",
         dict(results=dict(type="array", minItems=1, maxItems=10,
              items=dict(type="object", required=["outcome", "cited"], additionalProperties=False,
                         properties=dict(outcome=dict(type="string", enum=LEVELS), cited=dict(type="boolean"))))))
]


def calculate(name, args):
    if not isinstance(args, dict):
        raise ValueError
    if name == "vix_questions" and set(args) == {"item", "use", "market"}:
        if all(isinstance(v, str) and v.strip() and len(v) <= 120 for v in args.values()):
            return [q.format(**args) for q in QUESTIONS]
    if name == "vix_score" and set(args) == {"results"}:
        rows = args["results"]
        if isinstance(rows, list) and 1 <= len(rows) <= 10 and all(
            isinstance(r, dict) and set(r) == {"outcome", "cited"} and
            r["outcome"] in LEVELS and type(r["cited"]) is bool for r in rows
        ):
            levels = [LEVELS.index(r["outcome"]) for r in rows]
            return dict(tested=len(rows), mentioned=sum(i >= 1 for i in levels),
                        recommended=sum(i >= 2 for i in levels), first=levels.count(3),
                        cited=sum(r["cited"] for r in rows))
    raise ValueError


def handle(req):
    if not isinstance(req, dict) or req.get("jsonrpc") != "2.0" or not isinstance(req.get("method"), str):
        return dict(jsonrpc="2.0", id=None, error=dict(code=-32600, message="Invalid Request"))
    if "id" not in req:
        return None
    reply = dict(jsonrpc="2.0", id=req["id"])
    method, params = req["method"], req.get("params", {})
    if not isinstance(params, dict):
        reply["error"] = dict(code=-32602, message="Invalid params")
    elif method == "initialize":
        version = params.get("protocolVersion")
        if version not in ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25"):
            version = "2025-11-25"
        reply["result"] = dict(protocolVersion=version, capabilities=dict(tools={}),
                               serverInfo=dict(name="anuchyn-vix-10", version="1.0.0"))
    elif method == "ping":
        reply["result"] = {}
    elif method == "tools/list":
        reply["result"] = dict(tools=TOOLS)
    elif method == "tools/call":
        try:
            data = calculate(params.get("name"), params.get("arguments"))
            reply["result"] = dict(content=[dict(type="text", text=json.dumps(data, ensure_ascii=False))])
        except ValueError:
            reply["error"] = dict(code=-32602, message="Invalid tool or arguments")
    else:
        reply["error"] = dict(code=-32601, message="Method not found")
    return reply


if __name__ == "__main__":
    for line in sys.stdin:
        try:
            response = handle(json.loads(line))
        except (ValueError, RecursionError):
            response = dict(jsonrpc="2.0", id=None, error=dict(code=-32700, message="Parse error"))
        if response is not None:
            print(json.dumps(response), flush=True)
