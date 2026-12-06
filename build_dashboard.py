"""Build an Excel dashboard (native Excel charts) from the CSV results written by run_queries.py.
Usage: python build_dashboard.py   (run run_queries.py first)"""
import csv, pathlib
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

R = pathlib.Path("results")
def read(name):
    with open(R / name, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    return rows[0], [[float(v) if v.replace(".", "", 1).replace("-", "", 1).isdigit() else v for v in r] for r in rows[1:]]

wb = Workbook()
dash = wb.active; dash.title = "Dashboard"

sheets = {
    "Source":    ("03_conversion_by_source.csv", ["lead_source", "leads", "pct_of_all_leads", "enrolled", "conversion_pct"]),
    "Origin":    ("04_conversion_by_origin.csv", ["lead_origin", "leads", "pct_of_all_leads", "conversion_pct", "lift_vs_overall"]),
    "TimeBands": ("05_engagement_bands.csv", ["time_band", "leads", "enrolled", "conversion_pct"]),
    "Gains":     ("06_cumulative_gains.csv", ["decile", "cum_leads", "cum_enrolled", "pct_of_leads_called", "pct_of_enrolments_reached"]),
    "Tags":      ("08_leakage_check_tags.csv", ["tags", "leads", "conversion_pct"]),
}
data = {}
for sh, (fn, cols) in sheets.items():
    ws = wb.create_sheet(sh)
    header, rows = read(fn)
    ws.append(header)
    for r in rows: ws.append(r)
    for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E79")
    for i, w in enumerate([38] + [16] * (len(header) - 1), 1):
        ws.column_dimensions[chr(64 + i)].width = w
    data[sh] = (ws, len(rows))

# ---- Dashboard layout ----
dash.sheet_view.showGridLines = False
for col, w in zip("ABCDEFGHIJKLMNOP", [2] + [13] * 15): dash.column_dimensions[col].width = w
dash["B1"] = "Lead Funnel Dashboard: X Education leads (public Kaggle dataset)"
dash["B1"].font = Font(size=18, bold=True, color="1F4E79")
dash["B2"] = "Built from SQL query results in this repo (SQLite). 9,240 leads. Observational data: patterns, not causes."
dash["B2"].font = Font(italic=True, color="595959")

# KPI tiles: formulas read the data sheets, so they stay in sync.
kpis = [("B4", "Total leads", "=SUM(Source!B2:B8)+0*0", None),
        ("F4", "Enrolled", None, None), ("J4", "Conversion", None, None)]
tile = PatternFill("solid", fgColor="DDEBF7"); thin = Side(style="thin", color="9DC3E6")
def kpi(cell_label, label, value, fmt):
    r = dash[cell_label].row; c = dash[cell_label].column
    dash.merge_cells(start_row=r, start_column=c, end_row=r, end_column=c + 2)
    dash.merge_cells(start_row=r + 1, start_column=c, end_row=r + 1, end_column=c + 2)
    a, b = dash.cell(r, c), dash.cell(r + 1, c)
    a.value, b.value = label, value
    a.font = Font(bold=True, color="1F4E79"); b.font = Font(size=22, bold=True, color="1F4E79")
    b.number_format = fmt
    for rr in (r, r + 1):
        for cc in range(c, c + 3):
            dash.cell(rr, cc).fill = tile; dash.cell(rr, cc).alignment = Alignment(horizontal="center")
# totals from the quality check (all 9,240 leads), not from the filtered source table
_, q = read("02_data_quality.csv"); qd = {r[0]: r[1] for r in q}
leads_total, enrolled_total = int(qd["rows"]), int(qd["overall converted (count)"])
dash["N1"] = leads_total; dash["N2"] = enrolled_total; dash["N1"].font = dash["N2"].font = Font(color="FFFFFF")
kpi("B4", "Total leads", "=N1", "#,##0"); kpi("F4", "Enrolled", "=N2", "#,##0"); kpi("J4", "Conversion rate", "=N2/N1", "0.0%")

def bar(title, sh, cats_col, val_col, anchor, horizontal=False, w=16, h=7.5, ytitle="Conversion %"):
    ws, n = data[sh]
    ch = BarChart(); ch.type = "bar" if horizontal else "col"; ch.title = title; ch.style = 10
    ch.add_data(Reference(ws, min_col=val_col, min_row=1, max_row=n + 1), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=cats_col, min_row=2, max_row=n + 1))
    ch.legend = None; ch.width, ch.height = w, h
    ch.y_axis.delete = False; ch.x_axis.delete = False
    ch.varyColors = False
    ch.dataLabels = DataLabelList()
    ch.dataLabels.showVal = True; ch.dataLabels.showSerName = False; ch.dataLabels.showCatName = False
    ch.dataLabels.showLegendKey = False; ch.dataLabels.showPercent = False
    ch.y_axis.scaling.min = 0; ch.y_axis.scaling.max = 100
    ch.title.overlay = False
    ch.series[0].graphicalProperties.solidFill = "2E75B6"
    dash.add_chart(ch, anchor)

bar("Conversion % by lead source", "Source", 1, 5, "B7")
bar("Conversion % by lead origin", "Origin", 1, 4, "J7")
bar("Conversion % by time on website", "TimeBands", 1, 4, "B23")
bar("Conversion % by counsellor tag (leakage check)", "Tags", 1, 3, "J23", horizontal=True)

ws, n = data["Gains"]
lc = LineChart(); lc.title = "Cumulative gains: % of enrolments reached (y) vs % of leads called (x)"
# a "random order" reference line: calling X% of leads in random order reaches X% of enrolments
ws.cell(1, 6, "random_order_pct"); 
for r in range(2, n + 2): ws.cell(r, 6, f"=D{r}")
lc.add_data(Reference(ws, min_col=5, min_row=1, max_row=n + 1), titles_from_data=True)
lc.add_data(Reference(ws, min_col=6, min_row=1, max_row=n + 1), titles_from_data=True)
lc.set_categories(Reference(ws, min_col=4, min_row=2, max_row=n + 1))
lc.width, lc.height = 32.5, 8; 
lc.y_axis.delete = False; lc.x_axis.delete = False; lc.legend.position = "t"
lc.y_axis.scaling.min = 0; lc.y_axis.scaling.max = 100; lc.title.overlay = False
lc.varyColors = False
from openpyxl.chart.series import SeriesLabel
lc.series[0].tx = SeriesLabel(v='Most engaged first (time on site)'); lc.series[1].tx = SeriesLabel(v='Random order')
for sr, col, dash_ in zip(lc.series, ["2E75B6", "A6A6A6"], [None, "dash"]):
    sr.smooth = False; sr.graphicalProperties.line.solidFill = col; sr.graphicalProperties.line.width = 28000
    if dash_: sr.graphicalProperties.line.dashStyle = dash_
dash.add_chart(lc, "B39")

notes = ["Key takeaways (from the SQL results):",
         "1. Welingak Website and Reference are 7.3% of leads but 17.7% of enrolments.",
         "2. Leads over 700 seconds on site convert at about 69%; 1-300 seconds converts at 14.0%.",
         "3. Zero-time leads convert at 41.8% only because add-form leads (93.2%) never browse the site.",
         "4. Tags such as 'Closed by Horizzon' (99.4%) are written after contact: leakage, not a predictor.",
         "5. Top 30% of leads by time on site reach 54.1% of enrolments."]
for i, t in enumerate(notes):
    c = dash.cell(55 + i, 2, t); c.font = Font(bold=(i == 0), color="1F4E79" if i == 0 else "000000")

wb.save("dashboard/Lead_Funnel_Dashboard.xlsx"); print("saved dashboard/Lead_Funnel_Dashboard.xlsx")
