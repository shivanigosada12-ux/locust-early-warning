# GLAD42 Dataset Source Verification Report

## 1. Original Dataset Source
- Dataset: GLAD42 (Global Locust Attack Dataset for 42 Countries)
- Original file: LocustLensFinalDataset.csv
- Source: GLAD42 published dataset
- Original dataset records: 79,528

## 2. Indian Subset
- File: India_Locust_ML.csv
- Total records: 4,254
- Regions: Rajasthan, Gujarat, Uttar Pradesh, Punjab, Madhya Pradesh, Haryana
- Coverage: 1985–2020

## 3. Label Distribution
- Locust present (yes / 1): 3,075
- Locust not reported (no / 0): 1,179

## 4. Verification Method
The Indian subset was extracted from the original GLAD42 dataset using COUNTRYNAME = India.

The LOCUSTPRESENT labels were converted:
- yes → 1
- no → 0

All seven columns were compared using exact record-level comparison, including duplicate frequencies.

## 5. Verification Results
- Exact records match: True
- Records missing from GLAD42: 0
- Extra records in GLAD42 India subset: 0

## 6. Conclusion
The India_Locust_ML.csv dataset is an exact match to the Indian subset of the original GLAD42 dataset after label conversion.

Dataset provenance is verified.
