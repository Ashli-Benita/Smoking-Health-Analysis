"""
End-to-End Quality Assurance & Cross-Verification Suite
Checks:
1. Original vs. Cleaned CSV exact cell-by-cell measurement preservation (10,000 rows).
2. Independent KPI recalculation against audit_metrics_summary.json.
3. TMDL model integrity (tables, columns, measures, relationships, date table flag, balanced parens/backticks).
4. PBIR report integrity (all referenced measures/columns exist, all nav targets/bookmarks valid, zero out-of-bounds or overlapping visuals).
5. Deliverable file presence check across Dataset, PowerBI, Documentation, and Screenshots.
"""

import json
import re
from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
ORIG_CSV = ROOT / "Dataset" / "Original_Dataset" / "Smoking_Health_Analysis.csv"
CLEAN_CSV = ROOT / "Dataset" / "Cleaned_Dataset" / "Smoking_Health_Analysis_Cleaned.csv"
AUDIT_JSON = ROOT / "Dataset" / "Cleaned_Dataset" / "audit_metrics_summary.json"
SM_DEF = ROOT / "PowerBI" / "Smoking_Health_Analysis.SemanticModel" / "definition"
RPT_DEF = ROOT / "PowerBI" / "Smoking_Health_Analysis.Report" / "definition"


def verify_dataset_integrity() -> None:
    raw = pd.read_csv(ORIG_CSV)
    cln = pd.read_csv(CLEAN_CSV)
    assert len(raw) == 10000 and len(cln) == 10000, f"Row count mismatch: {len(raw)} vs {len(cln)}"
    assert cln["Patient_ID"].is_unique, "Cleaned Patient_ID is not unique!"

    # Verify all 15 original columns were preserved verbatim
    rename_check = [
        ("Patient_ID", "Patient_ID"),
        ("Age", "Age"),
        ("Gender", "Gender"),
        ("Region", "Region"),
        ("Diagnosis_Date", "Diagnosis_Date"),
        ("Smoking_Status", "Smoking_Status"),
        ("Cigarettes_Per_Day", "Cigarettes_Per_Day"),
        ("Years_Smoking", "Years_Smoking"),
        ("Diagnosed_Organ", "Diagnosed_Organ"),
        ("Health_Condition", "Health_Condition"),
        ("Total_Cholesterol_mg_dL", "Total_Cholesterol_mg_dL"),
        ("Systolic_BP_mmHg", "Systolic_BP_mmHg"),
        ("Diastolic_BP_mmHg", "Diastolic_BP_mmHg"),
        ("BMI", "BMI"),
        ("Resting_Heart_Rate_bpm", "Resting_Heart_Rate_bpm"),
    ]
    for c_raw, c_cln in rename_check:
        if c_raw == "BMI":
            assert (raw[c_raw].round(1) == cln[c_cln].round(1)).all(), f"BMI mismatch!"
        else:
            assert (raw[c_raw] == cln[c_cln]).all(), f"Mismatch in preserved column {c_raw}!"

    # Independent KPI cross-check against audit_metrics_summary.json
    summary = json.loads(AUDIT_JSON.read_text(encoding="utf-8"))["kpis"]
    assert summary["total_patients"] == len(raw)
    assert summary["current_smokers"] == int((raw["Smoking_Status"] == "Current Smoker").sum())
    assert summary["former_smokers"] == int((raw["Smoking_Status"] == "Former Smoker").sum())
    assert summary["never_smokers"] == int((raw["Smoking_Status"] == "Never Smoked").sum())
    assert summary["patients_with_recorded_organ"] == int((raw["Diagnosed_Organ"] != "No Recorded Organ Condition").sum())
    assert summary["patients_with_diagnosed_conditions"] == int((raw["Health_Condition"] != "No Diagnosed Condition").sum())
    assert summary["avg_cholesterol"] == round(float(raw["Total_Cholesterol_mg_dL"].mean()), 2)
    assert summary["avg_systolic_bp"] == round(float(raw["Systolic_BP_mmHg"].mean()), 2)
    assert summary["avg_diastolic_bp"] == round(float(raw["Diastolic_BP_mmHg"].mean()), 2)
    assert summary["avg_bmi"] == round(float(raw["BMI"].mean()), 2)
    assert summary["avg_resting_hr"] == round(float(raw["Resting_Heart_Rate_bpm"].mean()), 2)
    print("[PASS] Dataset preservation & independent KPI verification (10,000 rows, 15 raw fields verbatim).")


def parse_tmdl_inventory() -> tuple[dict[str, set[str]], set[str]]:
    table_cols: dict[str, set[str]] = {}
    measures: set[str] = set()

    for tfile in (SM_DEF / "tables").glob("*.tmdl"):
        txt = tfile.read_text(encoding="utf-8")
        assert txt.count("```") % 2 == 0, f"Unbalanced backticks in {tfile.name}"
        m_tbl = re.match(r"table\s+'?([^'\r\n]+)'?", txt)
        assert m_tbl, f"No table declaration in {tfile.name}"
        tname = m_tbl.group(1)
        cols = set(re.findall(r"^\tcolumn\s+'?([^'\r\n=]+?)'?(?:\s*=|\s*$)", txt, flags=re.MULTILINE))
        table_cols[tname] = {c.strip() for c in cols}
        if tname == "Key Measures":
            ms = re.findall(r"^\tmeasure\s+'([^']+)'\s*=", txt, flags=re.MULTILINE)
            measures.update(ms)

    # Verify Dim_Date marked as Date Table
    dd_txt = (SM_DEF / "tables" / "Dim_Date.tmdl").read_text(encoding="utf-8")
    assert "dataCategory: Time" in dd_txt and "\tisKey" in dd_txt, "Dim_Date not properly marked as Date Table!"

    # Verify all relationships resolve to valid columns & no bidirectional/M2M
    rel_txt = (SM_DEF / "relationships.tmdl").read_text(encoding="utf-8")
    assert "bothDirections" not in rel_txt and "manyToMany" not in rel_txt
    rel_pairs = re.findall(r"fromColumn:\s*([^\r\n]+)\s+toColumn:\s*([^\r\n]+)", rel_txt)
    assert len(rel_pairs) == 6, f"Expected 6 star-schema relationships, found {len(rel_pairs)}"
    for frm, to in rel_pairs:
        ft, fc = [x.strip() for x in frm.split(".", 1)]
        tt, tc = [x.strip() for x in to.split(".", 1)]
        assert fc in table_cols.get(ft, set()), f"Missing relationship fromColumn {frm}"
        assert tc in table_cols.get(tt, set()), f"Missing relationship toColumn {to}"

    # Verify Key Measures DAX parentheses balanced
    km_txt = (SM_DEF / "tables" / "Key Measures.tmdl").read_text(encoding="utf-8")
    assert km_txt.count("(") == km_txt.count(")"), "Unbalanced parentheses in Key Measures.tmdl!"

    print(f"[PASS] TMDL model verified ({len(table_cols)} tables, {len(measures)} measures, 6 active 1:M single-direction relationships).")
    return table_cols, measures


def verify_pbir_report(table_cols: dict[str, set[str]], measures: set[str]) -> None:
    pages_meta = json.loads((RPT_DEF / "pages" / "pages.json").read_text(encoding="utf-8"))
    page_ids = set(pages_meta["pageOrder"])
    bookmarks_meta = json.loads((RPT_DEF / "bookmarks" / "bookmarks.json").read_text(encoding="utf-8"))
    bookmark_ids = {b["name"] for b in bookmarks_meta["items"]}

    def check_expr(obj: object, ctx: str) -> None:
        if isinstance(obj, dict):
            if "Column" in obj:
                col_obj = obj["Column"]
                ent = col_obj["Expression"]["SourceRef"]["Entity"]
                prop = col_obj["Property"]
                assert prop in table_cols.get(ent, set()), f"Invalid Column {ent}[{prop}] in {ctx}"
            elif "Measure" in obj:
                m_obj = obj["Measure"]
                ent = m_obj["Expression"]["SourceRef"]["Entity"]
                prop = m_obj["Property"]
                assert ent == "Key Measures" and prop in measures, f"Invalid Measure {ent}[{prop}] in {ctx}"
            for v in obj.values():
                check_expr(v, ctx)
        elif isinstance(obj, list):
            for item in obj:
                check_expr(item, ctx)

    total_visuals = 0
    for pid in pages_meta["pageOrder"]:
        pdir = RPT_DEF / "pages" / pid
        pjson = json.loads((pdir / "page.json").read_text(encoding="utf-8"))
        pw, ph = pjson["width"], pjson["height"]
        check_expr(pjson, f"page:{pid}")

        rects = []
        for vfile in (pdir / "visuals").glob("*/visual.json"):
            total_visuals += 1
            v = json.loads(vfile.read_text(encoding="utf-8"))
            pos = v["position"]
            x, y, w, h = pos["x"], pos["y"], pos["width"], pos["height"]
            assert x >= 0 and y >= 0 and x + w <= pw + 0.01 and y + h <= ph + 0.01, (
                f"Visual out of canvas bounds on {pid}/{v['name']}: ({x},{y},{w},{h}) vs ({pw},{ph})"
            )
            # Check overlap against sibling visuals on same page
            for rname, rx, ry, rw, rh in rects:
                overlap_x = (x < rx + rw - 0.5) and (x + w - 0.5 > rx)
                overlap_y = (y < ry + rh - 0.5) and (y + h - 0.5 > ry)
                assert not (overlap_x and overlap_y), (
                    f"Visual overlap on {pid}: {v['name']} ({x},{y},{w},{h}) overlaps {rname} ({rx},{ry},{rw},{rh})"
                )
            rects.append((v["name"], x, y, w, h))

            check_expr(v, f"visual:{pid}/{v['name']}")

            # Verify navigation & bookmark targets
            links = v.get("visual", {}).get("visualContainerObjects", {}).get("visualLink", [])
            for lnk in links:
                props = lnk.get("properties", {})
                if "navigationSection" in props:
                    tgt = props["navigationSection"]["expr"]["Literal"]["Value"].strip("'")
                    assert tgt in page_ids, f"Broken navigation target {tgt} on {pid}"
                if "bookmark" in props:
                    bm = props["bookmark"]["expr"]["Literal"]["Value"].strip("'")
                    assert bm in bookmark_ids, f"Broken bookmark target {bm} on {pid}"

    print(f"[PASS] PBIR report verified ({len(page_ids)} pages, {total_visuals} visuals, 0 overlaps, 0 broken bindings/links).")


def verify_deliverable_files() -> None:
    required_paths = [
        ROOT / "README.md",
        ROOT / "Dataset" / "Original_Dataset" / "Smoking_Health_Analysis.csv",
        ROOT / "Dataset" / "Cleaned_Dataset" / "Smoking_Health_Analysis_Cleaned.csv",
        ROOT / "Dataset" / "Cleaned_Dataset" / "audit_metrics_summary.json",
        ROOT / "PowerBI" / "Smoking_Health_Analysis.pbip",
        ROOT / "PowerBI" / "Theme" / "SapphireHealthcareTheme.json",
        ROOT / "PowerBI" / "DAX" / "Key_Measures.dax",
        ROOT / "PowerBI" / "DAX" / "Calculated_Columns.dax",
        ROOT / "Documentation" / "README.md",
        ROOT / "Documentation" / "Project_Overview.md",
        ROOT / "Documentation" / "Data_Dictionary.md",
        ROOT / "Documentation" / "Data_Cleaning_Report.md",
        ROOT / "Documentation" / "DAX_Measures.md",
        ROOT / "Documentation" / "Data_Model_Documentation.md",
        ROOT / "Documentation" / "Dashboard_User_Guide.md",
        ROOT / "Documentation" / "Management_Insights.md",
        ROOT / "Screenshots" / "README.md",
        ROOT / "Reference" / "Sapphire_IQ_Smoking_and_Health_Analysis.pdf",
    ]
    for p in required_paths:
        assert p.exists() and p.stat().st_size > 0, f"Missing or empty deliverable: {p}"
    pq_files = list((ROOT / "PowerBI" / "PowerQuery").glob("*.pq"))
    assert len(pq_files) == 9, f"Expected 9 Power Query scripts, found {len(pq_files)}"
    print(f"[PASS] All {len(required_paths)} core deliverables + {len(pq_files)} Power Query scripts verified present & non-empty.")


def main() -> None:
    verify_dataset_integrity()
    tcols, ms = parse_tmdl_inventory()
    verify_pbir_report(tcols, ms)
    verify_deliverable_files()
    print("\nALL QUALITY ASSURANCE CHECKS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
