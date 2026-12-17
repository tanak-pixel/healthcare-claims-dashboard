# Healthcare Cost and Utilization Dashboard

**Why did inpatient payments fall when the average claim became more expensive?** In this synthetic Medicare sample, payments fell 3.6% from 2008 to 2009. Claim volume dropped from 27,475 to 25,260 (−8.1%), while average payment rose from $9,265.19 to $9,714.98 (+4.9%). Fewer claims accounted for the decline in spending.

The Power BI dashboard lets you select a year and compare monthly claim counts with average payments. For a quick look, download the repository and open [Dashboard.html](Dashboard.html) in a browser. It includes annual totals and expandable monthly detail without requiring Power BI or SQL Server.

## Results

| Claim end year | Inpatient claims | Members with claims | Total paid | Average paid per claim |
|---|---:|---:|---:|---:|
| 2008 | 27,475 | 15,740 | $254,560,980 | $9,265.19 |
| 2009 | 25,260 | 18,806 | $245,400,370 | $9,714.98 |
| 2010 | 13,902 | 11,958 | $136,809,130 | $9,840.97 |
| **All years** | **66,637** | **37,752** | **$636,770,480** | **$9,555.81** |

Members are counted once per selected period. Someone with claims in two years appears in both annual rows and only once in the all-years total. Average paid per claim is total claim payments divided by claim count, including zero-payment claims.

## Data and analysis

The source is the Centers for Medicare & Medicaid Services **2008–2010 Medicare DE-SynPUF, Sample 1, Inpatient Claims** file. The records are synthetic and intended for training and software development. These findings describe this sample. [CMS data and documentation](https://www.cms.gov/data-research/statistics-trends-and-reports/medicare-claims-synthetic-public-use-files/cms-2008-2010-data-entrepreneurs-synthetic-public-use-file-de-synpuf/de10-sample-1)

- **Python** groups 66,773 source rows by beneficiary ID and claim ID. It retains dated, single-segment claims and writes 136 rows from 68 multi-segment claims to a separate review file. Those claims had payment values on second segments with missing end dates. Setting them aside keeps the reporting-period assignment explicit. [Preparation script](prepare_claims.py)
- **SQL Server** stores one row per included claim. The monthly query groups by claim end date and calculates claim count, distinct members, total paid, and average paid per claim. [Monthly analysis](monthly_inpatient_metrics.sql)
- **Power BI and DAX** recalculate the four measures for the selected year. The all-years totals were reconciled against Python and SQL Server. Selecting 2009 was also verified to return 25,260 claims and $245,400,370 paid. [Power BI project](ClaimsDashboard.pbip)

## Reproduce the dashboard

### 1. Prepare the claims

From the repository root, run the following in a terminal with Python 3 installed. The script uses the Python standard library.

```powershell
python prepare_claims.py
```

The input is `data/DE1_0_2008_to_2010_Inpatient_Claims_Sample_1.csv`. The script regenerates `data/inpatient_claims_clean.csv` and `data/claims_to_review.csv`.

### 2. Load the data into SQL Server

On Windows, connect to `(localdb)\MSSQLLocalDB` in SQL Server Management Studio using Windows Authentication. For a fresh setup, run the script below in a new query window. Replace the example CSV path with its full path on your computer. The load runs in a transaction and checks the totals before committing. If the table already exists, skip the load and run the verification query in step 3.

```sql
USE master;
GO
IF DB_ID(N'HealthcareAnalytics') IS NULL
    CREATE DATABASE HealthcareAnalytics;
GO
USE HealthcareAnalytics;
GO
SET XACT_ABORT ON;
BEGIN TRANSACTION;

CREATE TABLE dbo.inpatient_claims (
    member_id      varchar(32)   NOT NULL,
    claim_id       varchar(32)   NOT NULL,
    claim_end_date date          NOT NULL,
    paid_amount    decimal(18,2) NOT NULL,
    PRIMARY KEY (member_id, claim_id)
);

BULK INSERT dbo.inpatient_claims
FROM 'C:\path\to\healthcare-claims-dashboard\data\inpatient_claims_clean.csv'
WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0a');

IF (SELECT COUNT(*) FROM dbo.inpatient_claims) <> 66637
    OR (SELECT COUNT(DISTINCT member_id) FROM dbo.inpatient_claims) <> 37752
    OR (SELECT SUM(paid_amount) FROM dbo.inpatient_claims) <> 636770480.00
    THROW 50001, 'Imported data does not match the expected cohort.', 1;

COMMIT;
```

### 3. Verify and explore

Run this query and compare the results with the **All years** row above.

```sql
SELECT COUNT(*) AS claims,
       COUNT(DISTINCT member_id) AS members_with_claims,
       SUM(paid_amount) AS total_paid,
       CAST(AVG(paid_amount) AS decimal(18,2)) AS average_paid_per_claim
FROM HealthcareAnalytics.dbo.inpatient_claims;
```

Open `ClaimsDashboard.pbip` in Power BI Desktop and choose **Home → Refresh**. Keep `ClaimsDashboard.Report/` and `Inpatient.SemanticModel/` beside the project file. The model connects to the local `HealthcareAnalytics` database. Select **2009** in the year filter to reproduce the comparison, then clear the selection to restore the full sample.
