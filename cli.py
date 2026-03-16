#!/usr/bin/env python3
"""CLI for vertical-scorer."""
import argparse, json, sys
from verticalscorer.scorer import Scorer, Vertical

def _load_scorer(args):
    if args.config:
        return Scorer.from_yaml(args.config, db_path=args.db)
    # Demo verticals if no config
    return Scorer(verticals=[
        Vertical("core_product", stage="live", weight=1.0, revenue_proximity=1.0,
                 keywords=["core", "product", "customer", "revenue", "feature"]),
        Vertical("new_market", stage="pilot", weight=0.7, revenue_proximity=0.5,
                 keywords=["expansion", "new market", "pilot", "experiment"]),
        Vertical("r_and_d", stage="idea", weight=0.3, revenue_proximity=0.1,
                 keywords=["research", "prototype", "experiment", "explore"]),
    ], db_path=args.db)

def cmd_score(args):
    s = _load_scorer(args)
    ctx = json.loads(args.context) if args.context else None
    r = s.score(args.type, args.key or "", context=ctx, detail=args.detail or "",
                technical_score=args.technical, scope=args.scope)
    print(f"Business score: {r['business_score']}")
    print(f"  Technical: {r['technical_score']} x Vertical: {r['vertical_multiplier']} + Revenue: {r['revenue_proximity']}")
    print(f"  Verticals: {', '.join(r['touched_verticals']) or 'none detected'}")

def cmd_priorities(args):
    s = _load_scorer(args)
    for p in s.priorities():
        marker = ">>" if p["weight"] >= 0.7 else "  "
        print(f"  {marker} {p['vertical']} [{p['stage']}] weight={p['weight']}: {p['recommendation']}")

def cmd_focus(args):
    s = _load_scorer(args)
    r = s.focus_report()
    print(r["message"])
    if r["focus"]:
        print(f"\nFocus:")
        for v in r["focus"]: print(f"  {v['vertical']} [{v['stage']}]")
    if r["defer"]:
        print(f"\nDefer:")
        for v in r["defer"]: print(f"  {v['vertical']} [{v['stage']}]")

def main():
    p = argparse.ArgumentParser(prog="vs", description="Multi-Vertical Business Scorer")
    p.add_argument("--db", help="Database path"); p.add_argument("--config", help="YAML config file")
    sub = p.add_subparsers(dest="cmd")

    s = sub.add_parser("score"); s.add_argument("--type", required=True)
    s.add_argument("--key"); s.add_argument("--context"); s.add_argument("--detail")
    s.add_argument("--technical", type=float, default=0.5); s.add_argument("--scope", default="vertical")
    s.set_defaults(func=cmd_score)

    s = sub.add_parser("priorities"); s.set_defaults(func=cmd_priorities)
    s = sub.add_parser("focus"); s.set_defaults(func=cmd_focus)

    args = p.parse_args()
    if not args.cmd: p.print_help(); sys.exit(1)
    args.func(args)

if __name__ == "__main__": main()
