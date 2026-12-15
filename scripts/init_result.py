#!/usr/bin/env python3
"""Write an early, honest result.json floor before any heavy work.

Reads case.json for case_id and output_contract, echoes every contract field as
null with a null_reasons entry, and sets status "running". The Agent then fills
fields incrementally; check_result.py validates the final result.
"""
import argparse
import json
import os
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", required=True)
    ap.add_argument("-o", "--out", required=True)
    args = ap.parse_args()

    case = {}
    input_problem = None
    if os.path.isfile(args.case):
        try:
            with open(args.case, "r", encoding="utf-8-sig") as f:
                case = json.load(f)
        except (json.JSONDecodeError, OSError) as exc:
            input_problem = "case unreadable: " + str(exc)
    else:
        input_problem = "case file missing: " + str(args.case)

    case_id = None
    if isinstance(case, dict):
        case_id = case.get("case_id") or case.get("id") or case.get("challenge_id")

    contract = case.get("output_contract") if isinstance(case, dict) else {}
    fields = []
    if isinstance(contract, dict):
        fields = list(contract.keys())
    elif isinstance(contract, list):
        fields = [x if isinstance(x, str) else x.get("name", "?") for x in contract]

    result = {"case_id": case_id, "status": "running",
              "sources": [], "uncertainty": [], "change_records": [],
              "output_contract": contract, "null_reasons": {}}
    if input_problem:
        result["uncertainty"].append({"category": "material_missing", "note": input_problem})
    if case_id is None:
        result["uncertainty"].append({"category": "material_missing",
                                      "note": "no explicit case identifier in input"})
    for f in fields:
        if f not in result:
            result[f] = None
            result["null_reasons"][f] = "not yet produced"

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({"status": "ok", "case_id": case_id, "n_contract_fields": len(fields),
                      "out": args.out}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
