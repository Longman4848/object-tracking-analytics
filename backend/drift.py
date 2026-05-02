from evidently import Report
from evidently.presets import DataDriftPreset
import pandas as pd

def detect_drift(reference, current):
    report = Report(metrics=[DataDriftPreset()])
    report.run(
        reference_data=pd.DataFrame(reference),
        current_data=pd.DataFrame(current)
    )
    report.save_html("drift_report.html")