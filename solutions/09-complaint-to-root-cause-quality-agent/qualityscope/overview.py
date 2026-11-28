"""What the synthetic data holds: counted from the files, not stated from the design."""
from collections import Counter

from . import DATA, INFERRED, MISSING, VERIFIED, load


def measured() -> dict:
    lots = load("lots.json")
    genealogy = load("genealogy.json")
    process = load("process.json")
    complaints = load("complaints.json")["complaints"]
    shipments = load("shipments.json")["shipments"]
    stock = load("stock.json")["positions"]
    inspections = load("inspections.json")
    links = genealogy["links"]
    status = Counter(link["status"] for link in links)
    kinds = Counter(link["kind"] for link in links)
    bins = Counter(stay["bin"] for s in genealogy["supplier_lots"] for stay in s["stays"])

    def place(rows: list[dict]) -> str:
        where = {("allocated" if p["location"] == "warehouse" and p.get("allocated_to") else p["location"]) for p in rows}
        return where.pop() if len(where) == 1 else "split over two places"

    return {
        "as_of": lots["as_of"],
        "plants": len(lots["plants"]), "stations": len(lots["stations"]), "finished_lots": len(lots["lots"]),
        "supplier_lots": len(genealogy["supplier_lots"]),
        "supplier_lots_delivered_to_two_plants": sum(
            1 for s in genealogy["supplier_lots"] if len({stay["plant"] for stay in s["stays"]}) > 1),
        "bins_shared_by_two_supplier_lots": sum(1 for count in bins.values() if count > 1),
        "genealogy_links": len(links), "station_links": kinds["station"], "supplier_lot_links": kinds["supplier_lot"],
        "links_verified": status[VERIFIED], "links_inferred": status[INFERRED], "links_missing": status[MISSING],
        "process_records": len(process["records"]), "tool_changes": len(process["tool_changes"]),
        "complaints": len(complaints),
        "complaints_closed": sum(1 for c in complaints if c["status"] == "closed"),
        "complaints_open": sum(1 for c in complaints if c["status"] == "open"),
        "customers": len(load("products.json")["customers"]), "products": len(load("products.json")["products"]),
        "shipments": len(shipments), "shipments_by_status": dict(sorted(Counter(s["status"] for s in shipments).items())),
        "lots_by_place": dict(sorted(Counter(place(rows) for rows in stock.values()).items())),
        "inspection_records": len(inspections["final"]) + len(inspections["incoming"]),
        "scenarios": len(list((DATA / "scenarios").glob("*.json"))),
        "suite_proposals": len(list((DATA / "suite-proposals").glob("*.json"))),
    }


def text() -> str:
    m = measured()
    return "\n".join([
        f"Halden Industrial, synthetic data as of {m['as_of']}. Counted from the files.", "",
        f"{m['plants']} plants, {m['stations']} stations, {m['products']} products, {m['customers']} customers by code.",
        f"{m['finished_lots']} finished lots, {m['supplier_lots']} supplier lots "
        f"({m['supplier_lots_delivered_to_two_plants']} delivered to two plants; "
        f"{m['bins_shared_by_two_supplier_lots']} bins shared by two supplier lots).",
        f"{m['genealogy_links']} genealogy links: {m['station_links']} station bookings and "
        f"{m['supplier_lot_links']} supplier-lot links.",
        f"  verified {m['links_verified']}, inferred {m['links_inferred']} (planted), missing {m['links_missing']} (planted).",
        f"{m['process_records']} process-data records, {m['tool_changes']} tool changes.",
        f"{m['complaints']} complaints: {m['complaints_closed']} closed (history), {m['complaints_open']} open "
        "(one per scenario); one more arrives inside a scenario.",
        f"{m['shipments']} shipments: " + ", ".join(f"{k} {v}" for k, v in m["shipments_by_status"].items()) + ".",
        "Lots by place: " + ", ".join(f"{k} {v}" for k, v in m["lots_by_place"].items()) + ".",
        f"{m['inspection_records']} inspection records. {m['scenarios']} scenarios, {m['suite_proposals']} suite proposal.",
    ])
