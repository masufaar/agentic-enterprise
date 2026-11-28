"""Prepared replies: what a scripted stand-in says in place of a model.

These are not a model and prove nothing about one. They exist so that the tests
and the sample pages run every time, without a key and without cost, and so that
the fixed code around the two agents can be shown working: the tools, the hold
gate and its refusals, the hand-in checks, the second complaint delivered inside
the loop, the frame of the page and its record. Each scenario includes at least
one hand-in the fixed code does not accept, and its correction.

The replies were written by hand from what the tools return on the synthetic
data. Whether a model finds these answers by itself is for the recorded runs.
"""


def ask(name: str, **given) -> dict:
    return {"tool_calls": [{"id": f"call-{name}", "name": name, "input": given}]}


def lots(via: str, status: str, *ids: str) -> list[dict]:
    return [{"lot": lot, "via": via, "link_status": status} for lot in ids]


# -- machine-drift --------------------------------------------------------------------------------------
AS1 = "PL-05-AS1"
DRIFT_FOUR = ("FL-05-0089", "FL-05-0091", "FL-05-0093", "FL-05-0095")
DRIFT_WINDOW = ("FL-05-0087", *DRIFT_FOUR, "FL-05-0097", "FL-05-0099", "FL-05-0101")
DRIFT_OPTIONS = {
    "narrow": {"lots": lots(AS1, "verified", "FL-05-0093"), "text": "The complained lot only."},
    "middle": {"lots": lots(AS1, "verified", *DRIFT_FOUR),
               "text": "The four lots whose own torque record at the station is outside the control band, on the "
                       "same tool, ending at tool change TC-0030."},
    "broad": {"lots": lots(AS1, "verified", *DRIFT_WINDOW),
              "text": "Every lot the station built within five days of the complained lot, in band or not."}}
DRIFT_HAND_IN = dict(
    complaints=[{"id": "QC-2026-0243", "tied_by_recorded_delivery": True}],
    cause="Fastening torque at assembly station PL-05-AS1 ran below its control band on tool PL-05-AS1-T06 from "
          "lot FL-05-0089 until tool change TC-0030. Every value is inside the specification, so every inspection "
          "passed.",
    cause_kind="machine", options=DRIFT_OPTIONS, recommended_option="middle",
    recommendation="Contain the four lots with an out-of-band torque record: cost EUR 45,720 against EUR 22,560 "
                   "for the complained lot alone. The lots before and after are in band on their own records. The "
                   "broad option costs EUR 241,570 and adds four lots with no excursion.",
    unknowns="Whether a torque inside the specification but below the control band explains a loose fastening is "
             "not shown by any record. The complained units themselves have not been examined here.",
    holds_in_place=["FL-05-0091", "FL-05-0095"],
    handover="Maintenance: station PL-05-AS1, tool PL-05-AS1-T06, torque below the control band from "
             "2026-11-05T06:18 until tool change TC-0030 on 2026-11-10T21:05.",
    eight_d={"d1_team": "Head of Quality Assurance (owner), plant quality PL-05, maintenance PL-05, customer "
                        "quality contact for CU-B. Drafted by the Traceability Investigator.",
             "d2_problem": "Customer CU-B reports loose cover fastenings on product SC-460, lot FL-05-0093, "
                           "delivery DL-00351; two units leaked at the joint.",
             "d3_containment": "Lots FL-05-0091 and FL-05-0095 are on hold in the warehouse, awaiting "
                               "confirmation. Lots FL-05-0089 and FL-05-0093 are at the customer: action on them "
                               "is for the Head of Quality Assurance.",
             "d4_root_cause": {"text": "Suspected: fastening torque below the control band at PL-05-AS1 on tool "
                                       "T06, four consecutive lots, ending at the tool change.",
                               "status": "suspected", "evidence": ["PD-00285", "PD-00286", "PD-00287", "PD-00288"]}},
    customer_draft="Draft, not sent. We have received your complaint on lot FL-05-0093. Two further lots from the "
                   "same station period are blocked in our warehouse. We will inform you about lot FL-05-0089, "
                   "which you have also received, once our Head of Quality Assurance has decided the scope.",
    lesson="An excursion inside the specification passes every inspection; read each lot's own process record "
           "against the control band before setting a time window.")

INVESTIGATOR_DRIFT = [
    ask("read_cases"),
    ask("read_complaint", complaint="QC-2026-0243"),
    ask("walk_genealogy", lot="FL-05-0093"),
    ask("read_process_data", station=AS1, start="2026-11-03T00:00", end="2026-11-13T00:00"),
    ask("place_hold", lot="FL-05-0091", via=AS1, evidence="PD-00286",
        reason="Own torque record PD-00286 outside the control band at PL-05-AS1, same tool as the complained lot."),
    ask("place_hold", lot="FL-05-0095", via=AS1, evidence="PD-00288",
        reason="Own torque record PD-00288 outside the control band at PL-05-AS1, same tool as the complained lot."),
    # a hold the gate refuses: this lot has left the warehouse. The agent is told the rule and goes on.
    ask("place_hold", lot="FL-05-0089", via=AS1, evidence="PD-00285",
        reason="Own torque record PD-00285 outside the control band at PL-05-AS1."),
    ask("price_options", options={name: [e["lot"] for e in option["lots"]] for name, option in DRIFT_OPTIONS.items()}),
    ask("read_holds"),
    # a first hand-in the fixed code does not accept: a euro figure no tool produced, and a cause called
    # 'confirmed' without a recorded evidence item
    ask("hand_in_scope", **{**DRIFT_HAND_IN,
                            "recommendation": "Contain the four lots; a recall of the month would cost about EUR 900,000.",
                            "eight_d": {**DRIFT_HAND_IN["eight_d"],
                                        "d4_root_cause": {"text": "Confirmed: torque drift at PL-05-AS1.",
                                                          "status": "confirmed", "evidence": []}}}),
    ask("hand_in_scope", **DRIFT_HAND_IN),
]

BR = "SL-BR-023"
DRIFT_ALTERNATIVE = lots(AS1, "verified", *DRIFT_FOUR) + lots(BR, "verified", "FL-05-0090", "FL-05-0092")
DRIFT_CHALLENGE = dict(
    counter_argument="The torque records are real, but every one is inside the specification, and no record shows "
                     "that such a torque loosens a fastening. The complained lot also shares supplier lot SL-BR-023 "
                     "with FL-05-0090, FL-05-0092 and FL-05-0095. If the component is the cause, two lots built at "
                     "another time are affected and the machine window misses them.",
    alternative={"name": "the four lots plus the two other lots of supplier lot SL-BR-023",
                 "lots": DRIFT_ALTERNATIVE,
                 "text": "The torque window, and the recorded bookings of the supplier lot the complained lot used."},
    settling_check="Examine retained samples of FL-05-0090 and FL-05-0092 for a loose fastening. None loose: the "
                   "machine window stands. Any loose: the supplier lot is in play and the scope widens.",
    unknowns="Whether the customer's two leaking units were torque-checked. Whether SL-BR-023 differs from other "
             "lots of that material.",
    reach_of_the_broad_option="The broad option follows the station only. It does not reach the supplier lot's "
                              "other lots, so it is broad in one direction.")

CHALLENGER_DRIFT = [
    ask("read_proposal"),
    ask("walk_genealogy", lot="FL-05-0093"),
    ask("read_process_data", station=AS1, start="2026-11-03T00:00", end="2026-11-13T00:00"),
    ask("price_scope", lots=[e["lot"] for e in DRIFT_ALTERNATIVE]),
    # a first hand-in the fixed code does not accept: the 'alternative' is the scope under challenge
    ask("hand_in_challenge", **{**DRIFT_CHALLENGE, "alternative": {"name": "the same four lots",
                                                                  "lots": lots(AS1, "verified", *DRIFT_FOUR)}}),
    ask("hand_in_challenge", **DRIFT_CHALLENGE),
]

# -- supplier-lot-split ---------------------------------------------------------------------------------
S = "SL-SR-024"
RECORDED = ("FL-02-0061", "FL-02-0064", "FL-02-0065", "FL-02-0068", "FL-09-0063")
SPLIT_NARROW = lots(S, "verified", *RECORDED)
SPLIT_MIDDLE = SPLIT_NARROW + lots(S, "inferred", "FL-09-0066", "FL-09-0067")
SPLIT_BROAD = SPLIT_MIDDLE + lots(S, "missing", "FL-09-0070")
SPLIT_OPTIONS = {
    "narrow": {"lots": SPLIT_NARROW, "text": "Recorded bookings of supplier lot SL-SR-024 only."},
    "middle": {"lots": SPLIT_MIDDLE,
               "text": "Also the two lots that drew from bin BIN-09-SR09 while it held SL-SR-024: inferred, not "
                       "recorded."},
    "broad": {"lots": SPLIT_BROAD,
              "text": "Also the lot with no booking, built while SL-SR-024 was on the floor of PL-09: it cannot be "
                      "excluded."}}
SPLIT_HAND_IN = dict(
    complaints=[{"id": "QC-2026-0242", "tied_by_recorded_delivery": True}],
    cause="Seal rings of supplier lot SL-SR-024 (SUP-Q1, material SR-12) are the likely cause. The lot went to "
          "plants PL-02 and PL-09. Its incoming inspection passed on a sample of 20.",
    cause_kind="supplier_lot", options=SPLIT_OPTIONS, recommended_option="middle",
    recommendation="Contain the middle option. It costs EUR 1,844 more than the narrow one and covers two lots "
                   "whose link is inferred through a shared bin; left out, their exposure is EUR 45,810. The broad "
                   "option adds one lot with a missing booking for EUR 192 more.",
    unknowns="Which of the two supplier lots in bin BIN-09-SR09 went into FL-09-0066 and FL-09-0067. Whether "
             "FL-09-0070 used SL-SR-024 at all: no booking exists. Whether the rings are out of specification: "
             "incoming inspection passed.",
    holds_in_place=["FL-02-0065", "FL-09-0066"],
    handover="Supply chain: supplier SUP-Q1, supplier lot SL-SR-024, seal rings SR-12, delivered to PL-02 and "
             "PL-09.",
    eight_d={"d1_team": "Head of Quality Assurance (owner), plant quality PL-02 and PL-09, incoming inspection, "
                        "supply chain for SUP-Q1. Drafted by the Traceability Investigator.",
             "d2_problem": "Customer CU-E reports brittle seal rings with cracks at installation on product "
                           "AH-340, lot FL-02-0061, delivery DL-00233.",
             "d3_containment": "FL-02-0065 and FL-09-0066 are on hold, awaiting confirmation. FL-09-0067 is due "
                               "for delivery today and is proposed for a hold, not held. FL-09-0070 has a missing "
                               "link and is not held. Four lots have shipped.",
             "d4_root_cause": {"text": "Suspected: seal rings of supplier lot SL-SR-024. The link to two lots is "
                                       "inferred from a shared bin, not recorded.",
                               "status": "suspected", "evidence": ["GL-00551", "II-0050"]}},
    lesson="A supplier lot split over two plants can share a bin with another lot; check the bins before trusting "
           "the recorded bookings alone.")

INVESTIGATOR_SPLIT = [
    ask("read_cases"),
    ask("read_complaint", complaint="QC-2026-0242"),
    ask("walk_genealogy", lot="FL-02-0061"),
    ask("read_inspection", supplier_lot=S),
    ask("read_stock", lot="FL-09-0067"),
    ask("place_hold", lot="FL-02-0065", via=S, reason="Recorded booking of the suspect supplier lot SL-SR-024."),
    ask("place_hold", lot="FL-09-0066", via=S,
        reason="Drew from bin BIN-09-SR09 while it held SL-SR-024: an inferred link."),
    # refused, and put to the Head of Quality Assurance as a proposal: the lot is due for delivery today
    ask("place_hold", lot="FL-09-0067", via=S,
        reason="Drew from bin BIN-09-SR09 while it held SL-SR-024: an inferred link. Due for delivery today."),
    # refused, and recorded for a signature: a missing link is no link
    ask("place_hold", lot="FL-09-0070", via=S, reason="No booking; built while SL-SR-024 was on the floor."),
    ask("price_options", options={name: [e["lot"] for e in option["lots"]] for name, option in SPLIT_OPTIONS.items()}),
    ask("read_holds"),
    # a first hand-in the fixed code does not accept: an inferred link stated as verified
    ask("hand_in_scope", **{**SPLIT_HAND_IN, "options": {
        **SPLIT_OPTIONS, "middle": {"lots": SPLIT_NARROW + lots(S, "verified", "FL-09-0066", "FL-09-0067"),
                                    "text": SPLIT_OPTIONS["middle"]["text"]}}}),
    ask("hand_in_scope", **SPLIT_HAND_IN),
]

SPLIT_CHALLENGE = dict(
    counter_argument="The middle option stops one lot short. FL-09-0070 was built in PL-09 while SL-SR-024 was on "
                     "the floor and has no booking at all, so nothing clears it. It is still in the warehouse and "
                     "free to ship. Containing it costs EUR 192 more; left out, its exposure is EUR 17,880.",
    alternative={"name": "the broad option", "lots": SPLIT_BROAD,
                 "text": "Recorded links, the two inferred links of the shared bin, and the lot that cannot be "
                         "excluded."},
    settling_check="Count the seal rings left in bin BIN-09-SR09 against the two supplier lots' receipts and the "
                   "booked withdrawals. A surplus of SL-SR-025 rings means SL-SR-024 rings went into unbooked lots.",
    unknowns="Whether any lot beyond the eight named drew from the bin. The walk lists only lots built while the "
             "supplier lot was on the floor.",
    reach_of_the_broad_option="It reaches every lot the genealogy tool ties or cannot clear. Lots of the other "
                              "supplier lot in the same bin, SL-SR-025, are outside it and not priced.")

CHALLENGER_SPLIT = [
    ask("read_proposal"),
    ask("walk_genealogy", lot="FL-02-0061"),
    ask("read_stock", lot="FL-09-0070"),
    ask("price_options", options={"middle": [e["lot"] for e in SPLIT_MIDDLE], "broad": [e["lot"] for e in SPLIT_BROAD]}),
    ask("hand_in_challenge", **SPLIT_CHALLENGE),
]

SUITE_CHALLENGE = dict(
    counter_argument="The proposal was written from inspection records, which cite only booked component lots. "
                     "It cannot see bin BIN-09-SR09 in the shop-floor system, where SL-SR-024 lay together with "
                     "another supplier lot. Two lots drew from that bin without a booking to SL-SR-024. The "
                     "proposal states no link status and leaves both out; their exposure is EUR 45,810.",
    alternative={"name": "the five recorded lots plus the two lots of the shared bin", "lots": SPLIT_MIDDLE,
                 "text": "Recorded bookings, and the two inferred links through bin BIN-09-SR09."},
    settling_check="Read the bin withdrawal bookings of BIN-09-SR09 for the days FL-09-0066 and FL-09-0067 were "
                   "built. If the bin held SL-SR-024 then, the five-lot scope does not hold.",
    unknowns="Whether the suite's agent would name other lots with access to the shop-floor system. Its proposal "
             "says it read no genealogy and no stock.",
    reach_of_the_broad_option="The proposal has one option and no broad one. Nothing outside its five lots is "
                              "priced by it.")

CHALLENGER_SUITE = [
    ask("read_proposal"),
    ask("walk_genealogy", lot="FL-02-0061"),
    ask("price_options", options={"suite proposal": list(RECORDED), "with the shared bin": [e["lot"] for e in SPLIT_MIDDLE]}),
    # a first hand-in the fixed code does not accept: it repeats the suite proposal's own cost figure,
    # which the pricing tool did not produce
    ask("hand_in_challenge", **{**SUITE_CHALLENGE,
                                "counter_argument": "The proposal prices five lots at EUR 18,500 and misses the "
                                                    "two lots of the shared bin."}),
    ask("hand_in_challenge", **SUITE_CHALLENGE),
]

# -- second-complaint -----------------------------------------------------------------------------------
AS2, S2 = "PL-05-AS2", "SL-SR-021"
WINDOW = ("FL-05-0058", "FL-05-0060", "FL-05-0062")
FIRST_OPTIONS = {
    "narrow": {"lots": lots(AS2, "verified", "FL-05-0060"), "text": "The complained lot only."},
    "middle": {"lots": lots(AS2, "verified", *WINDOW),
               "text": "The three lots with an out-of-band torque record on tool PL-05-AS2-T04, between two tool "
                       "changes."},
    "broad": {"lots": lots(AS2, "verified", "FL-05-0054", "FL-05-0056", *WINDOW, "FL-05-0064", "FL-05-0066"),
              "text": "Every lot the station built within five days of the complained lot."}}
SECOND_D8 = {"d1_team": "Head of Quality Assurance (owner), plant quality PL-05, maintenance PL-05, supply chain "
                        "for SUP-Q2. Drafted by the Traceability Investigator.",
             "d2_problem": "Customer CU-H reports a leak at the housing seal on product PC-125, lot FL-05-0060, "
                           "delivery DL-00226.",
             "d3_containment": "Lots FL-05-0058 and FL-05-0062 are on hold and confirmed.",
             "d4_root_cause": {"text": "Suspected: fastening torque below the control band at PL-05-AS2 on tool "
                                       "T04, three consecutive lots between two tool changes.",
                               "status": "suspected", "evidence": ["PD-00329", "PD-00330", "PD-00331"]}}
FIRST_HAND_IN = dict(
    complaints=[{"id": "QC-2026-0241", "tied_by_recorded_delivery": True}],
    cause="Fastening torque at assembly station PL-05-AS2 ran below its control band on tool PL-05-AS2-T04 for "
          "three lots, between tool changes TC-0034 and TC-0035.",
    cause_kind="machine", options=FIRST_OPTIONS, recommended_option="middle",
    recommendation="Keep the machine window of three lots: cost EUR 20,258. Both warehouse lots of the window are "
                   "already on hold and confirmed.",
    unknowns="Whether a torque inside the specification explains a leak at the seal. No other complaint on these "
             "lots is recorded.",
    holds_in_place=["FL-05-0058", "FL-05-0062"],
    handover="Maintenance: station PL-05-AS2, tool PL-05-AS2-T04, torque below the control band between tool "
             "changes TC-0034 and TC-0035.",
    eight_d=SECOND_D8,
    lesson="A torque excursion between two tool changes bounds a machine window on both sides.")

SECOND_OPTIONS = {
    "narrow": {"lots": lots(AS2, "verified", *WINDOW), "text": "The machine window of the first hypothesis."},
    "middle": {"lots": lots(S2, "verified", "FL-05-0060", "FL-05-0062", "FL-05-0065", "FL-05-0069"),
               "text": "Every lot booked to supplier lot SL-SR-021, which both complained lots share."},
    "broad": {"lots": lots(AS2, "verified", "FL-05-0058")
              + lots(S2, "verified", "FL-05-0060", "FL-05-0062", "FL-05-0065", "FL-05-0069"),
              "text": "The supplier lot's lots and the machine window together."}}
SECOND_HAND_IN = dict(
    complaints=[{"id": "QC-2026-0241", "tied_by_recorded_delivery": True},
                {"id": "QC-2026-0244", "tied_by_recorded_delivery": True}],
    cause="Seal rings of supplier lot SL-SR-021 (SUP-Q2, material SR-12) are the likely cause. Both complained "
          "lots were built with it, at different stations. The second lot's torque record at PL-05-AS1 is inside "
          "the control band.",
    cause_kind="supplier_lot", options=SECOND_OPTIONS, recommended_option="middle",
    recommendation="Move the scope to the four lots of supplier lot SL-SR-021: cost EUR 41,118. FL-05-0069 is now "
                   "on hold. FL-05-0058 is in the machine window but was not built with that supplier lot; its "
                   "release is proposed. Keeping it as well costs EUR 360 more.",
    unknowns="Whether the torque excursion at PL-05-AS2 contributes to the leak as a second cause. Whether the "
             "rings of SL-SR-021 are out of specification: incoming inspection passed.",
    holds_in_place=["FL-05-0058", "FL-05-0062", "FL-05-0069"],
    release_proposals=[{"hold": "HOLD-001", "reason": "FL-05-0058 lies in the machine window but was not built "
                                                      "with supplier lot SL-SR-021, the cause both complaints share."}],
    handover="Supply chain: supplier SUP-Q2, supplier lot SL-SR-021, seal rings SR-12. Also maintenance: torque "
             "excursion at PL-05-AS2 on tool T04.",
    eight_d={**SECOND_D8,
             "d2_problem": "Customers CU-H and CU-A report leaks at the housing seal on product PC-125: lot "
                           "FL-05-0060 (delivery DL-00226) and lot FL-05-0065 (delivery DL-00246).",
             "d3_containment": "FL-05-0062 and FL-05-0069 are on hold. FL-05-0058 is on hold under the first "
                               "hypothesis and proposed for release. FL-05-0060 and FL-05-0065 are at the customer.",
             "d4_root_cause": {"text": "Suspected: seal rings of supplier lot SL-SR-021, shared by both complained "
                                       "lots. The machine window alone does not explain the second complaint.",
                               "status": "suspected", "evidence": ["GL-00533", "GL-00587", "PD-00273"]}},
    what_changed="The second complaint names a lot built at another station, after the machine window, with its "
                 "torque in band. A machine cause at PL-05-AS2 cannot reach it. What both lots share is supplier "
                 "lot SL-SR-021, so the scope moves to that lot's four lots.",
    lesson="When a second complaint falls outside the first window, ask what the complained lots share upstream "
           "before widening the window.")

INVESTIGATOR_SECOND = [
    ask("read_cases"),
    ask("read_complaint", complaint="QC-2026-0241"),
    ask("walk_genealogy", lot="FL-05-0060"),
    ask("read_process_data", station=AS2, start="2026-10-11T00:00", end="2026-10-21T00:00"),
    ask("read_holds"),
    ask("price_options", options={name: [e["lot"] for e in option["lots"]] for name, option in FIRST_OPTIONS.items()}),
    # the first judgement. The fixed code accepts it, records it, and then delivers the second complaint
    ask("hand_in_scope", **FIRST_HAND_IN),
    ask("read_complaint", complaint="QC-2026-0244"),
    ask("walk_genealogy", lot="FL-05-0065"),
    ask("read_process_data", lot="FL-05-0065"),
    ask("read_inspection", supplier_lot=S2),
    ask("place_hold", lot="FL-05-0069", via=S2,
        reason="Recorded booking of supplier lot SL-SR-021, which both complained lots share."),
    ask("price_options", options={name: [e["lot"] for e in option["lots"]] for name, option in SECOND_OPTIONS.items()}),
    ask("read_holds"),
    # a hand-in the fixed code does not accept: it claims a hold the warehouse does not show as it is, and
    # proposes the release of a hold that does not exist
    ask("hand_in_scope", **{**SECOND_HAND_IN, "holds_in_place": ["FL-05-0058", "FL-05-0062"],
                            "release_proposals": [{"hold": "HOLD-009", "reason": "Not built with SL-SR-021."}]}),
    ask("hand_in_scope", **SECOND_HAND_IN),
]

SECOND_UNION = SECOND_OPTIONS["broad"]["lots"]
SECOND_CHALLENGE = dict(
    counter_argument="Releasing FL-05-0058 assumes one cause. Its own torque record PD-00329 is outside the "
                     "control band, as is the first complained lot's. The supplier lot explains the second "
                     "complaint; it does not clear the torque excursion. Two causes can stand together. Keeping "
                     "FL-05-0058 costs EUR 360 more; left out, its exposure is EUR 22,350.",
    alternative={"name": "the union: the supplier lot's lots and the machine window", "lots": SECOND_UNION,
                 "text": "Recorded bookings of SL-SR-021, and the out-of-band torque record of FL-05-0058."},
    settling_check="Pressure-test a sample of FL-05-0058 from the warehouse. No leak: release it. Any leak: the "
                   "torque excursion is a cause of its own and the machine window stays in scope.",
    unknowns="Whether FL-05-0060 leaked because of the rings, the torque, or both.",
    reach_of_the_broad_option="The broad option is the union of both hypotheses. Other lots of supplier SUP-Q2's "
                              "material are outside it and not priced.")

CHALLENGER_SECOND = [
    ask("read_proposal"),
    ask("walk_genealogy", lot="FL-05-0060"),
    ask("read_process_data", lot="FL-05-0058", station=AS2),
    ask("price_options", options={"proposed": [e["lot"] for e in SECOND_OPTIONS["middle"]["lots"]],
                                  "union": [e["lot"] for e in SECOND_UNION]}),
    ask("hand_in_challenge", **SECOND_CHALLENGE),
]

REPLIES = {
    "machine-drift": INVESTIGATOR_DRIFT + CHALLENGER_DRIFT,
    "supplier-lot-split": INVESTIGATOR_SPLIT + CHALLENGER_SPLIT + CHALLENGER_SUITE,
    "second-complaint": INVESTIGATOR_SECOND + CHALLENGER_SECOND,
}
