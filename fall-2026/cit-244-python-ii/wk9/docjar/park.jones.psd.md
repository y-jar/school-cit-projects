# Product Specification Document: Auto Sales Decision Support System (ASDSS)

## 1. Project Overview
The Auto Sales Decision Support System (ASDSS) is a localized, portable decision-support tool designed for regional auto dealership management. The system provides actionable data insights-including inventory planning, performance comparison, seasonal trends, and forecasting-to assist management in optimizing dealership operations.

The core objective is to transform raw sales data into a high-contrast, interactive dashboard that facilitates rapid, data-driven decision-making.

## 2. Functional Specifications

### 2.1 Data Ingestion Engine
The system shall provide a robust mechanism for importing sales data via CSV files.
* **Inbound Data Format:** CSV with columns: `Year`, `Month`, `Location`, `Model`, `Units_Sold`.
* **Import Logic:**
    * **Append Mode (Default):** New records are added to the existing SQLite database. 
    * **Duplicate Detection:** A composite unique key is defined as `(Year, Month, Location, Model)`. If an incoming record matches an existing key, it is skipped by default.
    * **Overwrite Option:** Users may select an "Overwrite existing" checkbox to update existing records with new values.
    * **Replace All:** A "Replace All" function is provided to wipe the current database and perform a fresh reload from the provided file.
* **Data Validation & Integrity:**
    * All rows must be validated before ingestion.
    * **Rejection Criteria:** Missing fields, non-numeric `Units_Sold`, or `Month` values outside the range 1–12.
    * **Import Summary:** Upon completion, the system shall display a summary: `Rows Added`, `Rows Skipped (Duplicates)`, and `Rows Rejected (Invalid)`.

### 2.2 Analytical Engine
The engine derives insights using interpretable mathematical models rather than black-box machine learning.
* **Sales Forecasting:**
    * **3-Month SMA:** A short-term Simple Moving Average to capture immediate shifts.
    * **12-Month SMA:** A long-term SMA to capture annual seasonality (e.g., spring/summer peaks).
    * **Trend Projection:** A linear least-squares regression line to indicate the long-term direction of sales.
    * **Visualization:** Forecasts are rendered as a dashed line, labeled with the historical window used (e.g., "based on N months of history").
* **Trend Granularity:**
    * Users can toggle views between **Monthly** (default), **Quarterly**, and **Yearly** aggregations.
    * A date-range filter allows for specific period analysis.
* **Ranking Logic:**
    * **Primary Metric:** `Total Units Sold` (to measure volume/revenue).
    * **Secondary Metric:** `Average Units per Month` (to ensure fairness across timeframes).

### 2.3 Data Health Module
A dedicated panel shall monitor the integrity of the dataset, displaying:
* **Record Count:** Total number of active rows.
* **Temporal Coverage:** The start and end date range covered by the data.
* **Completeness Check:** Identification of any missing months per unique `(Location, Model)` combination.
* **Outlier Detection:** Flags any record where `Units_Sold` is $> 3\sigma$ (three standard deviations) from the historical average of that specific **(Location, Model) pair**.

## 3. System Architecture

### 3.1 Technical Stack
* **Backend:** Python 3.x with **Flask** for the web server and routing.
* **Data Processing:** **Pandas** for CSV parsing/aggregation and **NumPy** for mathematical forecasting.
* **Database:** **SQLite** (single-file, local storage).
* **Frontend:** HTML5, CSS3 (High-Contrast theme), and **Chart.js** for interactive visualizations.
* **Portability:** The application is self-contained. All logic, data, and static assets reside within a single directory.

### 3.2 Database Schema
The SQLite database shall consist of a single table, `sales_records`, with the following structure:
| Column | Data Type | Constraints |
| :--- | :--- | :--- |
| `year` | INTEGER | NOT NULL |
| `month` | INTEGER | NOT NULL (1-12) |
| `location` | TEXT | NOT NULL |
| `model` | TEXT | NOT NULL |
| `units_sold` | INTEGER | NOT NULL |

* **Composite Primary Key:** `(year, month, location, model)`

## 4. User Interface (UI) Design

### 4.1 Layout & Navigation
* **Navigation Style:** A persistent **Sidebar Navigation** menu is used for scalability.
* **Menu Items:**
    1. **Dashboard:** Main interactive overview.
    2. **Regional Performance:** Location/Model comparisons.
    3. **Forecaster:** Trend and projection views.
    4. **Top Models/Locations:** Ranking views.
    5. **Data Health:** Integrity and outlier reports.
    6. **Data Management:** Import and DB maintenance.
* **Visual Theme:** A clean, high-contrast professional theme suitable for presentations/meetings.

### 4.2 Interactive Dashboard Features
The dashboard is inherently dynamic.
* **Global Filters:** Dropdowns for `Location` (All + specific), `Model` (All + specific), and `Year Range`.
* **Dynamic Updates:** All charts and statistical cards must update immediately upon filter change.
* **Export Module:**
    * **Data Export:** Export the currently filtered view as a `.csv` file.
    * **Visual Export:** Export the current chart view as a `.png` image.

## 5. Verification & Validation (Test Plan)

### 5.1 Core Functionality Tests
* **Import Integrity Test:** Verify that a complete dataset results in exactly 1,650 rows (for the 5 locations × 5 models × 66 month schema).
* **Data Accuracy Test (Known Values):**
    * Query `Lexington, F-Series, Jan 2021` $\rightarrow$ Expected: `53`.
    * Verify tooltip/chart matches query result.
* **Outlier Detection Test:**
    * **Synthetic Test:** Manually insert a record with an extreme `Units_Sold` value (e.g., 100) for a specific `(Location, Model)` and verify the Data Health panel flags it as an outlier.
* **Seasonality Test:** Aggregate sales by month-of-year across the entire dataset; confirm a visible peak in Spring/Summer.

### 5.2 Logic & UI Tests
* **Filter Test:** Select "Lexington" and verify that all charts only reflect Lexington's data.
* **Forecast Sanity Test:** Verify that the forecast line follows the existing trend and is not a flat line.
* **Ranking Test:** Verify that "Lexington, F-Series" correctly appears at the top of the volume ranking.
* **Export Test:** Verify that both CSV and PNG exports are generated with the correct filtered data.

