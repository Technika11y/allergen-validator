"""allergen-validator <dish.json> — check that declared allergens match the ingredients.

Exit 1 if any allergen present in the ingredients is undeclared (safety error)."""
import argparse
import json
import sys

from .validate import validate, has_errors

_ORDER = {"error": 0, "warn": 1, "info": 2}


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    parser = argparse.ArgumentParser(prog="allergen-validator")
    parser.add_argument("dish", help="dish JSON: {name, regime, ingredients[], declared_allergens[]}")
    parser.add_argument("--sarif", action="store_true", help="emit SARIF 2.1.0 for code scanning")
    args = parser.parse_args(argv)

    try:
        with open(args.dish) as fh:
            dish = json.load(fh)
        if not isinstance(dish, dict):
            raise ValueError("dish must be a JSON object")
        findings = validate(dish)
    except (OSError, ValueError, TypeError, AttributeError) as e:  # unreadable or wrong shape
        print(f"allergen-validator: cannot check {args.dish}: {e}", file=sys.stderr)
        return 2
    if args.sarif:
        from .sarif import to_sarif
        print(json.dumps(to_sarif(findings, args.dish), indent=2))
        return 1 if has_errors(findings) else 0
    for f in sorted(findings, key=lambda x: _ORDER.get(x["severity"], 9)):
        print(f"{f['severity'].upper():5} {f['rule']}  {f['message']}", file=sys.stderr)
    if not findings:
        print("OK — declared allergens match the ingredients", file=sys.stderr)

    return 1 if has_errors(findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
