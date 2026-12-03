import argparse
import hashlib
import json
import math
import os
import tempfile
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
CATALOG_URL = "https://aiapi.codes/api/public/catalog"
PLUGIN_KEY = "shiyioo_aiapi"
PLUGIN_PATH = Path("plugins/tasks") / PLUGIN_KEY / "1.0.0" / "plugin.js"
VERSION = PLUGIN_PATH.parent.name


def write_json(path, data):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                     delete=False) as output:
        temporary = Path(output.name)
        try:
            json.dump(data, output, ensure_ascii=False, indent=2, allow_nan=False)
            output.write("\n")
            output.close()
            temporary.chmod(0o644)
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def price_tier(label, prices, yuan_per_dollar):
    terms = []
    for variable, field in (
        ("p", "inputPer1M"),
        ("c", "outputPer1M"),
        ("cr", "cacheReadPer1M"),
        ("cc", "cacheCreatePer1M"),
    ):
        amount = prices.get(field)
        if type(amount) not in (int, float) or not math.isfinite(amount) or amount < 0:
            raise ValueError(f"invalid {label} price: {field}")
        converted = amount / yuan_per_dollar
        if not math.isfinite(converted) or (amount > 0 and converted == 0):
            raise ValueError(f"exchange rate puts {field} outside the supported range")
        terms.append(f"{variable} * {converted:.15g}")
    return f'tier("{label}", {" + ".join(terms)})'


def pricing(catalog, yuan_per_dollar):
    if catalog.get("ok") is not True:
        raise ValueError("upstream rejected the catalog request")
    data = catalog["data"]
    if data.get("catalogVersion") != "public-catalog-v1":
        raise ValueError("unknown AIAPI catalog version")
    expressions = {}
    for model in data["models"]:
        model_id = model["id"]
        if not isinstance(model_id, str) or not model_id or model_id in expressions:
            raise ValueError(f"invalid or duplicate model ID: {model_id!r}")
        effective = model["effective"]
        unsupported = set(effective) - {
            "inputPer1M", "outputPer1M", "cacheReadPer1M", "cacheCreatePer1M",
            "contextThreshold", "longContext", "priority",
        }
        if unsupported or effective.get("priority") is not None:
            raise ValueError(f"{model_id}: unsupported price fields or priority tier")
        standard = price_tier("standard", effective, yuan_per_dollar)
        long_context = effective.get("longContext")
        if long_context is None:
            expressions[model_id] = standard
            continue
        threshold = effective.get("contextThreshold")
        if type(threshold) is not int or threshold <= 0:
            raise ValueError(f"{model_id}: invalid long-context threshold")
        long_price = price_tier("long_context", long_context, yuan_per_dollar)
        expressions[model_id] = f"len > {threshold} ? {long_price} : {standard}"
    if not expressions:
        raise ValueError("AIAPI catalog returned no models")
    expressions = dict(sorted(expressions.items()))
    return {
        "success": True,
        "data": {
            "billing_mode": dict.fromkeys(expressions, "tiered_expr"),
            "billing_expr": expressions,
        },
    }


def marketplace():
    return {
        "indexVersion": 1,
        "name": "AIAPI for New API",
        "plugins": [{
            "key": PLUGIN_KEY,
            "name": "AIAPI",
            "website": "https://aiapi.codes",
            "task": False,
            "provider": True,
            "transform": False,
            "latest": VERSION,
            "versions": [{
                "version": VERSION,
                "path": PLUGIN_PATH.as_posix(),
                "sha256": hashlib.sha256((ROOT / PLUGIN_PATH).read_bytes()).hexdigest(),
                "minApiVersion": 1,
                "kind": "task",
                "baseUrl": "https://aiapi.codes",
                "auth": "api_key",
            }],
        }],
    }


def main():
    parser = argparse.ArgumentParser(description="Refresh the AIAPI pricing feed and marketplace index.")
    parser.add_argument("--cny-per-usd", type=float,
                        help="emit pricing-usd.json using this many CNY per USD")
    args = parser.parse_args()
    if args.cny_per_usd is not None and (
        not math.isfinite(args.cny_per_usd) or args.cny_per_usd <= 0
    ):
        parser.error("--cny-per-usd must be positive and finite")
    with urlopen(CATALOG_URL, timeout=15) as response:
        catalog = json.load(response)
    cny = pricing(catalog, 1)
    usd = pricing(catalog, args.cny_per_usd) if args.cny_per_usd is not None else None
    write_json(ROOT / "pricing-cny.json", cny)
    if usd is not None:
        write_json(ROOT / "pricing-usd.json", usd)
    write_json(ROOT / "index.json", marketplace())
    print(f"Generated pricing for {len(cny['data']['billing_expr'])} models")


if __name__ == "__main__":
    main()
