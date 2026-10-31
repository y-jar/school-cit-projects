## Models
**im gonna be trying to use local models(trying a new thing) it will be:**
- gemma-4-26B-A4B-it-GGUF:UD-Q3_K_MOllama local (planing)
- Qwen3-14B-GGUF:Q4_K_M local (building)

thoughts:
- maybe a app bout buying or selling flying car gyros? seems like a fun thing. which makes sense for the data columns: year, month, location, model, US
- the year date seems to be fititng in this as i dont need to worry about post year data.
- sold column makes sense.
- maybe add it as a webinterface(via browser)
- searches data via looking at a server db

## light brainstorm

possible app/service:
- Auto part sales dashboard(APSD): visualizes monthly sales trends, top-performing locations, and most popular models. (maybe projections)
  Menu(stats):
  - Regional Performance Tracker
  - sales forcaster
  - models with the most sales
  - top preforming locations
  - trends
  Menu(database):
  - import new csv file?
  - reconnect?
  - considering this makes me think it should be more portable. but in this sinario i could never know if a server is involved that would hold such data. so i guess i should assume i should set it as a portable app or sometyhing..

<!--did some thinking, i think i can plan out the psd, and ill have the model to read this and then write it out.-->

## psd plan

plan for psd:
core:
- this should be a web frontend app for an auto dealership co. 
- the dataset comevers five locals
- 5 models
- TONs of combos. have to account of veriablilty and flexability
data:
- Import Data: append with duplicate detection. composite key uising base column rows. adding also a replace all button for a clean reload
- dataintegrity: validate on import, reject rows with missing fields, non-numeric units_sold, or months outside 1-12, show a summery after import(added, skipped, rejected)
analytical logic:
- Forcasting: 3-month and 12-month simple moving averages pluys a linualr squares least squares trend rojection. The data has clear seasonality (spring/summer peaks), so the 12-month SMA captures the annual cycle and the linear trend gives direction, which seems clean.
- Trending: Monthly / Quarterly / Yearly toggle, plus a date-range filter. Monthly default; quarterly/yearly for big-picture direction.
- Ranking Logic: Total Units Sold as primary (that's what drives revenue). Show average units per month as a secondary column for fairness across locations/models with different record counts. i shouldnt rank by average alone(reviewed via a ai per class instuctions:deepseek model(trying diffrent ones)).
UI:
- interactive dashboard: Dropdowns for Location (All + each), Model (All + each), and year range; all charts update on selection. A static dashboard can't answer "how is Lexington doing vs Georgetown?" without a rebuild.
- Sidebar navigation: The menu list (Regional Performance, Forecaster, Top Models, Top Locations, Trends, Import/DB) is probibly long enough that a sidebar is clearer and scales better(plus who doesnt like sidebars). we can Use my nueon app gruvbox theme:
Token	Hex
--bg	#262220
--panel	#2f2a26
--faint	#3a342e
--border	#4a423a
--text	#e2d8c8
--muted	#9e9484
--accent	#c4945c
Techinical Stack:
- Flask + sqlite + chart.js: pandas for csv parsing/aggression,numpu for the trend math.  Using chart.js for line/bar/charts. Keeps the app portable. 
- data health panel: record count, date range, missing months per location/model, and outlier flags e.g: >3 std dev from model avrage.
- Export: csv of the current view, whole data, etc.. plus a png option for people who want to share a more readable format for buisnesses*.
Extras:
- in test, current dataset should be 1650 rows for the import test.
- Known test value: Lexington, F-Series, Jan 2021 = 53 units
- test outlier: Maysville, Mustang, Sep 2021 = 1 unit
- Season test: aggregate by month-of-year across all rows; expect a spring/summer peak. The Trends view should make it visible. :0
- include a test plan: import test, filter test, forecast sanity test (forecast line continues the trend, not flat), ranking test (Lexington F-Series should top the list), export test.

<!--i kinda gave up on the notion of the app being specific on the type of buisness of the "boss" the app is the focus, not the interpritation of the buisness.-->

## build plan
<!--I want to try out again python env, ive been using nix too much haha though it is cleaner..-->

#### Setup
1. build: set up git, setup python venv and source it.
2. pip install flask pandas numpy
3. freeze reqs
file layout:
```bash
ford-dealer-app/
  app.py
  build_db.py
  data/sales.csv      # the csvS will be here
  dealer.db      # generated, add to .gitignore
  templates/  (base.html, dashboard.html, import.html, health.html) # learned from webpage dev, we love templation
  static/  (js/app.js, css/style.css, vendor/chart.umd.min.js)
  tests/test_queries.py # ai  will mostly interact with this, i will be reading it.
  screenshots/ # will be used for the pain output pdf
  session-log/  # every prompt + model reply, one file per exchange
```

#### Data layer (backend + db setup)

#### Flask Frame

#### API endpoints.. will be hard//

#### Frontend charts

#### Import UI

#### Data health + my export

#### Test run and packaging.

`>>` moved over to a diff file so i can paste it rapidly to the local model, i hear they struggle more.


I tweaks the build plan so the model can go and just jump into it with all the tool reqs they need.
