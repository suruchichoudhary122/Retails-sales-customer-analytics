"""Generate RetailIQ Manual Testing & Data Manipulation Guide (.docx)."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
import os

doc = Document()

style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(10.5)

BLUE = RGBColor(0x1F, 0x4E, 0x79)


def h1(text):
    p = doc.add_heading(text, level=1)
    for r in p.runs:
        r.font.color.rgb = BLUE


def h2(text):
    p = doc.add_heading(text, level=2)
    for r in p.runs:
        r.font.color.rgb = BLUE


def para(text, bold=False, italic=False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    return p


def bullet(text):
    doc.add_paragraph(text, style='List Bullet')


def code(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.name = 'Consolas'
    r.font.size = Pt(9.5)
    p.paragraph_format.left_indent = Inches(0.3)


def test_table(rows):
    t = doc.add_table(rows=1, cols=len(rows[0]))
    t.style = 'Light Grid Accent 1'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, cell_text in enumerate(rows[0]):
        c = t.rows[0].cells[i]
        c.text = ''
        r = c.paragraphs[0].add_run(cell_text)
        r.bold = True
    for row in rows[1:]:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
            for pgh in cells[i].paragraphs:
                for run in pgh.runs:
                    run.font.size = Pt(9)
    return t


# ---------- COVER ----------
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('\nRetailIQ')
r.font.size = Pt(34)
r.bold = True
r.font.color.rgb = BLUE

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Retail Sales & Customer Analytics Platform')
r.font.size = Pt(14)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Manual Testing & Data Manipulation Guide')
r.font.size = Pt(16)
r.bold = True

meta = doc.add_table(rows=6, cols=2)
meta.style = 'Light List Accent 1'
info = [
    ('Document', 'QA-RIQ-001 - Manual Test Plan & Data Manipulation Workbook'),
    ('Version', '1.0'),
    ('Application', 'RetailIQ (Next.js 14 / TypeScript)'),
    ('Datasets', 'retail_sales_demo.csv (32,000 rows) | retail_sales_test.csv (2,015 rows, corrupted)'),
    ('Test Type', 'Functional, Data Quality, Export, Regression'),
    ('Status column', 'Fill Pass / Fail during execution'),
]
for i, (k, v) in enumerate(info):
    meta.rows[i].cells[0].text = k
    meta.rows[i].cells[1].text = v
    meta.rows[i].cells[0].paragraphs[0].runs[0].bold = True

# ---------- 1. SETUP ----------
h1('1. Environment Setup')
para('Perform these steps before executing any test case.')
steps = [
    ('TC-ENV-001', 'Start application', 'cd retailiq; npm install; npm run dev', 'App starts without errors on http://localhost:3000', ''),
    ('TC-ENV-002', 'Auto-load demo data', 'Open http://localhost:3000', 'Loading overlay appears once, then Overview page shows KPI cards and charts populated from the 32,000-row demo dataset', ''),
    ('TC-ENV-003', 'Verify dataset badge', 'Check top header bar', 'Header shows: Dataset: Retail Sales Demo', ''),
]
test_table([('ID', 'Objective', 'Steps', 'Expected Result', 'Status')] + steps)

# ---------- 2. PAGE-BY-PAGE ----------
h1('2. Functional Test Cases (Page by Page)')

h2('2.1 Overview Dashboard (/)')
test_table([
    ('ID', 'Objective', 'Steps', 'Expected Result', 'Status'),
    ('TC-OV-001', 'KPI cards render', 'Observe the 8 KPI cards', 'Total Revenue, Total Profit, Profit Margin, Total Orders, AOV, Total Customers, Repeat Rate, Return Rate all show numeric values (no NaN/undefined)', ''),
    ('TC-OV-002', 'Revenue trend chart', 'Hover over points on line chart', 'Tooltip shows month + formatted currency value', ''),
    ('TC-OV-003', 'Category bar chart', 'Hover bars', 'Each category shows revenue tooltip; bars sorted by revenue', ''),
    ('TC-OV-004', 'Region chart', 'Observe region chart', '4 regions rendered (East/West/South/Central)', ''),
    ('TC-OV-005', 'Top products table', 'Scroll table inside card', '10 rows listed with revenue + margin % columns', ''),
])

h2('2.2 Global Filters')
test_table([
    ('ID', 'Objective', 'Steps', 'Expected Result', 'Status'),
    ('TC-FI-001', 'Open filter panel', 'Click Filters bar at top of any page', 'Panel expands showing Region, Category, Segment, Channel, Payment, Store Type, Gender, Age Group checkboxes', ''),
    ('TC-FI-002', 'Single filter', 'Tick one region checkbox, navigate to Sales page', 'All charts/KPIs recompute using only that region; active-count badge shows "1 active"', ''),
    ('TC-FI-003', 'Multi filter', 'Add a category + payment method to previous selection', 'Charts update again; badge count increases', ''),
    ('TC-FI-004', 'Reset filters', 'Click Reset All', 'All checkboxes clear, badge disappears, values return to full-dataset figures', ''),
    ('TC-FI-005', 'Filter persistence across pages', 'Set filters on Overview, go to Products', 'Same filtered numbers appear (context is global)', ''),
])

h2('2.3 Sales Analytics (/sales)')
test_table([
    ('ID', 'Objective', 'Steps', 'Expected Result', 'Status'),
    ('TC-SA-001', 'Granularity switch', 'Click Quarter then Year buttons', 'Line chart re-buckets into fewer, larger periods instantly', ''),
    ('TC-SA-002', 'Dual lines', 'Hover revenue vs profit lines', 'Both series labelled Revenue/Profit with currency tooltips', ''),
    ('TC-SA-003', 'Channel pie', 'Hover Online/Offline slices', 'Percent labels shown; tooltip currency correct', ''),
    ('TC-SA-004', 'Payment methods', 'Read horizontal bar chart', '6 methods listed (Credit Card, Debit Card, Cash, UPI, Net Banking, Wallet)', ''),
    ('TC-SA-005', 'Revenue vs Cost vs Profit', 'Inspect progress-bar card', 'Cost + Profit widths sum to ~100% of Revenue width', ''),
])

h2('2.4 Product Analytics (/products)')
test_table([
    ('ID', 'Objective', 'Steps', 'Expected Result', 'Status'),
    ('TC-PR-001', 'Top N selector', 'Toggle Top 10 -> 20 -> 50', 'Bar chart row count changes accordingly', ''),
    ('TC-PR-002', 'Profitability matrix', 'Hover scatter bubbles', 'X=revenue, Y=margin%, tooltip formats both correctly', ''),
    ('TC-PR-003', 'Category table', 'Read table', 'Revenue, Profit, Margin %, Orders per category; sorted desc by revenue', ''),
    ('TC-PR-004', 'Bottom products', 'Read bottom-10 table', 'Lowest-revenue products listed with margin', ''),
])

h2('2.5 Customer Analytics (/customers)')
test_table([
    ('ID', 'Objective', 'Steps', 'Expected Result', 'Status'),
    ('TC-CU-001', 'Customer KPI cards', 'Observe 4 cards', 'Total Customers, Repeat Customers, Repeat Rate, AOV populated', ''),
    ('TC-CU-002', 'Segment pie', 'Hover slices', 'Consumer/Corporate/Home Office/Small Business shares sum to ~100%', ''),
    ('TC-CU-003', 'Region customers', 'Hover bars', 'Counts are whole numbers, not currency', ''),
    ('TC-CU-004', 'Top customers table', 'Verify first row', 'Highest-revenue customer listed first with orders + avg rating', ''),
])

h2('2.6 RFM Segmentation (/rfm)')
test_table([
    ('ID', 'Objective', 'Steps', 'Expected Result', 'Status'),
    ('TC-RF-001', 'Segment cards', 'Observe segment grid', 'Champions, Loyal, Potential Loyalists, New, Promising, At Risk, Can\'t Lose, Lost, Hibernating visible with counts + revenue', ''),
    ('TC-RF-002', 'Drill-down', 'Click Champions card', 'Blue highlight + customer table below listing that segment\'s customers with R/F/M scores', ''),
    ('TC-RF-003', 'Toggle off', 'Click same card again', 'Table hides, highlight removed', ''),
    ('TC-RF-004', 'Score validity', 'In drill-down, read RFM Score column', 'Every score is a 3-digit string of digits 1-5 (e.g., 545)', ''),
    ('TC-RF-005', 'Segment totals', 'Sum Customers column of summary table', 'Equals total unique customers shown in Customer Analytics', ''),
])

h2('2.7 Statistics (/statistics)')
test_table([
    ('ID', 'Objective', 'Steps', 'Expected Result', 'Status'),
    ('TC-ST-001', 'Variable selector', 'Switch sales_amount -> profit_amount -> customer_age', 'Histogram redraws; stats table updates', ''),
    ('TC-ST-002', 'Descriptive stats', 'Compare mean vs median for sales_amount', 'Mean > median (right-skewed sales is expected); IQR = Q3-Q1 consistent', ''),
    ('TC-ST-003', 'Correlation matrix', 'Read heatmap diagonal', 'Diagonal = 1.00; profit~sales strongly positive (near 1)', ''),
    ('TC-ST-004', 'Histogram integrity', 'Sum all bin counts (mentally via tooltip)', 'Bins cover min..max range with no gaps', ''),
])

h2('2.8 Business Insights (/insights)')
test_table([
    ('ID', 'Objective', 'Steps', 'Expected Result', 'Status'),
    ('TC-IN-001', 'Insight generation', 'Load page', 'Multiple insight cards render (quarterly growth, category leader, concentration, discount impact, regional leader, RFM value, seasonality)', ''),
    ('TC-IN-002', 'No fake numbers', 'Cross-check one insight against Overview KPIs', 'Quoted $/% matches dashboard-computed values', ''),
    ('TC-IN-003', 'Filter sensitivity', 'Apply a region filter, return to Insights', 'Insights regenerate from filtered subset (titles/values change)', ''),
])

# ---------- 3. DATA MANIPULATION ----------
h1('3. Data Manipulation Workbook')

h2('3.1 Global Filters (all pages)')
bullets = [
    'Available dimensions: Date Range, Region, State, City, Category, Subcategory, Brand, Segment, Gender, Age Group, Payment Method, Channel, Store Type.',
    'Manipulation model: every page reads filteredData from shared context -> one change restates every KPI/chart/table app-wide.',
    'Save Filter View: current release keeps filters in session (persists while navigating); bookmarking preserves nothing after reload.',
]
for b in bullets:
    bullet(b)

h2('3.2 Data Explorer (/explorer)')
test_table([
    ('ID', 'Operation', 'How', 'Result you should see', 'Status'),
    ('TC-EX-001', 'Search', 'Type a product name in Search box', 'Row count drops; table shows only matches across ALL columns', ''),
    ('TC-EX-002', 'Sort', 'Pick field from dropdown, toggle ASC/DESC button', 'Order flips; clicking a column header sorts by it too', ''),
    ('TC-EX-003', 'Column selection', 'Click chips above table to hide/show fields', 'Table rebuilds with chosen columns only', ''),
    ('TC-EX-004', 'Pagination', 'Use Prev/Next', '25 rows/page; footer shows Page x of y', ''),
    ('TC-EX-005', 'Export view', 'Click Export CSV', 'File downloads containing exactly the searched/sorted/visible rows+columns', ''),
])

h2('3.3 Data Playground (/playground)')
test_table([
    ('ID', 'Operation', 'How', 'Result you should see', 'Status'),
    ('TC-PG-001', 'Filter rows', 'Type text in Filter box', 'Preview table shrinks to matches; original untouched (rawData intact)', ''),
    ('TC-PG-002', 'Sort', 'Choose numeric field + direction', 'Rows reorder by that metric', ''),
    ('TC-PG-003', 'Select columns', 'Ctrl-click multiple fields in Columns list', 'Preview shows only those columns', ''),
    ('TC-PG-004', 'Group + Aggregate', 'Switch to Aggregate tab; pick Group By=region, Field=sales_amount, Fn=AVG', 'One row per group with AVG(sales_amount) and record count, sorted desc', ''),
    ('TC-PG-005', 'Aggregate functions', 'Cycle SUM/AVG/COUNT/MIN/MAX', 'Value column recalculates each time; COUNT equals group size', ''),
    ('TC-PG-006', 'Non-destructive check', 'After manipulations, open Explorer', 'Full original dataset still present', ''),
])

h2('3.4 SQL Analytics (/sql)')
para('Engine: SQLite compiled to WebAssembly (SQL.js) running fully client-side; transactions table loaded from the active dataset.')
code("""-- Try in the editor after picking a preset:
SELECT region,
       SUM(sales_amount)                        AS revenue,
       ROUND(AVG(sales_amount),2)               AS avg_line_value,
       COUNT(DISTINCT customer_id)              AS buyers
FROM transactions
GROUP BY region
ORDER BY revenue DESC;

-- Drill: category -> subcategory Pareto
SELECT category, subcategory,
       SUM(sales_amount) AS rev,
       ROUND(100.0*SUM(sales_amount)/
             (SELECT SUM(sales_amount) FROM transactions),2) AS pct_of_total
FROM transactions
GROUP BY category, subcategory
ORDER BY rev DESC LIMIT 15;""")
test_table([
    ('ID', 'Objective', 'Steps', 'Expected Result', 'Status'),
    ('TC-SQ-001', 'DB bootstrap', 'Open /sql with data loaded', 'Status text: Table loaded: 32000 rows', ''),
    ('TC-SQ-002', 'Preset library', 'Click through all 12 presets', 'Each returns rows without error; Top Products returns exactly 10', ''),
    ('TC-SQ-003', 'Custom query', 'Run the SQL block above', 'Results grid renders; error cases (bad syntax) surface message in Error column instead of crashing', ''),
])

h2('3.5 Upload Your Own Data (/data-quality or /settings)')
bullet('Supported: .csv and .xlsx. Required columns: transaction_id, transaction_date, customer_id, sales_amount, product_id, category, quantity, unit_price.')
test_table([
    ('ID', 'Objective', 'Steps', 'Expected Result', 'Status'),
    ('TC-UP-001', 'CSV upload', 'Settings -> Upload Custom Dataset -> choose any CSV matching schema', 'Dataset name updates to file name; row count reflects file; charts recalc', ''),
    ('TC-UP-002', 'Missing required column', 'Upload CSV lacking sales_amount', 'Validation reports missing column clearly rather than silent wrong analytics', ''),
    ('TC-UP-003', 'Reload demo', 'Click Load Demo Dataset', 'Returns to 32,000-row baseline', ''),
])

# ---------- 4. DATA QUALITY ----------
h1('4. Data Quality Testing (use retail_sales_test.csv)')
para('The test dataset ships with 118 planted defects so every detector has a known target. Load it via Settings -> Upload (demo-data/retail_sales_test.csv), then Data Quality -> Run Quality Check.')

h2('4.1 Expected Detection Matrix')
test_table([
    ('Defect type', 'Planted count', 'Detector output (Data Quality Report)', 'Severity'),
    ('Missing values (various columns)', '30', 'Per-column "Missing <field>" entries; high severity for id/sales', 'high/medium'),
    ('Duplicate transaction IDs', '15', '"Duplicate Transactions" = 15', 'high'),
    ('Invalid dates (month 00/13, day 32)', '10', '"Invalid Dates" = 10', 'high'),
    ('Negative quantities', '8', '"Negative Quantities" = 8', 'high'),
    ('Zero prices', '5', '"Zero Prices" = 5', 'medium'),
    ('Invalid categories (typos)', '10', 'Surfaces as unexpected values in category groupings', 'medium'),
    ('Missing customer IDs', '5', '"Missing customer_id"', 'high'),
    ('Inconsistent states (NY vs New York...)', '10', 'State-level splits visible in geo aggregations', 'low'),
    ('Extreme price outliers (~50,000)', '5', '"Price Outliers" (>3 sigma rule)', 'medium'),
    ('Discounts >80%', '10', '"Unusually High Discounts"', 'low'),
    ('Wrong types ("N/A", "--" in numerics)', '10', 'Counted as missing/non-numeric in relevant checks', 'medium'),
])

h2('4.2 Cleaning Cycle')
test_table([
    ('ID', 'Objective', 'Steps', 'Expected Result', 'Status'),
    ('TC-DQ-001', 'Quality report', 'Run Quality Check on test file', 'Issue table lists detectors above; Valid Rows < Total Rows; counts reconcile with planted totals', ''),
    ('TC-DQ-002', 'Clean data', 'Click Clean Data', 'Removed = duplicates + invalid dates + negative qty + zero prices; before/after counts displayed (approx 2,015 -> fewer rows)', ''),
    ('TC-DQ-003', 'Idempotence', 'Run Quality Check again on cleaned set', 'High-severity issue counts drop to zero or near-zero', ''),
    ('TC-DQ-004', 'Demo unaffected', 'Return to Overview', 'Demo dataset still intact (manipulations never mutate source files)', ''),
])

# ---------- 5. EXPORTS ----------
h1('5. Export Testing')
test_table([
    ('ID', 'Export', 'Where', 'Verification', 'Status'),
    ('TC-EXP-001', 'CSV (rows)', 'Explorer -> Export CSV', 'Opens in Excel; row count equals filtered count; headers match selected columns', ''),
    ('TC-EXP-002', 'Excel', 'Settings -> Export as Excel', '.xlsx opens; sheet named "Data"; numeric columns are numeric', ''),
    ('TC-EXP-003', 'Report CSV', 'Reports -> Export CSV', 'Contains title/date/KPI/category/insight payload for chosen report type', ''),
    ('TC-EXP-004', 'Report Excel', 'Reports -> Export Excel', 'Same content in workbook form', ''),
    ('TC-EXP-005', 'PDF / Print', 'Reports -> Print / PDF', 'Print dialog opens; Save as PDF yields paginated report with tables', ''),
])

# ---------- 6. REGRESSION ----------
h1('6. Automated Regression (must pass before sign-off)')
code('npm run lint        # ESLint\nnpm run typecheck   # tsc --noEmit\nnpm run test        # Vitest (17 tests)\nnpm run build       # production build')

latest = [
    ('Lint', '0 errors', ''),
    ('Typecheck', '0 errors (strict mode)', ''),
    ('Unit tests', '17/17 passing (KPIs, periods, categories, RFM, stats, validation, cleaning, utils)', ''),
    ('Production build', '13 static routes compiled successfully', ''),
]
test_table([('Gate', 'Expected', 'Actual')] + latest)

h1('7. Known Limitations')
for lim in [
    'Filters persist per session only; no saved-filter presets yet.',
    'Date-range inputs are not exposed in the panel UI (dimension checkboxes only).',
    'PDF export uses browser print pipeline (no pixel-perfect template).',
    'Column resizing in Explorer is not implemented (selection + sorting are).',
    'SQL.js loads full dataset into memory; >500k rows may stress low-RAM clients.',
    'CLV module is roadmap (AOV/frequency groundwork exists in metrics).',
]:
    bullet(lim)

h1('8. Sign-off')
test_table([
    ('Role', 'Name', 'Signature', 'Date'),
    ('Tester', '', '', ''),
    ('Reviewer', '', '', ''),
])

os.makedirs('reports', exist_ok=True)
out = os.path.join('reports', 'RetailIQ_Manual_Testing_and_Data_Manipulation_Guide.docx')
doc.save(out)
print('Saved:', out)
