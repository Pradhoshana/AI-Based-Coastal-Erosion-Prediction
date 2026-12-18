from pathlib import Path

folder = Path("Tide_Data")
output = folder / "Chennai_Tide_Data_Quality_Report.md"

if not folder.exists():
    raise FileNotFoundError("Tide_Data folder not found.")

report = """# Chennai Tide Data Quality Assessment Report

## 1. Project Overview

**Dataset:** Chennai Tide Observations  
**Period covered:** January–March 2024  
**Master dataset:** Chennai_Tide_Master_2024_Jan_Mar.csv  
**Flagged dataset:** Chennai_Tide_Master_2024_Jan_Mar_Flagged.csv

This report consolidates the previously completed source verification,
duplicate analysis, timestamp-gap analysis, and measurement-quality reviews.

No original source measurements have been deleted or modified.

## 2. Source Data and Master Dataset Verification

| Metric | Result |
|---|---:|
| Original source rows | 15,969 |
| Unique master records | 14,905 |
| Duplicate rows removed during consolidation | 1,064 |
| Invalid timestamps | 0 |
| Conflicting duplicate timestamp groups | 0 |
| Missing measurement values in master | 0 |
| Duplicate timestamps remaining in master | 0 |

### Monthly verification

| Month | Source records | Master records | Matched | Missing | Extra | Mismatches | Result |
|---|---:|---:|---:|---:|---:|---:|---|
| January 2024 | 7,813 | 7,813 | 7,813 | 0 | 0 | 0 | PASS |
| February 2024 | 4,234 | 4,234 | 4,234 | 0 | 0 | 0 | PASS |
| March 2024 | 2,858 | 2,858 | 2,858 | 0 | 0 | 0 | PASS |
| **Total** | **14,905** | **14,905** | **14,905** | **0** | **0** | **0** | **PASS** |

All three months passed the source-to-master integrity verification.
No measurement mismatches were identified.

## 3. Duplicate Timestamp Assessment

- Duplicate timestamp groups identified in source files: 1,063.
- Additional duplicate rows removed during master consolidation: 1,064.
- Conflicting duplicate timestamp groups: 0.
- Duplicate timestamps remaining in the master dataset: 0.

All six measurement fields were checked for conflicting values:
- Level (m)
- RMS (m)
- Alert Level (m)
- Alert Value
- Forecast30 (m)
- Forecast300 (m)

No conflicting values were found among duplicate timestamp records.

## 4. Time Coverage and Missing Observation Periods

| Metric | Result |
|---|---:|
| First observation | 01 January 2024, 00:00 |
| Last observation | 31 March 2024, 05:35 |
| Median observation interval | 1 minute |
| Maximum observation gap | 13 days, 18 hours, 4 minutes |
| Gaps exceeding 5 minutes | 1,772 |
| Gaps exceeding 15 minutes | 493 |

The dataset contains substantial observation gaps. Therefore, it should not
be described as a continuous January–March time series.

Missing observations have not been artificially interpolated or fabricated.

## 5. Unusual Tide Level Assessment

A total of 90 records contain Level (m) = 20.0.

Neighbouring-record analysis found:
- 88 records had a previous Level below 2 m.
- 88 records had a next Level below 2 m.
- Some occurrences were isolated, while a small number occurred in adjacent pairs.

These records are flagged as suspicious sentinel candidates. They have
not been deleted or conclusively classified as sensor errors.

The flagged master dataset contains:
- Total records: 14,905
- Level 20 flagged records: 90
- Other records: 14,815

## 6. RMS Quality Assessment

Records with RMS (m) >= 1:

**877 records**

Episode analysis:
- Separate high-RMS episodes: 327
- Median episode size: 2 records
- Mean episode size: approximately 2.68 records
- Largest episode: 30 records

Some high-RMS periods persist across consecutive observations.
High RMS values are not always associated with Level = 20.

Therefore, RMS and unusual tide-level values are treated as separate
quality indicators.

High RMS values are screening candidates, not confirmed instrument failures.

## 7. Data Quality Interpretation

### Verified strengths
- All 14,905 unique source observations matched the master dataset.
- No source-to-master measurement mismatches were identified.
- No conflicting duplicate timestamp groups were found.
- The master dataset has no duplicate timestamps.
- The six measurement columns have no missing values.

### Limitations requiring attention
- Observation coverage is incomplete.
- Several long gaps occur between available source files.
- 90 unusual Level = 20 records require further investigation.
- 877 records have RMS values >= 1.
- High RMS episodes require separate interpretation.
- The available dataset does not establish continuous year-round coverage.

## 8. Geographic and Temporal Coverage Limitation

The current Tide_Data folder audit identified records for January, February,
and March 2024.

Matching April–December 2024 and 2025 tide files were not found in the
folder audit. This does not prove that such data do not exist elsewhere.

The current report therefore covers only the available January–March 2024
dataset.

## 9. Methodological Notes

1. Original source files are preserved.
2. Duplicate timestamps were consolidated after checking for conflicting
   measurement values.
3. Unusual values are flagged rather than automatically deleted.
4. Missing observations are not replaced with fabricated values.
5. Data integrity verification is distinct from sensor accuracy validation.
6. Tide observations alone cannot establish that tides caused coastal erosion.

## 10. Existing Supporting Audit Files

The following previously generated files support this assessment:

- Chennai_Tide_Master_2024_Jan_Mar.csv
- Chennai_Tide_Master_2024_Jan_Mar_Flagged.csv
- Tide_Source_File_Summary.csv
- Source_File_Overlap_Audit.csv
- Jan_Mar_Verification_Summary.csv
- Jan_Mar_Source_Master_Final_Verification.csv
- Tide_Time_Gap_Report.csv
- Tide_High_Level_Review.csv
- Tide_High_RMS_Review.csv
- Tide_High_RMS_Neighbour_Audit.csv
- Tide_High_RMS_Episodes.csv
- Tide_Feb12_13_Detailed_Review.csv
- January_Source_Master_Verification.csv
- February_Source_Master_Verification.csv

These files are referenced as existing supporting audit outputs;
this report-generation script does not rerun their analyses.

## 11. Overall Conclusion

The January–March 2024 Chennai tide master dataset passed source-to-master
integrity verification with 14,905 of 14,905 unique records matched.

However, successful integrity verification does not mean every measurement
is physically valid or that the dataset is continuous.

Time gaps, unusual tide-level values, and high-RMS episodes remain documented
quality limitations. The dataset should be used with these limitations
clearly stated in subsequent analysis and visualisation.

**Assessment status:** Source-to-master integrity verification PASSED.
**Data quality status:** Requires cautious interpretation due to gaps and
suspicious measurement candidates.
"""

output.write_text(report, encoding="utf-8")

print("=" * 60)
print("CONSOLIDATED TIDE DATA QUALITY REPORT CREATED")
print("=" * 60)
print(f"File: {output.resolve()}")
print(f"Size: {output.stat().st_size:,} bytes")
print("\nSupporting audit files:")
supporting = [
    "Tide_Source_File_Summary.csv",
    "Source_File_Overlap_Audit.csv",
    "Jan_Mar_Verification_Summary.csv",
    "Jan_Mar_Source_Master_Final_Verification.csv",
    "Tide_Time_Gap_Report.csv",
    "Tide_High_Level_Review.csv",
    "Tide_High_RMS_Review.csv",
    "Tide_High_RMS_Neighbour_Audit.csv",
    "Tide_High_RMS_Episodes.csv",
    "Tide_Feb12_13_Detailed_Review.csv",
    "January_Source_Master_Verification.csv",
    "February_Source_Master_Verification.csv",
]
for name in supporting:
    status = "FOUND" if (folder / name).exists() else "NOT FOUND"
    print(f"{status}: {name}")

print("\nReport generation completed. No source data was changed.")
