# Assignment: Data Cleaning GUI Application

## Background

According to industry experts (AIs), "programmers" spend a lot of time doing something called **"data cleaning"**.

**Data cleaning is the process of detecting and correcting errors, inconsistencies, and inaccuracies in a dataset to make it suitable for analysis or use.** It involves identifying problems such as:
- Missing values
- Duplicate records
- Formatting inconsistencies
- Invalid entries
- Outliers

Then resolving them through correction, standardization, or removal.

## Why Data Cleaning is Needed

Raw data collected from the real world is **almost never perfect**. It arrives from multiple sources — web forms, manual entry, automated sensors, database exports, third-party feeds — each with its own quirks, conventions, and failure modes.

### Consequences of skipping data cleaning:
- **Inaccurate analysis** - If salaries include stray dollar signs or ages include impossible values, any calculation built on that data (averages, totals, trends) will be wrong. *Garbage in, garbage out.*
- **Broken code** - A function that expects a number will crash or produce nonsense when it encounters a blank cell or a string like `$48,500.00`. Real pipelines must anticipate and handle these situations.
- **Misleading conclusions** - Duplicate rows inflate counts. Missing data skews distributions. Inconsistent categories (`HR`, `hr`, `Human Resources`) make the same group look like three different ones.
- **Poor decisions** - Business decisions, research findings, and machine learning models are all only as trustworthy as the data underneath them. A model trained on dirty data learns the errors, not the reality.
- **Compliance and legal risk** - In regulated industries (healthcare, finance, education), inaccurate records can result in audit failures, reporting violations, or privacy breaches.

> Studies consistently estimate that **data professionals spend 60–80% of their time on data preparation and cleaning** rather than on analysis itself, which is why it is considered one of the most essential and foundational skills in any data-related field.

---

## Assignment Task

For the following data file: `employee_data_raw.csv`

**Use AI to develop a GUI app that:**
1. Reads in the employee data file
2. Flags and displays those records that need attention
3. Allows you to correct any problems
4. Saves these changes to the original file
5. Allows you to search on specific issues (e.g., duplicate records)
6. After cleaning, writes remaining records that can't be cleaned by you to another file to be sent to someone else for further processing

---

## Process Requirements

**Follow this workflow:**
1. Look at the data and decide what potential issues could be present in the data file
2. Fill out the **Program Specification Document**
3. Design a GUI (optional, but it would look good in your portfolio)
4. Feed the AI your first prompt (and the data file, for reference - the AI is not to clean the data; *your* app is!)
5. Test the output from the AI
6. Determine where improvements need to be made
7. Give the AI another prompt

**Documentation Requirements:**
- Record everything in **CherryTree**
- Turn in the exported PDF of the node for this app, making sure your name is in the filename
- Upload each of your "test" files
- Upload the file containing the final cleaned data

> **Professional Note**: You should think like a professional. You shouldn't turn in anything to me that you wouldn't give to a real-world "boss". This type of app in your portfolio could be what gets you that interview and a good job.

---

## Testing Best Practices

**After further thought, you could also ask your AI to give you a count of all the data issues in the above data file**, then use those numbers to test your app.

- Testing will be a big part of your job
- Note the use of AI to develop test files
- Be sure to include the **"count" from the AI** in your documentation, for:
  - Both the actual data file
  - Your test files
- Include a few lines of the data file showing its format and what certain issues looked like

> **Remember**: Document, document, document. Your future reputation might depend on your documentation.
