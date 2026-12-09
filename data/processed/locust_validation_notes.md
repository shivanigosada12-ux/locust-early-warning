# Locust Dataset Validation Report

## 1. Dataset Information

- Dataset: India_Locust_ML.csv
- Original records: 4,254
- Columns: 7
- Years: 1985–2020
- Regions: 6
- Missing values: None

## 2. Dataset Provenance

- Compared with LocustLensFinalDataset.csv.
- The India subset contains 4,254 records.
- All seven columns and records match after converting
  yes/no labels to 1/0.

## 3. Duplicate Analysis

- Original records: 4,254
- Distinct records after exact deduplication: 2,876
- Extra duplicate copies: 1,378
- All duplicate-involved rows have LOCUSTPRESENT = 1.
- Most duplicates occur in Rajasthan during 2019–2020.
- The original source contains these repeated records.
- Their cause is not conclusively established.

## 4. Environmental Variables

- PPT: Precipitation (mm)
- TMAX: Maximum temperature (°C)
- SOILMOISTURE: Volumetric water content (VWC)
- Soil-moisture numerical scale needs clarification.
- No environmental values have been deleted or capped.

## 5. Label Information

- LOCUSTPRESENT = 1: Locust present.
- LOCUSTPRESENT = 0: No reported attack.
- Negative labels should not automatically be interpreted
  as field-verified absence.

## 6. Current Cleaning Decision

- Preserve the original dataset.
- Preserve the deduplicated dataset separately.
- Treat deduplication as provisional.
- Do not finalize model training until duplicate handling
  and label-generation limitations are documented.
