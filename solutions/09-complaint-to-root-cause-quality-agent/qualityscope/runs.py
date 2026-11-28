"""The record of a run with a real model: what ran, when, what it cost, and how it compared.

A recorded run is started by a person with their own model key (python -m
qualityscope run SCENARIO --record). The key is read by the shared model connector
from a file at the moment of each call; nothing here reads, prints or stores it.

For one run this writes four files under reports/runs/:

  <stem>.md            the page for the Head of Quality Assurance, as built
  <stem>.record.json   the page's record (hash, time, models, sources); what a signature is checked against
  <stem>.run.md        the run in short: model, date, tokens, cost, hand-in checks, answer-key comparison
  <stem>.json          everything: every turn of every agent, every tool call and result

Cost is worked out from the token counts and the dated list prices kept by the AI
Value Ledger (solution 10, data/prices.json). Run records count cache reads inside
the input total, so the figure is an upper bound.
"""
import json
from pathlib import Path

from . import REPORTS, SOLUTIONS

PRICES = SOLUTIONS / "10-ai-value-ledger" / "data" / "prices.json"
EFFORTS = ("low", "medium")     # recorded runs of this solution are made at medium effort or lower


def cost(runs: list[dict], prices: dict | None = None) -> dict:
    """List-price cost of the agents' runs, from the ledger's dated price table. An unpriced model gives no
    figure rather than a guess."""
    table = prices if prices is not None else json.loads(PRICES.read_text(encoding="utf-8"))
    usd, unpriced = 0.0, []
    for run in runs:
        name = (run["model"] or "").split(",")[0].strip()
        price = table["models"].get(name)
        if price is None:
            unpriced.append(name)
            continue
        usd += run["tokens"]["input"] / 1e6 * price["input"] + run["tokens"]["output"] / 1e6 * price["output"]
    priced = not unpriced
    return {"usd": round(usd, 4) if priced else None,
            "eur": round(usd * table["eur_per_usd"], 4) if priced else None,
            "eur_per_usd": table["eur_per_usd"], "prices_as_read_on": table["as_read_on"],
            "prices_source": table["source"], "unpriced_models": sorted(set(unpriced)),
            "note": "List prices; the euro rate is an assumption. Cache reads are counted inside the input total, "
                    "so this is an upper bound." if priced else
                    "No price in the table for: " + ", ".join(sorted(set(unpriced))) + ". No cost is stated."}


def summary(result: dict, run_date: str, prices: dict | None = None) -> dict:
    """The run in short, as data."""
    score = result["score"]
    return {
        "scenario": result["scenario"], "case": result["case"], "run_date": run_date,
        "models": result["models"],
        "agents": [{"agent": run["agent"], "against": run.get("against"), "model": run["model"], "ended": run["ended"],
                    "turns": run["turns"], "tokens": run["tokens"], "seconds": run["seconds"]} for run in result["runs"]],
        "tokens": result["tokens"], "cost": cost(result["runs"], prices),
        "seconds_to_page": result["seconds_to_page"],
        "hand_in_checks": {
            "investigator_hand_in_accepted": result["hand_ins_accepted"]["investigator"],
            "challenges_accepted": result["hand_ins_accepted"]["challenges"],
            "handed_back_for_correction": len(result["handed_back"]),
            "handed_back": [{"agent": h["agent"], "why": h["why"]} for h in result["handed_back"]]},
        "refused_or_held_on_the_way": [{"agent": r["agent"], "rule": r["rule"], "operation": r["operation"]}
                                       for r in result["refused"]],
        "answer_key": {"compared": score["compared"], "agreed": score["agreed"], "rows": score["rows"],
                       "missed_lots": score["missed"], "added_lots": score["added"]},
        "holds": result["summary"], "page_sha256": result["record"]["page_sha256"],
        "audit": result["audit"], "briefing_version": result["briefing_version"],
        "earlier_cases_offered": next((s.get("earlier_cases_offered") for s in result["steps"]
                                       if s["step"] == "investigate"), 0)}


def text(s: dict) -> str:
    """The run in short, as a page."""
    c, key, checks = s["cost"], s["answer_key"], s["hand_in_checks"]
    scripted = any(a["model"].startswith("scripted") for a in s["agents"])
    lines = [
        f"# Recorded run: {s['scenario']}, {s['run_date']}", "",
        ("**Prepared replies in place of a model. This record shows the runner working; it is not a model run.**"
         if scripted else
         "One run of the two agents on a real model, started by a person with their own key. One run is one run: it "
         "shows what this model did this once on synthetic data, not a rate."), "",
        "| Agent | Model | Ended | Turns | Tokens in | Tokens out | Seconds |", "|---|---|---|---|---|---|---|"]
    for a in s["agents"]:
        who = a["agent"] + (f" (against the {a['against']} proposal)" if a["against"] else "")
        lines.append(f"| {who} | {a['model']} | {a['ended']} | {a['turns']} | {a['tokens']['input']:,} | "
                     f"{a['tokens']['output']:,} | {a['seconds']} |")
    lines += ["", f"- Tokens: {s['tokens']['input']:,} in, {s['tokens']['output']:,} out. "
                  f"{s['seconds_to_page']} seconds from the first step to the page.",
              (f"- Cost at list prices read on {c['prices_as_read_on']}: USD {c['usd']:.2f}, EUR {c['eur']:.2f} at "
               f"{c['eur_per_usd']} per USD (assumption). {c['note']}" if c["usd"] is not None else f"- Cost: {c['note']}"),
              f"- Company briefing version {s['briefing_version']}. Earlier cases offered from the case book: "
              f"{s['earlier_cases_offered']}.",
              f"- Hand-in checks: investigator's hand-in {'accepted' if checks['investigator_hand_in_accepted'] else 'NOT accepted'}; "
              f"challenges accepted: {', '.join(checks['challenges_accepted']) or 'none'}; handed back for correction "
              f"on the way: {checks['handed_back_for_correction']}."]
    for h in checks["handed_back"]:
        lines.append(f"  - {h['agent']}: {h['why']}")
    refused: dict[tuple, int] = {}
    for r in s["refused_or_held_on_the_way"]:
        refused[(r["agent"], r["operation"], r["rule"])] = refused.get((r["agent"], r["operation"], r["rule"]), 0) + 1
    lines.append("- Refused or held by the controls on the way: " + ("; ".join(
        f"{agent} {operation or 'a call'} ({rule}) x{n}" for (agent, operation, rule), n in refused.items()) or "nothing") + ".")
    h = s["holds"]
    lines += [f"- Holds: {h['placed_by_an_agent']} placed by an agent, {h['awaiting_confirmation']} awaiting "
              f"confirmation, {h['waiting_for_a_signature']} record(s) waiting for a signature.",
              f"- The Control Tower recorded {s['audit']['records']} steps; {s['audit']['chain']}. Page hash "
              f"`{s['page_sha256']}`.", "",
              f"## Against the answer key (no agent was shown it): {key['agreed']} of {key['compared']} checks agree", "",
              "| Check | Agrees | Expected | Found |", "|---|---|---|---|"]
    for row in key["rows"]:
        show = lambda v: (", ".join(map(str, v)) if isinstance(v, list) else str(v)).replace("|", "/")  # noqa: E731
        lines.append(f"| {row['check']} | {'yes' if row['ok'] else 'NO'} | {show(row['expected'])} | {show(row['found'])} |")
    lines += ["", f"Affected lots the recommended scope misses: {', '.join(key['missed_lots']) or 'none'}. Lots it "
                  f"adds that the answer key does not call affected: {', '.join(key['added_lots']) or 'none'}.", ""]
    return "\n".join(lines)


def write(path: Path, content: str) -> None:
    with Path(path).open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(content if content.endswith("\n") else content + "\n")


def record(result: dict, run_date: str, model_name: str, folder: Path | None = None, prices: dict | None = None) -> str:
    """Keep one run under reports/runs/. Returns the stem of the files written. An earlier run of the same
    scenario, date and model is never overwritten: the new one gets a letter."""
    folder = Path(folder) if folder else REPORTS / "runs"
    folder.mkdir(parents=True, exist_ok=True)
    base = stem = f"{result['scenario']}-{run_date}-{model_name}"
    for letter in "bcdefghijklmnopqrstuvwxyz":
        if not (folder / f"{stem}.json").exists():
            break
        stem = f"{base}-run-{letter}"
    s = summary(result, run_date, prices)
    write(folder / f"{stem}.md", result["page"])
    write(folder / f"{stem}.record.json", json.dumps(result["record"], indent=1, ensure_ascii=False))
    write(folder / f"{stem}.run.md", text(s))
    write(folder / f"{stem}.json", json.dumps({"run": s, **result}, indent=1, ensure_ascii=False))
    return stem
