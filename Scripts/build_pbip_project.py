"""
Generates the complete Microsoft Power BI Project (.pbip) assets:
- Smoking_Health_Analysis.pbip
- Smoking_Health_Analysis.SemanticModel (TMDL format v4.2 / compatibility 1567)
- Smoking_Health_Analysis.Report (PBIR format v4.0 / definition v2.0.0)
And validates all generated JSON artifacts against Microsoft's official schemas.
"""

import json
import shutil
import uuid
from pathlib import Path
import jsonschema


ROOT = Path(__file__).resolve().parent.parent
PBI_DIR = ROOT / "PowerBI"
SM_DIR = PBI_DIR / "Smoking_Health_Analysis.SemanticModel"
RPT_DIR = PBI_DIR / "Smoking_Health_Analysis.Report"
THEME_SRC = PBI_DIR / "Theme" / "SapphireHealthcareTheme.json"
PQ_DIR = PBI_DIR / "PowerQuery"
SCHEMA_CACHE = Path(r"C:\Users\KING\.gemini\antigravity\brain\e386283c-813a-4dae-bcef-5f5a60d48713\scratch\ms_schemas.json")
VC_SCHEMA = Path(r"C:\Users\KING\.gemini\antigravity\brain\e386283c-813a-4dae-bcef-5f5a60d48713\scratch\vc_schema.json")


def det_uuid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"sapphire-smoking-health::{seed}"))


def det_id(seed: str) -> str:
    return uuid.uuid5(uuid.NAMESPACE_DNS, f"sapphire-pbir::{seed}").hex[:20]


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8", newline="\n")


def read_pq_body(filename: str) -> str:
    lines = (PQ_DIR / filename).read_text(encoding="utf-8").splitlines()
    # Strip leading // comment header lines for clean M partition block
    idx = 0
    while idx < len(lines) and (lines[idx].strip().startswith("//") or lines[idx].strip() == ""):
        idx += 1
    return "\n".join(lines[idx:]).strip()


def wrap_tmdl_expr(expr: str, indent_tabs: int = 3) -> str:
    """Wrap multi-line DAX/M expressions in TMDL triple backticks for verbatim roundtrip fidelity."""
    prefix = "\t" * indent_tabs
    body_lines = [f"{prefix}{line}" if line.strip() else "" for line in expr.strip().splitlines()]
    return "```\n" + "\n".join(body_lines) + f"\n{prefix}```"


def col_ref(entity: str, prop: str) -> dict:
    return {
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }


def meas_ref(prop: str, entity: str = "Key Measures") -> dict:
    return {
        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }


def lit(val: str) -> dict:
    return {"expr": {"Literal": {"Value": val}}}


def solid_color(hex_code: str) -> dict:
    return {"solid": {"color": lit(f"'{hex_code}'")}}


def make_visual_base(
    vid: str,
    x: float,
    y: float,
    w: float,
    h: float,
    z: int,
    tab: int,
    vtype: str,
    title: str | None = None,
    query_state: dict | None = None,
    objects: dict | None = None,
    container_objects: dict | None = None,
    sort_def: dict | None = None,
    is_hidden: bool = False,
) -> dict:
    vco = dict(container_objects or {})
    if title is not None:
        vco.setdefault("title", [{"properties": {"show": lit("true"), "text": lit(f"'{title}'"), "fontColor": solid_color("#101B35"), "fontSize": lit("11D"), "bold": lit("true")}}])
    else:
        vco.setdefault("title", [{"properties": {"show": lit("false")}}])

    visual_obj: dict = {"visualType": vtype}
    if query_state is not None:
        q: dict = {"queryState": query_state}
        if sort_def is not None:
            q["sortDefinition"] = sort_def
        visual_obj["query"] = q
    if objects:
        visual_obj["objects"] = objects
    if vco:
        visual_obj["visualContainerObjects"] = vco

    out = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json",
        "name": vid,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab},
        "visual": visual_obj,
    }
    if is_hidden:
        out["isHidden"] = True
    return out


def make_textbox(vid: str, x: float, y: float, w: float, h: float, z: int, text: str, bg: str = "#FFFFFF", fg: str = "#101B35", size: str = "10pt", bold: bool = False, border: bool = True) -> dict:
    run: dict = {"value": text, "textStyle": {"color": fg, "fontSize": size, "fontFamily": "Segoe UI Semibold" if bold else "Segoe UI"}}
    if bold:
        run["textStyle"]["fontWeight"] = "bold"
    vco = {
        "background": [{"properties": {"show": lit("true"), "color": solid_color(bg), "transparency": lit("0D")}}],
        "border": [{"properties": {"show": lit("true" if border else "false"), "color": solid_color("#E2E8F0"), "radius": lit("8D")}}],
    }
    objs = {"general": [{"properties": {"paragraphs": [{"textRuns": [run]}]}}]}
    return make_visual_base(vid, x, y, w, h, z, z, "textbox", title=None, objects=objs, container_objects=vco)


def make_card(vid: str, x: float, y: float, w: float, h: float, z: int, measure_name: str, label: str, accent_fg: str = "#101B35", font_size: str = "20D", show_cat_label: bool = True) -> dict:
    qs = {"Values": {"projections": [{**meas_ref(measure_name), "displayName": label}]}}
    objs = {
        "labels": [{"properties": {"color": solid_color(accent_fg), "fontSize": lit(font_size), "labelDisplayUnits": lit("1D")}}],
        "categoryLabels": [{"properties": {"show": lit("true" if show_cat_label else "false"), "color": solid_color("#475569"), "fontSize": lit("9D")}}],
    }
    vco = {
        "background": [{"properties": {"show": lit("true"), "color": solid_color("#FFFFFF")}}],
        "border": [{"properties": {"show": lit("true"), "color": solid_color("#E2E8F0"), "radius": lit("10D")}}],
    }
    return make_visual_base(vid, x, y, w, h, z, z, "card", title=None, query_state=qs, objects=objs, container_objects=vco)


def make_slicer(vid: str, x: float, y: float, w: float, h: float, z: int, entity: str, prop: str, header_text: str, mode: str = "Dropdown") -> dict:
    qs = {"Values": {"projections": [{**col_ref(entity, prop), "active": True}]}}
    objs = {
        "data": [{"properties": {"mode": lit(f"'{mode}'")}}],
        "header": [{"properties": {"show": lit("true"), "text": lit(f"'{header_text}'"), "fontColor": solid_color("#101B35"), "textSize": lit("9D")}}],
    }
    vco = {
        "background": [{"properties": {"show": lit("true"), "color": solid_color("#FFFFFF")}}],
        "border": [{"properties": {"show": lit("true"), "color": solid_color("#CBD5E1"), "radius": lit("8D")}}],
    }
    return make_visual_base(vid, x, y, w, h, z, z, "slicer", title=None, query_state=qs, objects=objs, container_objects=vco)


def make_nav_button(vid: str, x: float, y: float, w: float, h: float, z: int, label: str, target_page: str | None = None, bookmark_name: str | None = None, link_type: str = "PageNavigation", active: bool = False) -> dict:
    bg = "#2563EB" if active else "#FFFFFF"
    fg = "#FFFFFF" if active else "#101B35"
    border_c = "#2563EB" if active else "#CBD5E1"
    if link_type == "Bookmark" and bookmark_name:
        bg, fg, border_c = "#0D9488", "#FFFFFF", "#0D9488"
        link_props = {"show": lit("true"), "type": lit("'Bookmark'"), "bookmark": lit(f"'{bookmark_name}'")}
    elif link_type == "Back":
        bg, fg, border_c = "#101B35", "#FFFFFF", "#101B35"
        link_props = {"show": lit("true"), "type": lit("'Back'")}
    else:
        link_props = {"show": lit("true"), "type": lit("'PageNavigation'"), "navigationSection": lit(f"'{target_page}'")}

    objs = {
        "icon": [{"properties": {"show": lit("false")}}],
        "text": [
            {"properties": {"show": lit("true")}},
            {"selector": {"id": "default"}, "properties": {"text": lit(f"'{label}'"), "fontColor": solid_color(fg), "fontSize": lit("9.5D"), "bold": lit("true" if active else "false")}},
        ],
        "fill": [
            {"properties": {"show": lit("true")}},
            {"selector": {"id": "default"}, "properties": {"fillColor": solid_color(bg), "transparency": lit("0D")}},
        ],
        "outline": [
            {"properties": {"show": lit("true")}},
            {"selector": {"id": "default"}, "properties": {"lineColor": solid_color(border_c), "roundEdge": lit("8D")}},
        ],
    }
    vco = {
        "background": [{"properties": {"show": lit("false")}}],
        "border": [{"properties": {"show": lit("false")}}],
        "visualLink": [{"properties": link_props}],
    }
    return make_visual_base(vid, x, y, w, h, z, z, "actionButton", title=None, objects=objs, container_objects=vco)


def make_chart(vid: str, x: float, y: float, w: float, h: float, z: int, vtype: str, title: str, cat: tuple[str, str] | None = None, y_measures: list[str] | None = None, series: tuple[str, str] | None = None, x_col: tuple[str, str] | None = None, y_col: tuple[str, str] | None = None, details: tuple[str, str] | None = None, tooltip_page: str | None = "TooltipCohortSummary") -> dict:
    qs: dict = {}
    if vtype == "scatterChart":
        if details:
            qs["Details"] = {"projections": [{**col_ref(*details), "active": True}]}
        if x_col:
            qs["X"] = {"projections": [col_ref(*x_col)]}
        if y_col:
            qs["Y"] = {"projections": [col_ref(*y_col)]}
        if series:
            qs["Series"] = {"projections": [col_ref(*series)]}
    else:
        if cat:
            qs["Category"] = {"projections": [{**col_ref(*cat), "active": True}]}
        if series:
            qs["Series"] = {"projections": [col_ref(*series)]}
        if y_measures:
            qs["Y"] = {"projections": [meas_ref(m) for m in y_measures]}

    vco = {}
    if tooltip_page:
        vco["visualTooltip"] = [{"properties": {"show": lit("true"), "type": lit("'ReportPage'"), "section": lit(f"'{tooltip_page}'")}}]
    return make_visual_base(vid, x, y, w, h, z, z, vtype, title=title, query_state=qs, container_objects=vco)


def build_semantic_model() -> None:
    defn = SM_DIR / "definition"
    write_json(
        SM_DIR / "definition.pbism",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
            "version": "4.2",
            "settings": {},
        },
    )
    write_text(
        defn / "database.tmdl",
        "database\n\tcompatibilityLevel: 1567\n",
    )
    write_text(
        defn / "cultures" / "en-US.tmdl",
        "cultureInfo en-US\n",
    )
    write_text(
        defn / "expressions.tmdl",
        f"""expression pCleanedDatasetPath = "c:\\\\Users\\\\KING\\\\OneDrive\\\\Desktop\\\\smoking health\\\\Smoking-Health-Analysis\\\\Dataset\\\\Cleaned_Dataset\\\\Smoking_Health_Analysis_Cleaned.csv" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]
\tlineageTag: {det_uuid("param-pCleanedDatasetPath")}
\tannotation PBI_NavigationStepName = Navigation
\tannotation PBI_ResultType = Text
""",
    )
    write_text(
        defn / "model.tmdl",
        """model Model
\tculture: en-US
\tdefaultPowerBIDataSourceVersion: powerBI_V3
\tsourceQueryCulture: en-US
\tdataAccessOptions
\t\tlegacyRedirects
\t\treturnErrorValuesAsNull

\tannotation PBI_QueryOrder = ["pCleanedDatasetPath","Fact_PatientHealth","Dim_Date","Dim_Gender","Dim_Region","Dim_Smoking_Status","Dim_Organ","Dim_Age_Group","Key Measures"]

ref table 'Key Measures'
ref table Fact_PatientHealth
ref table Dim_Date
ref table Dim_Gender
ref table Dim_Region
ref table Dim_Smoking_Status
ref table Dim_Organ
ref table Dim_Age_Group

ref culture en-US
""",
    )

    rels = [
        ("rel-date", "Fact_PatientHealth.Diagnosis_Date", "Dim_Date.Date"),
        ("rel-gender", "Fact_PatientHealth.Gender", "Dim_Gender.Gender"),
        ("rel-region", "Fact_PatientHealth.Region", "Dim_Region.Region"),
        ("rel-smoking", "Fact_PatientHealth.Smoking_Status", "Dim_Smoking_Status.Smoking_Status"),
        ("rel-organ", "Fact_PatientHealth.Diagnosed_Organ", "Dim_Organ.Diagnosed_Organ"),
        ("rel-agegrp", "Fact_PatientHealth.Age_Group", "Dim_Age_Group.Age_Group"),
    ]
    rel_txt = ""
    for seed, frm, to in rels:
        rel_txt += f"relationship {det_uuid(seed)}\n\tfromColumn: {frm}\n\ttoColumn: {to}\n\n"
    write_text(defn / "relationships.tmdl", rel_txt)

    # Measures table
    measures_spec = [
        ("Total Patients", "DISTINCTCOUNT('Fact_PatientHealth'[Patient_ID])", "#,##0", "01. Core Patient KPIs"),
        ("Current Smokers", "CALCULATE([Total Patients], 'Dim_Smoking_Status'[Smoking_Status] = \"Current Smoker\")", "#,##0", "01. Core Patient KPIs"),
        ("Former Smokers", "CALCULATE([Total Patients], 'Dim_Smoking_Status'[Smoking_Status] = \"Former Smoker\")", "#,##0", "01. Core Patient KPIs"),
        ("Never Smokers", "CALCULATE([Total Patients], 'Dim_Smoking_Status'[Smoking_Status] = \"Never Smoked\")", "#,##0", "01. Core Patient KPIs"),
        ("Smoking Rate", "DIVIDE([Current Smokers], [Total Patients], 0)", "0.00%", "01. Core Patient KPIs"),
        ("Former Smoker Rate", "DIVIDE([Former Smokers], [Total Patients], 0)", "0.00%", "01. Core Patient KPIs"),
        ("Never Smoker Rate", "DIVIDE([Never Smokers], [Total Patients], 0)", "0.00%", "01. Core Patient KPIs"),
        ("Average Age", "AVERAGE('Fact_PatientHealth'[Age])", "0.0", "02. Demographics & Smoking Behaviour"),
        ("Average Cigarettes Per Day", "AVERAGE('Fact_PatientHealth'[Cigarettes_Per_Day])", "0.00", "02. Demographics & Smoking Behaviour"),
        ("Average Cigarettes Per Day (Current Smokers)", "CALCULATE(AVERAGE('Fact_PatientHealth'[Cigarettes_Per_Day]), 'Dim_Smoking_Status'[Smoking_Status] = \"Current Smoker\")", "0.00", "02. Demographics & Smoking Behaviour"),
        ("Highest Cigarettes Per Day", "MAX('Fact_PatientHealth'[Cigarettes_Per_Day])", "#,##0", "02. Demographics & Smoking Behaviour"),
        ("Average Smoking Years", "AVERAGE('Fact_PatientHealth'[Years_Smoking])", "0.00", "02. Demographics & Smoking Behaviour"),
        ("Average Smoking Years (Ever Smokers)", "CALCULATE(AVERAGE('Fact_PatientHealth'[Years_Smoking]), 'Dim_Smoking_Status'[Smoking_Status] IN {\"Current Smoker\", \"Former Smoker\"})", "0.00", "02. Demographics & Smoking Behaviour"),
        ("Average Cholesterol", "AVERAGE('Fact_PatientHealth'[Cholesterol])", "0.0", "03. Clinical & Vital Indicators"),
        ("Maximum Cholesterol", "MAX('Fact_PatientHealth'[Cholesterol])", "#,##0", "03. Clinical & Vital Indicators"),
        ("Minimum Cholesterol", "MIN('Fact_PatientHealth'[Cholesterol])", "#,##0", "03. Clinical & Vital Indicators"),
        ("Average Systolic BP", "AVERAGE('Fact_PatientHealth'[Systolic_BP])", "0.0", "03. Clinical & Vital Indicators"),
        ("Average Diastolic BP", "AVERAGE('Fact_PatientHealth'[Diastolic_BP])", "0.0", "03. Clinical & Vital Indicators"),
        ("Average BMI", "AVERAGE('Fact_PatientHealth'[BMI])", "0.00", "03. Clinical & Vital Indicators"),
        ("Average Resting Heart Rate", "AVERAGE('Fact_PatientHealth'[Resting_Heart_Rate])", "0.0", "03. Clinical & Vital Indicators"),
        ("Patients With Diagnosed Conditions", "CALCULATE([Total Patients], 'Fact_PatientHealth'[Health_Condition] <> \"No Diagnosed Condition\")", "#,##0", "04. Organ & Health Conditions"),
        ("Patients Without Diagnosed Conditions", "CALCULATE([Total Patients], 'Fact_PatientHealth'[Health_Condition] = \"No Diagnosed Condition\")", "#,##0", "04. Organ & Health Conditions"),
        ("Health Condition Percentage", "DIVIDE([Patients With Diagnosed Conditions], [Total Patients], 0)", "0.00%", "04. Organ & Health Conditions"),
        ("Patients With Recorded Organ", "CALCULATE([Total Patients], 'Dim_Organ'[Diagnosed_Organ] <> \"No Recorded Organ Condition\")", "#,##0", "04. Organ & Health Conditions"),
        ("Organ-wise Patient Count", "IF(ISINSCOPE('Dim_Organ'[Diagnosed_Organ]), [Total Patients], [Patients With Recorded Organ])", "#,##0", "04. Organ & Health Conditions"),
        ("Regional Patient Count", "CALCULATE([Total Patients], KEEPFILTERS(VALUES('Dim_Region'[Region])))", "#,##0", "05. Regional Analytics"),
        ("Regional Share Percentage", "DIVIDE([Total Patients], CALCULATE([Total Patients], ALLSELECTED('Dim_Region'[Region])), 0)", "0.00%", "05. Regional Analytics"),
        ("Current Smoker Percentage by Region", "DIVIDE(CALCULATE([Current Smokers], KEEPFILTERS(VALUES('Dim_Region'[Region]))), CALCULATE([Total Patients], KEEPFILTERS(VALUES('Dim_Region'[Region]))), 0)", "0.00%", "05. Regional Analytics"),
        ("Flagged BP Records Count", "CALCULATE([Total Patients], 'Fact_PatientHealth'[BP_Consistency_Flag] <> \"Valid (Systolic > Diastolic)\")", "#,##0", "06. Data Quality & Formatting"),
        ("Cholesterol Alert Color", "VAR _Avg = [Average Cholesterol]\nRETURN\nSWITCH(TRUE(), ISBLANK(_Avg), \"#64748B\", _Avg >= 240, \"#DC2626\", _Avg >= 200, \"#F59E0B\", \"#0D9488\")", None, "06. Data Quality & Formatting"),
        ("Systolic BP Alert Color", "VAR _Avg = [Average Systolic BP]\nRETURN\nSWITCH(TRUE(), ISBLANK(_Avg), \"#64748B\", _Avg >= 130, \"#DC2626\", _Avg >= 120, \"#F59E0B\", \"#0D9488\")", None, "06. Data Quality & Formatting"),
        ("BMI Alert Color", "VAR _Avg = [Average BMI]\nRETURN\nSWITCH(TRUE(), ISBLANK(_Avg), \"#64748B\", _Avg >= 30, \"#DC2626\", _Avg >= 25, \"#F59E0B\", _Avg >= 18.5, \"#0D9488\", \"#2563EB\")", None, "06. Data Quality & Formatting"),
        ("Dynamic Filter Indicator", "VAR _Reg = IF(ISFILTERED('Dim_Region'[Region]), CONCATENATEX(VALUES('Dim_Region'[Region]), 'Dim_Region'[Region], \", \"), \"All Regions\")\nVAR _Gen = IF(ISFILTERED('Dim_Gender'[Gender]), CONCATENATEX(VALUES('Dim_Gender'[Gender]), 'Dim_Gender'[Gender], \", \"), \"All Genders\")\nVAR _Age = IF(ISFILTERED('Dim_Age_Group'[Age_Group]), CONCATENATEX(VALUES('Dim_Age_Group'[Age_Group]), 'Dim_Age_Group'[Age_Group], \", \"), \"All Ages\")\nVAR _Smk = IF(ISFILTERED('Dim_Smoking_Status'[Smoking_Status]), CONCATENATEX(VALUES('Dim_Smoking_Status'[Smoking_Status]), 'Dim_Smoking_Status'[Smoking_Status], \", \"), \"All Smoking\")\nRETURN\n\"Scope: \" & _Reg & \" | \" & _Gen & \" | \" & _Age & \" | \" & _Smk", None, "07. Dynamic Insights & UX"),
        ("Dynamic Title - Smoking Overview", "\"Patient Health & Smoking Overview (\" & FORMAT([Total Patients], \"#,##0\") & \" Patients)\"", None, "07. Dynamic Insights & UX"),
        ("Executive Insight - Cholesterol Comparison", "VAR _Summary = ADDCOLUMNS(VALUES('Dim_Smoking_Status'[Smoking_Status]), \"@AvgChol\", [Average Cholesterol])\nVAR _TopRow = TOPN(1, _Summary, [@AvgChol], DESC)\nVAR _TopGroup = MAXX(_TopRow, 'Dim_Smoking_Status'[Smoking_Status])\nVAR _TopVal = MAXX(_TopRow, [@AvgChol])\nRETURN\nIF(ISBLANK(_TopGroup), \"No matching records.\", \"Highest cholesterol: \" & _TopGroup & \" (\" & FORMAT(_TopVal, \"0.0\") & \" mg/dL, assoc.)\")", None, "07. Dynamic Insights & UX"),
        ("Executive Insight - Regional Smoking Rate", "VAR _Summary = ADDCOLUMNS(VALUES('Dim_Region'[Region]), \"@SmkRate\", [Current Smoker Percentage by Region])\nVAR _TopRow = TOPN(1, _Summary, [@SmkRate], DESC)\nVAR _TopRegion = MAXX(_TopRow, 'Dim_Region'[Region])\nVAR _TopRate = MAXX(_TopRow, [@SmkRate])\nRETURN\nIF(ISBLANK(_TopRegion), \"No regional data.\", \"Highest observed smoking rate: \" & _TopRegion & \" (\" & FORMAT(_TopRate, \"0.0%\") & \").\")", None, "07. Dynamic Insights & UX"),
        ("Executive Insight - Organ & Condition Summary", "VAR _OrganSummary = ADDCOLUMNS(FILTER(VALUES('Dim_Organ'[Diagnosed_Organ]), 'Dim_Organ'[Diagnosed_Organ] <> \"No Recorded Organ Condition\"), \"@Cnt\", [Total Patients])\nVAR _TopOrganRow = TOPN(1, _OrganSummary, [@Cnt], DESC)\nVAR _TopOrgan = MAXX(_TopOrganRow, 'Dim_Organ'[Diagnosed_Organ])\nVAR _TopOrganCnt = MAXX(_TopOrganRow, [@Cnt])\nVAR _CondSummary = ADDCOLUMNS(FILTER(VALUES('Fact_PatientHealth'[Health_Condition]), 'Fact_PatientHealth'[Health_Condition] <> \"No Diagnosed Condition\"), \"@Cnt\", [Total Patients])\nVAR _TopCondRow = TOPN(1, _CondSummary, [@Cnt], DESC)\nVAR _TopCond = MAXX(_TopCondRow, 'Fact_PatientHealth'[Health_Condition])\nVAR _TopCondCnt = MAXX(_TopCondRow, [@Cnt])\nRETURN\n\"Top organ: \" & COALESCE(_TopOrgan, \"None\") & \" (\" & FORMAT(COALESCE(_TopOrganCnt, 0), \"#,##0\") & \"); Top condition: \" & COALESCE(_TopCond, \"None\") & \" (\" & FORMAT(COALESCE(_TopCondCnt, 0), \"#,##0\") & \").\"", None, "07. Dynamic Insights & UX"),
        ("Executive Insight - BP & Age Summary", "VAR _SBP_Curr = CALCULATE([Average Systolic BP], 'Dim_Smoking_Status'[Smoking_Status] = \"Current Smoker\")\nVAR _SBP_Nev = CALCULATE([Average Systolic BP], 'Dim_Smoking_Status'[Smoking_Status] = \"Never Smoked\")\nRETURN\n\"Systolic BP: Current \" & FORMAT(COALESCE(_SBP_Curr, 0), \"0.0\") & \" vs. Never \" & FORMAT(COALESCE(_SBP_Nev, 0), \"0.0\") & \" mmHg.\"", None, "07. Dynamic Insights & UX"),
        ("Selected Patient Profile Card", "IF(HASONEVALUE('Fact_PatientHealth'[Patient_ID]), \"Patient \" & SELECTEDVALUE('Fact_PatientHealth'[Patient_ID]) & \" | Age \" & SELECTEDVALUE('Fact_PatientHealth'[Age]) & \" (\" & SELECTEDVALUE('Fact_PatientHealth'[Gender]) & \", \" & SELECTEDVALUE('Fact_PatientHealth'[Region]) & \") | \" & SELECTEDVALUE('Fact_PatientHealth'[Smoking_Status]) & \" | \" & SELECTEDVALUE('Fact_PatientHealth'[Diagnosed_Organ]) & \" - \" & SELECTEDVALUE('Fact_PatientHealth'[Health_Condition]), \"Select a single Patient_ID or drill through to inspect an individual profile.\")", None, "07. Dynamic Insights & UX"),
    ]

    km_tmdl = f"table 'Key Measures'\n\tlineageTag: {det_uuid('table-KeyMeasures')}\n\n"
    for mname, mexpr, mfmt, mfolder in measures_spec:
        km_tmdl += f"\tmeasure '{mname}' = {wrap_tmdl_expr(mexpr, 3)}\n"
        if mfmt:
            km_tmdl += f"\t\tformatString: {mfmt}\n"
        km_tmdl += f"\t\tdisplayFolder: {mfolder}\n"
        km_tmdl += f"\t\tlineageTag: {det_uuid('measure-' + mname)}\n\n"
    km_tmdl += f"""\tcolumn MeasuresPlaceholder
\t\tdataType: string
\t\tisHidden
\t\tlineageTag: {det_uuid('col-MeasuresPlaceholder')}
\t\tsummarizeBy: none
\t\tsourceColumn: MeasuresPlaceholder

\tpartition 'Key Measures' = m
\t\tmode: import
\t\tsource = {wrap_tmdl_expr('let\n    Source = Table.FromRows({{""}}, type table [MeasuresPlaceholder = text])\nin\n    Source', 4)}
"""
    write_text(defn / "tables" / "Key Measures.tmdl", km_tmdl)

    # Fact_PatientHealth.tmdl
    fact_cols = [
        ("Patient_ID", "string", "none", None, True),
        ("Age", "int64", "none", "0", False),
        ("Gender", "string", "none", None, False),
        ("Region", "string", "none", None, False),
        ("Diagnosis_Date", "dateTime", "none", "yyyy-mm-dd", False),
        ("Smoking_Status", "string", "none", None, False),
        ("Cigarettes_Per_Day", "int64", "none", "#,##0", False),
        ("Years_Smoking", "int64", "none", "#,##0", False),
        ("Diagnosed_Organ", "string", "none", None, False),
        ("Health_Condition", "string", "none", None, False),
        ("Cholesterol", "int64", "none", "#,##0", False),
        ("Systolic_BP", "int64", "none", "#,##0", False),
        ("Diastolic_BP", "int64", "none", "#,##0", False),
        ("BMI", "double", "none", "0.0", False),
        ("Resting_Heart_Rate", "int64", "none", "#,##0", False),
        ("Age_Group", "string", "none", None, False),
        ("Estimated_Current_Pack_Years", "double", "none", "0.00", False),
        ("Cigarettes_Bucket", "string", "none", None, False),
        ("Cigarettes_Bucket_Sort", "int64", "none", "0", False),
        ("Years_Smoking_Bucket", "string", "none", None, False),
        ("Years_Smoking_Bucket_Sort", "int64", "none", "0", False),
        ("BMI_Category", "string", "none", None, False),
        ("BMI_Category_Sort", "int64", "none", "0", False),
        ("Cholesterol_Band", "string", "none", None, False),
        ("Cholesterol_Band_Sort", "int64", "none", "0", False),
        ("Has_Recorded_Organ", "boolean", "none", None, False),
        ("Has_Diagnosed_Condition", "boolean", "none", None, False),
        ("BP_Consistency_Flag", "string", "none", None, False),
        ("Age_Initiation_Gap", "int64", "none", "0", False),
        ("Vital_IQR_Outlier_Count", "int64", "none", "0", False),
        ("Vital_IQR_Outlier_Fields", "string", "none", None, False),
        ("Data_Quality_Status", "string", "none", None, False),
    ]
    sort_map = {
        "Cigarettes_Bucket": "Cigarettes_Bucket_Sort",
        "Years_Smoking_Bucket": "Years_Smoking_Bucket_Sort",
        "BMI_Category": "BMI_Category_Sort",
        "Cholesterol_Band": "Cholesterol_Band_Sort",
    }
    hidden_sort_cols = {"Cigarettes_Bucket_Sort", "Years_Smoking_Bucket_Sort", "BMI_Category_Sort", "Cholesterol_Band_Sort"}
    fact_tmdl = f"table Fact_PatientHealth\n\tlineageTag: {det_uuid('table-Fact_PatientHealth')}\n\n"
    for cname, dtype, sby, fmt, is_key in fact_cols:
        fact_tmdl += f"\tcolumn {cname}\n\t\tdataType: {dtype}\n"
        if is_key:
            fact_tmdl += "\t\tisKey\n"
        if cname in hidden_sort_cols:
            fact_tmdl += "\t\tisHidden\n"
        if fmt:
            fact_tmdl += f"\t\tformatString: {fmt}\n"
        if cname in sort_map:
            fact_tmdl += f"\t\tsortByColumn: {sort_map[cname]}\n"
        fact_tmdl += f"\t\tlineageTag: {det_uuid('factcol-' + cname)}\n\t\tsummarizeBy: {sby}\n\t\tsourceColumn: {cname}\n\n"

    # DAX Calculated Columns on Fact_PatientHealth (Sapphire IQ Objective 2 & 4.2)
    calc_cols = [
        ("Age_Group_Broad", "string", "Age_Group_Broad_Sort", False, "SWITCH(TRUE(), 'Fact_PatientHealth'[Age] <= 29, \"18-29\", 'Fact_PatientHealth'[Age] <= 44, \"30-44\", 'Fact_PatientHealth'[Age] <= 59, \"45-59\", \"60+\")"),
        ("Age_Group_Broad_Sort", "int64", None, True, "SWITCH(TRUE(), 'Fact_PatientHealth'[Age] <= 29, 1, 'Fact_PatientHealth'[Age] <= 44, 2, 'Fact_PatientHealth'[Age] <= 59, 3, 4)"),
        ("BP_Risk_Category", "string", "BP_Risk_Sort", False, "SWITCH(TRUE(), 'Fact_PatientHealth'[Systolic_BP] < 120 && 'Fact_PatientHealth'[Diastolic_BP] < 80, \"Lower Range\", 'Fact_PatientHealth'[Systolic_BP] <= 129 && 'Fact_PatientHealth'[Diastolic_BP] < 80, \"Elevated\", \"High\")"),
        ("BP_Risk_Sort", "int64", None, True, "SWITCH(TRUE(), 'Fact_PatientHealth'[Systolic_BP] < 120 && 'Fact_PatientHealth'[Diastolic_BP] < 80, 1, 'Fact_PatientHealth'[Systolic_BP] <= 129 && 'Fact_PatientHealth'[Diastolic_BP] < 80, 2, 3)"),
        ("Smoking_Exposure_Level", "string", "Smoking_Exposure_Sort", False, "SWITCH(TRUE(), 'Fact_PatientHealth'[Smoking_Status] = \"Never Smoked\" || 'Fact_PatientHealth'[Years_Smoking] = 0, \"None (0 Years)\", 'Fact_PatientHealth'[Years_Smoking] <= 9, \"Low (1-9 Years)\", 'Fact_PatientHealth'[Years_Smoking] <= 24, \"Moderate (10-24 Years)\", \"High (25+ Years)\")"),
        ("Smoking_Exposure_Sort", "int64", None, True, "SWITCH(TRUE(), 'Fact_PatientHealth'[Smoking_Status] = \"Never Smoked\" || 'Fact_PatientHealth'[Years_Smoking] = 0, 1, 'Fact_PatientHealth'[Years_Smoking] <= 9, 2, 'Fact_PatientHealth'[Years_Smoking] <= 24, 3, 4)"),
        ("Condition_Status", "string", None, False, "IF('Fact_PatientHealth'[Has_Diagnosed_Condition], \"Diagnosed Condition\", \"No Diagnosed Condition\")"),
    ]
    for cname, dtype, sbc, hid, expr in calc_cols:
        fact_tmdl += f"\tcolumn {cname} = {expr}\n\t\tdataType: {dtype}\n"
        if hid:
            fact_tmdl += "\t\tisHidden\n"
        if sbc:
            fact_tmdl += f"\t\tsortByColumn: {sbc}\n"
        fact_tmdl += f"\t\tlineageTag: {det_uuid('calc-' + cname)}\n\t\tsummarizeBy: none\n\n"

    fact_tmdl += f"""\tpartition Fact_PatientHealth = m
\t\tmode: import
\t\tsource = {wrap_tmdl_expr(read_pq_body('02_Fact_PatientHealth.pq'), 4)}
"""
    write_text(defn / "tables" / "Fact_PatientHealth.tmdl", fact_tmdl)

    # Dimension tables
    dims = [
        (
            "Dim_Date",
            "03_Dim_Date.pq",
            True,
            [
                ("Date", "dateTime", True, False, "yyyy-mm-dd", None),
                ("Year", "int64", False, False, "0", None),
                ("Quarter_Number", "int64", False, True, "0", None),
                ("Quarter", "string", False, False, None, "Quarter_Number"),
                ("Month_Number", "int64", False, True, "0", None),
                ("Month_Name", "string", False, False, None, "Month_Number"),
                ("Month_Short", "string", False, False, None, "Month_Number"),
                ("Year_Month", "string", False, False, None, "Year_Month_Sort"),
                ("Year_Month_Sort", "int64", False, True, "0", None),
                ("Day", "int64", False, False, "0", None),
                ("Day_of_Week", "int64", False, True, "0", None),
                ("Day_Name", "string", False, False, None, "Day_of_Week"),
                ("Year_Coverage_Note", "string", False, False, None, None),
            ],
        ),
        (
            "Dim_Gender",
            "04_Dim_Gender.pq",
            False,
            [
                ("Gender", "string", True, False, None, "Gender_Sort"),
                ("Gender_Sort", "int64", False, True, "0", None),
            ],
        ),
        (
            "Dim_Region",
            "05_Dim_Region.pq",
            False,
            [
                ("Region", "string", True, False, None, "Region_Sort"),
                ("Region_Sort", "int64", False, True, "0", None),
            ],
        ),
        (
            "Dim_Smoking_Status",
            "06_Dim_Smoking_Status.pq",
            False,
            [
                ("Smoking_Status", "string", True, False, None, "Smoking_Status_Sort"),
                ("Smoking_Status_Sort", "int64", False, True, "0", None),
                ("Status_Color_Hex", "string", False, False, None, None),
                ("Status_Group_Note", "string", False, False, None, None),
            ],
        ),
        (
            "Dim_Organ",
            "07_Dim_Organ.pq",
            False,
            [
                ("Diagnosed_Organ", "string", True, False, None, "Organ_Sort"),
                ("Organ_Sort", "int64", False, True, "0", None),
                ("Has_Recorded_Organ_Flag", "boolean", False, False, None, None),
                ("Organ_System", "string", False, False, None, None),
            ],
        ),
        (
            "Dim_Age_Group",
            "08_Dim_Age_Group.pq",
            False,
            [
                ("Age_Group", "string", True, False, None, "Age_Group_Sort"),
                ("Age_Group_Sort", "int64", False, True, "0", None),
                ("Min_Age", "int64", False, False, "0", None),
                ("Max_Age", "int64", False, False, "0", None),
            ],
        ),
    ]

    for tname, pq_file, is_date_tbl, cols in dims:
        tmdl = f"table {tname}\n\tlineageTag: {det_uuid('table-' + tname)}\n"
        if is_date_tbl:
            tmdl += "\tdataCategory: Time\n"
        tmdl += "\n"
        for cname, dtype, is_key, is_hid, fmt, sbc in cols:
            tmdl += f"\tcolumn {cname}\n\t\tdataType: {dtype}\n"
            if is_key:
                tmdl += "\t\tisKey\n"
            if is_hid:
                tmdl += "\t\tisHidden\n"
            if fmt:
                tmdl += f"\t\tformatString: {fmt}\n"
            if sbc:
                tmdl += f"\t\tsortByColumn: {sbc}\n"
            tmdl += f"\t\tlineageTag: {det_uuid(f'{tname}-{cname}')}\n\t\tsummarizeBy: none\n\t\tsourceColumn: {cname}\n\n"
        tmdl += f"""\tpartition {tname} = m
\t\tmode: import
\t\tsource = {wrap_tmdl_expr(read_pq_body(pq_file), 4)}
"""
        write_text(defn / "tables" / f"{tname}.tmdl", tmdl)

    # Diagram layout
    write_json(
        SM_DIR / "diagramLayout.json",
        {
            "version": "1.1.0",
            "diagrams": [
                {
                    "ordinal": 0,
                    "scrollPosition": {"x": 0, "y": 0},
                    "nodes": [
                        {"location": {"x": 450, "y": 240}, "nodeIndex": "Fact_PatientHealth", "size": {"height": 340, "width": 250}},
                        {"location": {"x": 80, "y": 40}, "nodeIndex": "Dim_Date", "size": {"height": 220, "width": 210}},
                        {"location": {"x": 80, "y": 300}, "nodeIndex": "Dim_Gender", "size": {"height": 140, "width": 210}},
                        {"location": {"x": 80, "y": 480}, "nodeIndex": "Dim_Region", "size": {"height": 140, "width": 210}},
                        {"location": {"x": 820, "y": 40}, "nodeIndex": "Dim_Smoking_Status", "size": {"height": 180, "width": 220}},
                        {"location": {"x": 820, "y": 260}, "nodeIndex": "Dim_Organ", "size": {"height": 180, "width": 220}},
                        {"location": {"x": 820, "y": 480}, "nodeIndex": "Dim_Age_Group", "size": {"height": 170, "width": 220}},
                        {"location": {"x": 450, "y": 20}, "nodeIndex": "Key Measures", "size": {"height": 180, "width": 240}},
                    ],
                    "name": "All tables",
                    "zoomValue": 90,
                    "pinKeyFieldsToTop": True,
                    "showExtraHeaderInfo": False,
                    "hideKeyFieldsWhenCollapsed": False,
                    "tablesLocked": False,
                }
            ],
            "selectedDiagram": "All tables",
            "defaultDiagram": "All tables",
        },
    )


def build_report() -> list[tuple[str, Path]]:
    defn = RPT_DIR / "definition"
    res_dir = RPT_DIR / "StaticResources" / "RegisteredResources"
    res_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(THEME_SRC, res_dir / "SapphireHealthcareTheme.json")

    write_json(
        RPT_DIR / "definition.pbir",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
            "version": "4.0",
            "datasetReference": {"byPath": {"path": "../Smoking_Health_Analysis.SemanticModel"}},
        },
    )
    write_json(
        defn / "version.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
            "version": "2.0.0",
        },
    )
    write_json(
        defn / "report.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/2.0.0/schema.json",
            "themeCollection": {
                "customTheme": {
                    "name": "SapphireHealthcareTheme",
                    "reportVersionAtImport": "5.58",
                    "type": "RegisteredResources",
                }
            },
            "resourcePackages": [
                {
                    "name": "RegisteredResources",
                    "type": "RegisteredResources",
                    "items": [
                        {
                            "name": "SapphireHealthcareTheme",
                            "path": "SapphireHealthcareTheme.json",
                            "type": "CustomTheme",
                        }
                    ],
                }
            ],
            "settings": {
                "useStylableVisualContainerHeader": True,
                "exportDataMode": "AllowSummarizedAndUnderlying",
                "defaultFilterActionIsDataFilter": True,
                "defaultDrillFilterOtherVisuals": True,
            },
        },
    )

    pages_spec = [
        ("ExecutiveHealthOverview", "Executive Health Overview", "Page 1: Executive Health Overview"),
        ("SmokingBehaviourAnalysis", "Smoking Behaviour Analysis", "Page 2: Smoking Behaviour & Intensity Analysis"),
        ("OrganWiseHealthAnalysis", "Organ-Wise Health Conditions", "Page 3: Organ-Wise Health Condition Analysis"),
        ("CholesterolBPAnalysis", "Cholesterol & Blood Pressure", "Page 4: Cholesterol, Blood Pressure & Vitals"),
        ("AgeGenderRegionalAnalysis", "Age, Gender & Regional", "Page 5: Age, Gender & Regional Demographics"),
        ("PatientDetailsDrillThrough", "Patient Details & Drill-Through", "Page 6: Patient-Level Records & Drill-Through"),
    ]
    tooltip_page_id = "TooltipCohortSummary"

    write_json(
        defn / "pages" / "pages.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
            "pageOrder": [p[0] for p in pages_spec] + [tooltip_page_id],
            "activePageName": "ExecutiveHealthOverview",
        },
    )

    # Bookmark for Reset Filters
    write_json(
        defn / "bookmarks" / "bookmarks.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmarksMetadata/1.0.0/schema.json",
            "items": [{"name": "ResetFilters"}],
        },
    )
    write_json(
        defn / "bookmarks" / "ResetFilters.bookmark.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmark/2.0.0/schema.json",
            "name": "ResetFilters",
            "displayName": "Reset All Filters",
            "options": {"applyOnlyToTargetVisuals": False},
            "explorationState": {
                "version": "2.0",
                "activeSection": "ExecutiveHealthOverview",
                "filters": {"byExpr": []},
                "sections": {p[0]: {"visualContainers": {}} for p in pages_spec},
            },
        },
    )

    validated_files: list[tuple[str, Path]] = []

    def emit_page(pid: str, display: str, subtitle: str, visuals: list[dict], page_extra: dict | None = None, w: int = 1280, h: int = 720) -> None:
        pdir = defn / "pages" / pid
        pobj = {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
            "name": pid,
            "displayName": display,
            "displayOption": "FitToPage",
            "width": w,
            "height": h,
        }
        if page_extra:
            pobj.update(page_extra)
        pfile = pdir / "page.json"
        write_json(pfile, pobj)
        validated_files.append(("page", pfile))
        for vis in visuals:
            vfile = pdir / "visuals" / vis["name"] / "visual.json"
            write_json(vfile, vis)
            validated_files.append(("visual", vfile))

    def shared_chrome(pid: str, subtitle: str) -> list[dict]:
        z = 0
        vis = [
            make_textbox(det_id(f"{pid}-hdr"), 0, 0, 648, 48, z, f"SAPPHIRE IQ  |  {subtitle}", bg="#101B35", fg="#FFFFFF", size="13pt", bold=True, border=False),
            make_card(det_id(f"{pid}-scope"), 656, 4, 472, 40, z + 1, "Dynamic Filter Indicator", "Active Filter Scope", accent_fg="#101B35", font_size="8.5D", show_cat_label=False),
            make_nav_button(det_id(f"{pid}-reset"), 1138, 8, 126, 32, z + 2, "Reset Filters", bookmark_name="ResetFilters", link_type="Bookmark"),
        ]
        nav_labels = [
            ("1. Executive", "ExecutiveHealthOverview", 16, 196),
            ("2. Smoking Behaviour", "SmokingBehaviourAnalysis", 220, 206),
            ("3. Organ Conditions", "OrganWiseHealthAnalysis", 434, 206),
            ("4. Cholesterol & BP", "CholesterolBPAnalysis", 648, 206),
            ("5. Demographics", "AgeGenderRegionalAnalysis", 862, 214),
            ("6. Patient Details", "PatientDetailsDrillThrough", 1084, 180),
        ]
        for idx, (lbl, target, nx, nw) in enumerate(nav_labels):
            vis.append(make_nav_button(det_id(f"{pid}-nav-{idx}"), nx, 54, nw, 30, z + 3 + idx, lbl, target_page=target, active=(target == pid)))
        return vis

    # ---------------- PAGE 1: EXECUTIVE HEALTH OVERVIEW ----------------
    p1 = shared_chrome("ExecutiveHealthOverview", "Page 1: Executive Health Overview")
    p1_kpis = [
        ("Total Patients", "Total Patients", "#101B35"),
        ("Current Smokers", "Current Smokers", "#DC2626"),
        ("Former Smokers", "Former Smokers", "#F59E0B"),
        ("Never Smokers", "Never Smoked", "#0D9488"),
        ("Smoking Rate", "Smoking Rate (%)", "#DC2626"),
        ("Average Age", "Average Age", "#2563EB"),
        ("Average Cholesterol", "Avg Cholesterol (mg/dL)", "#2563EB"),
        ("Average Systolic BP", "Avg Systolic BP (mmHg)", "#101B35"),
    ]
    for i, (m, lbl, col) in enumerate(p1_kpis):
        p1.append(make_card(det_id(f"p1-kpi-{i}"), 16 + i * 157, 90, 149, 64, 20 + i, m, lbl, accent_fg=col, font_size="16.5D"))
    p1_slicers = [
        ("Dim_Region", "Region", "Region"),
        ("Dim_Gender", "Gender", "Gender"),
        ("Dim_Age_Group", "Age_Group", "Age Group"),
        ("Dim_Smoking_Status", "Smoking_Status", "Smoking Status"),
    ]
    for i, (ent, prop, hdr) in enumerate(p1_slicers):
        p1.append(make_slicer(det_id(f"p1-slc-{i}"), 16 + i * 315, 160, 303, 60, 30 + i, ent, prop, hdr))
    p1_c1 = make_chart(det_id("p1-c1"), 16, 226, 298, 190, 40, "donutChart", "Patient Distribution by Smoking Status", cat=("Dim_Smoking_Status", "Smoking_Status"), y_measures=["Total Patients"])
    p1_c1["visual"]["visualContainerObjects"]["subTitle"] = [{"properties": {"show": lit("true"), "text": {"expr": meas_ref("Dynamic Title - Smoking Overview")["field"]}, "fontSize": lit("8.5D"), "fontColor": solid_color("#475569")}}]
    p1.extend([
        p1_c1,
        make_chart(det_id("p1-c2"), 326, 226, 298, 190, 41, "clusteredBarChart", "Patients by Gender", cat=("Dim_Gender", "Gender"), y_measures=["Total Patients"]),
        make_chart(det_id("p1-c3"), 636, 226, 304, 190, 42, "clusteredColumnChart", "Patients by Age Group", cat=("Dim_Age_Group", "Age_Group"), y_measures=["Total Patients"]),
        make_chart(det_id("p1-c4"), 952, 226, 312, 190, 43, "clusteredBarChart", "Patients by Region", cat=("Dim_Region", "Region"), y_measures=["Total Patients"]),
        make_chart(det_id("p1-c5"), 16, 422, 300, 222, 44, "donutChart", "Health Condition Status Distribution", cat=("Fact_PatientHealth", "Condition_Status"), y_measures=["Total Patients"]),
        make_chart(det_id("p1-c6"), 328, 422, 316, 222, 45, "lineChart", "Patient Diagnosis Records by Year", cat=("Dim_Date", "Year"), y_measures=["Total Patients"]),
        make_chart(det_id("p1-c7"), 656, 422, 300, 222, 46, "columnChart", "Smoking Status by Gender", cat=("Dim_Gender", "Gender"), series=("Dim_Smoking_Status", "Smoking_Status"), y_measures=["Total Patients"]),
        make_card(det_id("p1-ins1"), 968, 422, 296, 52, 47, "Executive Insight - Cholesterol Comparison", "Insight: Cholesterol", accent_fg="#101B35", font_size="8.5D", show_cat_label=False),
        make_card(det_id("p1-ins2"), 968, 478, 296, 52, 48, "Executive Insight - Regional Smoking Rate", "Insight: Region", accent_fg="#101B35", font_size="8.5D", show_cat_label=False),
        make_card(det_id("p1-ins3"), 968, 534, 296, 52, 49, "Executive Insight - Organ & Condition Summary", "Insight: Organ & Condition", accent_fg="#101B35", font_size="8.5D", show_cat_label=False),
        make_card(det_id("p1-ins4"), 968, 590, 296, 54, 50, "Executive Insight - BP & Age Summary", "Insight: BP", accent_fg="#101B35", font_size="8.5D", show_cat_label=False),
        make_card(det_id("p1-org"), 16, 650, 230, 62, 51, "Patients With Recorded Organ", "With Recorded Organ", accent_fg="#2563EB", font_size="16D"),
        make_card(det_id("p1-cond"), 256, 650, 230, 62, 52, "Patients With Diagnosed Conditions", "With Health Condition", accent_fg="#0D9488", font_size="16D"),
        make_card(det_id("p1-condp"), 496, 650, 210, 62, 53, "Health Condition Percentage", "Condition Rate (%)", accent_fg="#101B35", font_size="16D"),
        make_textbox(det_id("p1-disc"), 716, 650, 548, 62, 54, "Disclaimer: Educational & exploratory healthcare analytics for Sapphire IQ management. Does not establish medical diagnoses, determine individual risk, or prove smoking causation.", bg="#E8EEF6", fg="#334155", size="8.5pt"),
    ])
    emit_page("ExecutiveHealthOverview", "Executive Health Overview", "Page 1: Executive Health Overview", p1)

    # ---------------- PAGE 2: SMOKING BEHAVIOUR ANALYSIS ----------------
    p2 = shared_chrome("SmokingBehaviourAnalysis", "Page 2: Smoking Behaviour & Intensity Analysis")
    for i, (ent, prop, hdr) in enumerate(p1_slicers):
        p2.append(make_slicer(det_id(f"p2-slc-{i}"), 16 + i * 315, 90, 303, 60, 20 + i, ent, prop, hdr))
    p2_kpis = [
        ("Current Smokers", "Current Smoker Count", "#DC2626"),
        ("Average Cigarettes Per Day (Current Smokers)", "Avg Cigs/Day (Current Smokers)", "#2563EB"),
        ("Average Smoking Years (Ever Smokers)", "Avg Years Smoking (Ever Smokers)", "#0D9488"),
        ("Highest Cigarettes Per Day", "Highest Cigarettes Per Day", "#F59E0B"),
        ("Former Smokers", "Former Smoker Count", "#101B35"),
    ]
    for i, (m, lbl, col) in enumerate(p2_kpis):
        p2.append(make_card(det_id(f"p2-kpi-{i}"), 16 + i * 252, 156, 240, 64, 30 + i, m, lbl, accent_fg=col, font_size="17D"))
    p2.extend([
        make_chart(det_id("p2-c1"), 16, 226, 303, 234, 40, "donutChart", "Smoking Status Distribution", cat=("Dim_Smoking_Status", "Smoking_Status"), y_measures=["Total Patients"]),
        make_chart(det_id("p2-c2"), 331, 226, 303, 234, 41, "columnChart", "Smoking Status by Age Group", cat=("Dim_Age_Group", "Age_Group"), series=("Dim_Smoking_Status", "Smoking_Status"), y_measures=["Total Patients"]),
        make_chart(det_id("p2-c3"), 646, 226, 303, 234, 42, "columnChart", "Smoking Status by Gender", cat=("Dim_Gender", "Gender"), series=("Dim_Smoking_Status", "Smoking_Status"), y_measures=["Total Patients"]),
        make_chart(det_id("p2-c4"), 961, 226, 303, 234, 43, "clusteredBarChart", "Smoking Status by Region", cat=("Dim_Region", "Region"), series=("Dim_Smoking_Status", "Smoking_Status"), y_measures=["Total Patients"]),
        make_chart(det_id("p2-c5"), 16, 468, 303, 240, 44, "clusteredColumnChart", "Cigarettes Per Day Distribution", cat=("Fact_PatientHealth", "Cigarettes_Bucket"), y_measures=["Total Patients"]),
        make_chart(det_id("p2-c6"), 331, 468, 303, 240, 45, "clusteredColumnChart", "Years of Smoking Distribution", cat=("Fact_PatientHealth", "Years_Smoking_Bucket"), y_measures=["Total Patients"]),
        make_chart(det_id("p2-c7"), 646, 468, 303, 240, 46, "clusteredColumnChart", "Avg Cigarettes/Day by Age Group", cat=("Dim_Age_Group", "Age_Group"), y_measures=["Average Cigarettes Per Day"]),
        make_chart(det_id("p2-c8"), 961, 468, 303, 240, 47, "scatterChart", "Cigarettes/Day vs Cholesterol (mg/dL)", details=("Fact_PatientHealth", "Patient_ID"), x_col=("Fact_PatientHealth", "Cigarettes_Per_Day"), y_col=("Fact_PatientHealth", "Cholesterol"), series=("Dim_Smoking_Status", "Smoking_Status"), tooltip_page=None),
    ])
    emit_page("SmokingBehaviourAnalysis", "Smoking Behaviour Analysis", "Page 2: Smoking Behaviour & Intensity Analysis", p2)

    # ---------------- PAGE 3: ORGAN-WISE HEALTH CONDITION ANALYSIS ----------------
    p3 = shared_chrome("OrganWiseHealthAnalysis", "Page 3: Organ-Wise Health Condition Analysis")
    p3.extend([
        make_slicer(det_id("p3-slc-smk"), 16, 90, 360, 62, 20, "Dim_Smoking_Status", "Smoking_Status", "Compare Smoking Status Cohort", mode="Dropdown"),
        make_card(det_id("p3-kpi-1"), 388, 90, 206, 62, 21, "Patients With Recorded Organ", "With Recorded Organ", accent_fg="#2563EB", font_size="16.5D"),
        make_card(det_id("p3-kpi-2"), 604, 90, 206, 62, 22, "Patients With Diagnosed Conditions", "With Health Condition", accent_fg="#0D9488", font_size="16.5D"),
        make_card(det_id("p3-kpi-3"), 820, 90, 206, 62, 23, "Health Condition Percentage", "Condition Rate (%)", accent_fg="#101B35", font_size="16.5D"),
        make_textbox(det_id("p3-note"), 1036, 90, 228, 62, 24, "Descriptive comparisons only — NOT proof of medical causation.", bg="#FFFBEB", fg="#92400E", size="8.5pt"),
        make_chart(det_id("p3-c1"), 16, 160, 298, 268, 30, "clusteredBarChart", "Patient Count by Diagnosed Organ", cat=("Dim_Organ", "Diagnosed_Organ"), y_measures=["Total Patients"]),
        make_chart(det_id("p3-c2"), 326, 160, 314, 268, 31, "barChart", "Health Conditions by Organ", cat=("Dim_Organ", "Diagnosed_Organ"), series=("Fact_PatientHealth", "Health_Condition"), y_measures=["Total Patients"]),
        make_chart(det_id("p3-c3"), 652, 160, 300, 268, 32, "clusteredColumnChart", "Organ-Wise Smoking Status Comparison", cat=("Dim_Organ", "Diagnosed_Organ"), series=("Dim_Smoking_Status", "Smoking_Status"), y_measures=["Total Patients"]),
        make_chart(det_id("p3-c4"), 964, 160, 300, 268, 33, "columnChart", "Health Condition Status by Smoking Group", cat=("Dim_Smoking_Status", "Smoking_Status"), series=("Fact_PatientHealth", "Condition_Status"), y_measures=["Total Patients"]),
        make_chart(det_id("p3-c5"), 16, 436, 340, 272, 34, "clusteredBarChart", "Top Health Conditions by Patient Count", cat=("Fact_PatientHealth", "Health_Condition"), y_measures=["Total Patients"]),
        make_chart(det_id("p3-c6"), 368, 436, 290, 272, 35, "clusteredColumnChart", "Organ-Wise Avg Cholesterol (mg/dL)", cat=("Dim_Organ", "Diagnosed_Organ"), y_measures=["Average Cholesterol"]),
        make_chart(det_id("p3-c7"), 670, 436, 290, 272, 36, "clusteredColumnChart", "Organ-Wise Avg Systolic BP (mmHg)", cat=("Dim_Organ", "Diagnosed_Organ"), y_measures=["Average Systolic BP"]),
        make_chart(det_id("p3-c8"), 972, 436, 292, 272, 37, "columnChart", "Health Conditions by Smoking Exposure", cat=("Fact_PatientHealth", "Smoking_Exposure_Level"), series=("Fact_PatientHealth", "Condition_Status"), y_measures=["Total Patients"]),
    ])
    emit_page("OrganWiseHealthAnalysis", "Organ-Wise Health Conditions", "Page 3: Organ-Wise Health Condition Analysis", p3)

    # ---------------- PAGE 4: CHOLESTEROL & BLOOD PRESSURE ANALYSIS ----------------
    p4 = shared_chrome("CholesterolBPAnalysis", "Page 4: Cholesterol, Blood Pressure & Vitals")
    p4_kpis = [
        ("Average Cholesterol", "Avg Cholesterol (mg/dL)", "#2563EB"),
        ("Maximum Cholesterol", "Max Cholesterol (mg/dL)", "#DC2626"),
        ("Average Systolic BP", "Avg Systolic BP (mmHg)", "#101B35"),
        ("Average Diastolic BP", "Avg Diastolic BP (mmHg)", "#0D9488"),
        ("Average BMI", "Avg BMI (kg/m²)", "#F59E0B"),
        ("Average Resting Heart Rate", "Avg Resting HR (bpm)", "#2563EB"),
    ]
    for i, (m, lbl, col) in enumerate(p4_kpis):
        p4.append(make_card(det_id(f"p4-kpi-{i}"), 16 + i * 210, 90, 198, 64, 20 + i, m, lbl, accent_fg=col, font_size="16D"))
    p4.extend([
        make_textbox(det_id("p4-ref"), 16, 160, 676, 60, 28, "Reference Note: Cholesterol, BP Risk Category (Lower/Elevated/High), & BMI thresholds are statistical reference bands only — NOT patient diagnoses.", bg="#EFF6FF", fg="#1E3A8A", size="8.5pt"),
        make_slicer(det_id("p4-slc-bp"), 702, 160, 276, 60, 29, "Fact_PatientHealth", "BP_Risk_Category", "BP Risk (Reference Band)"),
        make_slicer(det_id("p4-slc-sm"), 988, 160, 276, 60, 30, "Dim_Smoking_Status", "Smoking_Status", "Smoking Status"),
        make_chart(det_id("p4-c1"), 16, 226, 303, 226, 31, "clusteredColumnChart", "Avg Cholesterol (mg/dL) by Smoking", cat=("Dim_Smoking_Status", "Smoking_Status"), y_measures=["Average Cholesterol"]),
        make_chart(det_id("p4-c2"), 331, 226, 303, 226, 32, "columnChart", "Cholesterol Ref. Band by Age Group", cat=("Dim_Age_Group", "Age_Group"), series=("Fact_PatientHealth", "Cholesterol_Band"), y_measures=["Total Patients"]),
        make_chart(det_id("p4-c3"), 646, 226, 303, 226, 33, "clusteredColumnChart", "Avg Systolic BP (mmHg) by Smoking", cat=("Dim_Smoking_Status", "Smoking_Status"), y_measures=["Average Systolic BP"]),
        make_chart(det_id("p4-c4"), 961, 226, 303, 226, 34, "clusteredColumnChart", "Avg Diastolic BP (mmHg) by Smoking", cat=("Dim_Smoking_Status", "Smoking_Status"), y_measures=["Average Diastolic BP"]),
        make_chart(det_id("p4-c5"), 16, 458, 312, 250, 35, "scatterChart", "Cholesterol (mg/dL) vs Systolic BP (mmHg)", details=("Fact_PatientHealth", "Patient_ID"), x_col=("Fact_PatientHealth", "Cholesterol"), y_col=("Fact_PatientHealth", "Systolic_BP"), series=("Dim_Smoking_Status", "Smoking_Status"), tooltip_page=None),
        make_chart(det_id("p4-c6"), 338, 458, 224, 250, 36, "clusteredColumnChart", "BMI Distribution (kg/m² Ref.)", cat=("Fact_PatientHealth", "BMI_Category"), y_measures=["Total Patients"]),
        make_chart(det_id("p4-c7"), 572, 458, 214, 250, 37, "clusteredColumnChart", "Resting HR (bpm) by Smoking", cat=("Dim_Smoking_Status", "Smoking_Status"), y_measures=["Average Resting Heart Rate"]),
        make_chart(det_id("p4-c8"), 796, 458, 232, 250, 38, "clusteredColumnChart", "Vitals Across Gender", cat=("Dim_Gender", "Gender"), y_measures=["Average Cholesterol", "Average Systolic BP", "Average Resting Heart Rate"]),
        make_chart(det_id("p4-c9"), 1038, 458, 226, 250, 39, "clusteredBarChart", "Avg Cholesterol by BP Risk (Ref.)", cat=("Fact_PatientHealth", "BP_Risk_Category"), y_measures=["Average Cholesterol"]),
    ])
    emit_page("CholesterolBPAnalysis", "Cholesterol & Blood Pressure", "Page 4: Cholesterol, Blood Pressure & Vitals", p4)

    # ---------------- PAGE 5: AGE, GENDER & REGIONAL ANALYSIS ----------------
    p5 = shared_chrome("AgeGenderRegionalAnalysis", "Page 5: Age, Gender & Regional Demographics")
    p5.extend([
        make_slicer(det_id("p5-slc-r"), 16, 90, 250, 60, 20, "Dim_Region", "Region", "Region"),
        make_slicer(det_id("p5-slc-g"), 276, 90, 220, 60, 21, "Dim_Gender", "Gender", "Gender"),
        make_slicer(det_id("p5-slc-a"), 506, 90, 240, 60, 22, "Dim_Age_Group", "Age_Group", "Age Group (6 Brackets)"),
        make_textbox(det_id("p5-note"), 756, 90, 508, 60, 23, "Exploratory Demographic Note: Age, gender, and regional comparisons reflect descriptive patient distributions and do NOT imply causal relationships.", bg="#FFFBEB", fg="#92400E", size="8.5pt"),
        make_chart(det_id("p5-c1"), 16, 156, 303, 266, 30, "clusteredColumnChart", "Patient Distribution by Age Group", cat=("Dim_Age_Group", "Age_Group"), y_measures=["Total Patients"]),
        make_chart(det_id("p5-c2"), 331, 156, 303, 266, 31, "columnChart", "Smoking Status by Age Group", cat=("Dim_Age_Group", "Age_Group"), series=("Dim_Smoking_Status", "Smoking_Status"), y_measures=["Total Patients"]),
        make_chart(det_id("p5-c3"), 646, 156, 303, 266, 32, "clusteredColumnChart", "Smoking Distribution by Gender", cat=("Dim_Gender", "Gender"), series=("Dim_Smoking_Status", "Smoking_Status"), y_measures=["Total Patients"]),
        make_chart(det_id("p5-c4"), 961, 156, 303, 266, 33, "clusteredBarChart", "Patient Distribution by Region", cat=("Dim_Region", "Region"), y_measures=["Total Patients"]),
        make_chart(det_id("p5-c5"), 16, 430, 303, 278, 34, "clusteredBarChart", "Regional Smoking Rate (%) Comparison", cat=("Dim_Region", "Region"), y_measures=["Current Smoker Percentage by Region"]),
        make_chart(det_id("p5-c6"), 331, 430, 303, 278, 35, "lineChart", "Avg Cholesterol (mg/dL) by Age Group", cat=("Dim_Age_Group", "Age_Group"), y_measures=["Average Cholesterol"]),
        make_chart(det_id("p5-c7"), 646, 430, 303, 278, 36, "lineChart", "Avg Systolic & Diastolic BP by Age Group", cat=("Dim_Age_Group", "Age_Group"), y_measures=["Average Systolic BP", "Average Diastolic BP"]),
        make_chart(det_id("p5-c8"), 961, 430, 303, 278, 37, "clusteredColumnChart", "Health Conditions by Gender & Age", cat=("Dim_Age_Group", "Age_Group"), series=("Dim_Gender", "Gender"), y_measures=["Patients With Diagnosed Conditions"]),
    ])
    emit_page("AgeGenderRegionalAnalysis", "Age, Gender & Regional", "Page 5: Age, Gender & Regional Demographics", p5)

    # ---------------- PAGE 6: PATIENT DETAILS & DRILL-THROUGH ----------------
    p6 = shared_chrome("PatientDetailsDrillThrough", "Page 6: Patient Details & Drill-Through")
    p6.extend([
        make_slicer(det_id("p6-slc-pid"), 16, 90, 224, 60, 20, "Fact_PatientHealth", "Patient_ID", "Search Patient ID"),
        make_slicer(det_id("p6-slc-reg"), 250, 90, 185, 60, 21, "Dim_Region", "Region", "Region"),
        make_slicer(det_id("p6-slc-smk"), 445, 90, 195, 60, 22, "Dim_Smoking_Status", "Smoking_Status", "Smoking Status"),
        make_slicer(det_id("p6-slc-org"), 650, 90, 210, 60, 23, "Dim_Organ", "Diagnosed_Organ", "Diagnosed Organ"),
        make_slicer(det_id("p6-slc-dq"), 870, 90, 220, 60, 24, "Fact_PatientHealth", "Data_Quality_Status", "Data Quality Status"),
        make_nav_button(det_id("p6-back"), 1100, 100, 164, 40, 25, "← Back", link_type="Back"),
        make_card(det_id("p6-prof"), 16, 156, 634, 64, 26, "Selected Patient Profile Card", "Selected Patient Profile", accent_fg="#101B35", font_size="9.5D", show_cat_label=False),
        make_card(det_id("p6-k1"), 660, 156, 142, 64, 27, "Total Patients", "Filtered Patients", accent_fg="#2563EB", font_size="16D"),
        make_card(det_id("p6-k2"), 812, 156, 144, 64, 28, "Average Cholesterol", "Avg Chol (mg/dL)", accent_fg="#0D9488", font_size="16D"),
        make_card(det_id("p6-k3"), 966, 156, 144, 64, 29, "Average Systolic BP", "Avg SBP (mmHg)", accent_fg="#101B35", font_size="16D"),
        make_card(det_id("p6-k4"), 1120, 156, 144, 64, 30, "Flagged BP Records Count", "Flagged BP Rows", accent_fg="#F59E0B", font_size="16D"),
    ])
    table_cols = [
        ("Fact_PatientHealth", "Patient_ID"),
        ("Fact_PatientHealth", "Age"),
        ("Fact_PatientHealth", "Gender"),
        ("Fact_PatientHealth", "Region"),
        ("Fact_PatientHealth", "Smoking_Status"),
        ("Fact_PatientHealth", "Cigarettes_Per_Day"),
        ("Fact_PatientHealth", "Years_Smoking"),
        ("Fact_PatientHealth", "Diagnosed_Organ"),
        ("Fact_PatientHealth", "Health_Condition"),
        ("Fact_PatientHealth", "Cholesterol"),
        ("Fact_PatientHealth", "Systolic_BP"),
        ("Fact_PatientHealth", "Diastolic_BP"),
        ("Fact_PatientHealth", "BMI"),
        ("Fact_PatientHealth", "Resting_Heart_Rate"),
        ("Fact_PatientHealth", "Data_Quality_Status"),
    ]
    tbl_qs = {"Values": {"projections": [col_ref(e, p) for e, p in table_cols]}}
    tbl_objs = {
        "values": [
            {
                "selector": {"metadata": "Fact_PatientHealth.Cholesterol"},
                "properties": {"fontColor": {"solid": {"color": {"expr": meas_ref("Cholesterol Alert Color")["field"]}}}},
            },
            {
                "selector": {"metadata": "Fact_PatientHealth.Systolic_BP"},
                "properties": {"fontColor": {"solid": {"color": {"expr": meas_ref("Systolic BP Alert Color")["field"]}}}},
            },
            {
                "selector": {"metadata": "Fact_PatientHealth.BMI"},
                "properties": {"fontColor": {"solid": {"color": {"expr": meas_ref("BMI Alert Color")["field"]}}}},
            },
        ]
    }
    p6.append(make_visual_base(det_id("p6-table"), 16, 226, 1248, 444, 31, 31, "tableEx", title="Patient-Level Health Records (Exportable via Visual Header '...' -> Export Data)", query_state=tbl_qs, objects=tbl_objs))
    p6.append(make_textbox(det_id("p6-priv"), 16, 674, 1248, 40, 32, "Privacy & Data Governance Notice: All records are anonymized using synthetic Patient_IDs (PT00001–PT10000) with zero PII exposed. BP Consistency Flags retain original measurements transparently.", bg="#E8EEF6", fg="#334155", size="8.5pt"))

    p6_binding = {
        "pageBinding": {
            "name": "PatientDrillThroughBinding",
            "type": "Drillthrough",
            "referenceScope": "Default",
            "acceptsFilterContext": "Default",
            "parameters": [
                {
                    "name": "Param_Patient_ID",
                    "fieldExpr": {"Column": {"Expression": {"SourceRef": {"Entity": "Fact_PatientHealth"}}, "Property": "Patient_ID"}},
                },
                {
                    "name": "Param_Diagnosed_Organ",
                    "fieldExpr": {"Column": {"Expression": {"SourceRef": {"Entity": "Dim_Organ"}}, "Property": "Diagnosed_Organ"}},
                },
                {
                    "name": "Param_Health_Condition",
                    "fieldExpr": {"Column": {"Expression": {"SourceRef": {"Entity": "Fact_PatientHealth"}}, "Property": "Health_Condition"}},
                },
            ],
        }
    }
    emit_page("PatientDetailsDrillThrough", "Patient Details & Drill-Through", "Page 6: Patient Details & Drill-Through", p6, page_extra=p6_binding)

    # ---------------- HIDDEN CUSTOM TOOLTIP PAGE ----------------
    tt_vis = [
        make_textbox(det_id("tt-hdr"), 0, 0, 340, 32, 0, "Cohort Clinical Summary Tooltip", bg="#101B35", fg="#FFFFFF", size="10pt", bold=True, border=False),
        make_card(det_id("tt-k1"), 10, 40, 155, 56, 1, "Total Patients", "Patients", accent_fg="#101B35", font_size="14D"),
        make_card(det_id("tt-k2"), 175, 40, 155, 56, 2, "Smoking Rate", "Current Smoker %", accent_fg="#DC2626", font_size="14D"),
        make_card(det_id("tt-k3"), 10, 102, 155, 56, 3, "Average Cholesterol", "Avg Chol (mg/dL)", accent_fg="#2563EB", font_size="14D"),
        make_card(det_id("tt-k4"), 175, 102, 155, 56, 4, "Average Systolic BP", "Avg SBP (mmHg)", accent_fg="#0D9488", font_size="14D"),
        make_card(det_id("tt-k5"), 10, 164, 320, 48, 5, "Health Condition Percentage", "Recorded Condition Rate", accent_fg="#F59E0B", font_size="13D"),
    ]
    emit_page(
        tooltip_page_id,
        "Cohort Summary Tooltip",
        "Custom Tooltip",
        tt_vis,
        page_extra={"type": "Tooltip", "visibility": "HiddenInViewMode"},
        w=340,
        h=220,
    )

    return validated_files


def build_root_pbip() -> None:
    write_json(
        PBI_DIR / "Smoking_Health_Analysis.pbip",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
            "version": "1.0",
            "artifacts": [{"report": {"path": "Smoking_Health_Analysis.Report"}}],
            "settings": {"enableAutoRecovery": True},
        },
    )
    write_text(
        PBI_DIR / ".gitignore",
        "*.abf\n**/.pbi/localSettings.json\n",
    )


def validate_all(page_visual_files: list[tuple[str, Path]]) -> None:
    if not SCHEMA_CACHE.exists():
        print("Schema cache not found locally; skipping online schema validation.")
        return
    schemas = json.loads(SCHEMA_CACHE.read_text(encoding="utf-8"))
    vc_schema = json.loads(VC_SCHEMA.read_text(encoding="utf-8"))
    sq12 = json.loads((SCHEMA_CACHE.parent / "sq_schema.json").read_text(encoding="utf-8"))
    sq13 = json.loads((SCHEMA_CACHE.parent / "sq13_schema.json").read_text(encoding="utf-8"))
    fo13 = json.loads((SCHEMA_CACHE.parent / "fo_schema.json").read_text(encoding="utf-8"))

    store = {
        schemas["pbip"]["$id"]: schemas["pbip"],
        schemas["pbism"]["$id"]: schemas["pbism"],
        schemas["pbir"]["$id"]: schemas["pbir"],
        schemas["version"]["$id"]: schemas["version"],
        schemas["report"]["$id"]: schemas["report"],
        schemas["pagesMetadata"]["$id"]: schemas["pagesMetadata"],
        schemas["page"]["$id"]: schemas["page"],
        schemas["visual"]["$id"]: schemas["visual"],
        schemas["bookmarksMetadata"]["$id"]: schemas["bookmarksMetadata"],
        schemas["bookmark"]["$id"]: schemas["bookmark"],
        "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualConfiguration/2.0.0/schema-embedded.json": vc_schema,
        "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/semanticQuery/1.2.0/schema.json": sq12,
        "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/semanticQuery/1.3.0/schema.json": sq13,
        "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/formattingObjectDefinitions/1.3.0/schema.json": fo13,
    }

    checks: list[tuple[str, Path]] = [
        ("pbip", PBI_DIR / "Smoking_Health_Analysis.pbip"),
        ("pbism", SM_DIR / "definition.pbism"),
        ("pbir", RPT_DIR / "definition.pbir"),
        ("version", RPT_DIR / "definition" / "version.json"),
        ("report", RPT_DIR / "definition" / "report.json"),
        ("pagesMetadata", RPT_DIR / "definition" / "pages" / "pages.json"),
        ("bookmarksMetadata", RPT_DIR / "definition" / "bookmarks" / "bookmarks.json"),
        ("bookmark", RPT_DIR / "definition" / "bookmarks" / "ResetFilters.bookmark.json"),
    ] + page_visual_files

    errors = []
    for skey, fpath in checks:
        instance = json.loads(fpath.read_text(encoding="utf-8"))
        schema = schemas[skey]
        resolver = jsonschema.RefResolver(base_uri=schema.get("$id", ""), referrer=schema, store=store)
        validator = jsonschema.Draft7Validator(schema, resolver=resolver)
        for err in validator.iter_errors(instance):
            errors.append(f"{fpath.relative_to(PBI_DIR)} [{skey}]: {err.message}")

    if errors:
        print("VALIDATION ERRORS:")
        for e in errors[:20]:
            print(" -", e)
        raise SystemExit(1)

    print(f"ALL {len(checks)} PBIP/PBIR JSON FILES PASSED OFFICIAL MICROSOFT SCHEMA VALIDATION!")


def main() -> None:
    build_semantic_model()
    pv_files = build_report()
    build_root_pbip()
    validate_all(pv_files)


if __name__ == "__main__":
    main()
