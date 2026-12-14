"""Read-only example for VigVag's remote MCP. Python 3, no dependencies."""
import argparse
import json
from urllib.request import Request, urlopen

URL = "https://vigvag.ru/ai/vigvag-public-mcp.php"

def rpc(method, params=None, request_id=1):
    payload = {"jsonrpc": "2.0", "id": request_id, "method": method}
    if params is not None:
        payload["params"] = params
    request = Request(URL, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json",
                 "Accept": "application/json, text/event-stream",
                 "MCP-Protocol-Version": "2025-06-18"}, method="POST")
    with urlopen(request, timeout=20) as response:
        message = json.load(response)
    if "error" in message:
        raise RuntimeError(message["error"])
    result = message["result"]
    if result.get("isError"):
        raise RuntimeError(result.get("content"))
    return result

def call(name, arguments):
    result = rpc("tools/call", {"name": name, "arguments": arguments}, 3)
    if "structuredContent" in result:
        return result["structuredContent"]
    return json.loads(result["content"][0]["text"])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region", default="nizhny-novgorod")
    parser.add_argument("--quantity", type=float, default=140)
    args = parser.parse_args()
    if not 0 < args.quantity <= 10000000:
        parser.error("quantity must be positive and at most 10000000")
    info = rpc("initialize", {"protocolVersion": "2025-06-18",
        "capabilities": {}, "clientInfo": {"name": "vigvag-example", "version": "1.0"}})
    print("Server:", info["serverInfo"]["version"])
    tools = rpc("tools/list", {}, 2)["tools"]
    print("Advertised tools:", len(tools))
    rates = call("search_rates", {"region": args.region, "q": "штукатурка по маякам", "limit": 5})
    if not any(r["code"] == "W06" for r in rates.get("rates", [])):
        raise RuntimeError("Interior plastering rate W06 not found; inspect candidates.")
    result = call("preview_estimate", {"region": args.region,
        "items": [{"code": "W06", "quantity": args.quantity}]})
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print("Regional reference labor rates; price dates are included above.")
    print("Indicative labor estimate only; not a binding quotation.")

if __name__ == "__main__":
    main()
