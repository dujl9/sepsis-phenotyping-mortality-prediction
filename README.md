# Code for Review

Manuscript: Decoding Sepsis Heterogeneity: Deep Learning Phenotyping and Targeted Mortality Prediction for the Highest-Risk Subpopulation

## Files

- `sepsis_phenotyping_and_mortality_prediction.ipynb`: analysis notebook used for unsupervised sepsis phenotyping, phenotype validation, survival analysis, mortality prediction, SHAP interpretation, and figure/table generation.
- `make_final_figures.py`: utility script that assembles generated figure panels into final transparent-background manuscript figures.
- `requirements.txt`: Python package requirements.

## Data Access

This study uses the publicly available MIMIC-IV database on PhysioNet. The raw MIMIC-IV data are not redistributed in this repository because access is governed by PhysioNet data-use requirements.

To reproduce the analysis, users should:

1. Obtain authorized access to MIMIC-IV through PhysioNet.
2. Generate the cleaned analysis table described in the manuscript, or place the cleaned table used by the notebook in the working data directory.
3. Update the `out_dir` variable in the notebook to the local data/output directory.
4. Run the notebook cells sequentially.
5. Run `python make_final_figures.py` after the figure panels are available to assemble the final transparent manuscript figures.

## Expected Main Input

The notebook expects a cleaned sepsis analysis file named:

`脓毒症数据清洗.xlsx`

This file is derived from MIMIC-IV according to the cohort definition and preprocessing steps described in the manuscript. It is not included because it is derived from credentialed MIMIC-IV data.

## Expected Outputs

The notebook generates the main and supplementary tables, cluster labels, model performance outputs, and figures used in the manuscript, including:

- `e_Table_1_Baseline_Characteristics.xlsx`
- `e_Table_2_Clustering_Performance.xlsx`
- `e_Table_3_Clustering_Stability.xlsx`
- `Table_1_Stepwise_Cox.xlsx`
- `Table_2_Cluster_Prediction.xlsx`
- `Table_3_Model_Comparison.xlsx`
- Figure panels for clustering, survival analysis, model performance, calibration, decision curve analysis, and SHAP interpretation.
- Final assembled transparent figures named `Figure_1_final_transparent.png` through `Figure_7_final_transparent.png`.

## Review Access

The code should be deposited in a public repository or archive that permits anonymous access without login, password, or collection of reviewer personal information. Suitable options include a public GitHub repository, OSF public project, or Zenodo record.
