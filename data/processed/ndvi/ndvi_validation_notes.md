# NDVI Dataset Validation Report

## 1. Dataset Information

- Study regions: Rajasthan and Gujarat
- Number of districts: 57
- Time period: 2019–2023
- Total records: 3,420
- Original files: 15 seasonal CSV files
- Final dataset: `ndvi_2019_2023.csv`

## 2. Selected Columns

The combined dataset contains:

- `state`
- `district`
- `year`
- `month`
- `ndvi`

The original `mean` column represents the NDVI value and was renamed to `ndvi`.

## 3. Coverage Validation

- All 57 districts are represented.
- All 12 months are represented for every year.
- Each district has 60 records (12 months × 5 years).
- Each year contains 684 records.
- Total records: 3,420.

## 4. Duplicate Validation

- Duplicate district-month records: 0.
- Each state, district, year and month combination is unique.

## 5. Missing Value Analysis

- Total missing NDVI values: 296.
- Records with available NDVI: 3,124.
- Gujarat missing values: 197.
- Rajasthan missing values: 99.

### Missing values by month

- June: 5
- July: 95
- August: 141
- September: 55

No missing values were found from January to May or October to December.

## 6. Image Count Investigation

Average image count:

- NDVI available: 595.18.
- NDVI missing: 112.87.

The records with missing NDVI generally have lower image counts. This indicates an association between image availability and NDVI missingness. The exact cause has not yet been established.

## 7. Data Cleaning Decisions

- Original NDVI files are preserved.
- All 3,420 records are retained.
- Missing NDVI values are preserved as NaN.
- Missing values are not replaced with zero.
- No rows are deleted because of missing NDVI.
- Imputation strategy is deferred until further analysis.

## 8. Current Status

Structural validation, coverage validation, duplicate checking, missing-value investigation and image-count analysis are completed.

The dataset is prepared for further preprocessing and integration with the locust and weather datasets.
