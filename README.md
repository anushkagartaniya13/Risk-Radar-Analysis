# Risk-Radar

A fraud detection and outlier analysis project that uses transaction and merchant data to identify anomalous card activity.

## Getting Started

1. Install dependencies:
   ```powershell
   & "c:\Portfolio projects\Risk-Radar\.venv\Scripts\python.exe" -m pip install -r requirements.txt
   ```
2. Run the analysis script:
   ```powershell
   & "c:\Portfolio projects\Risk-Radar\.venv\Scripts\python.exe" Starter_file\analysis.py
   ```

## Output

- `Starter_file/analysis_output/outliers_std.csv`
- `Starter_file/analysis_output/outliers_iqr.csv`
- `Starter_file/analysis_output/anomalies_std.html`
- `Starter_file/analysis_output/anomalies_iqr.html`

The script loads the CSV files from `Data/` and performs both standard deviation and IQR-based outlier detection.
