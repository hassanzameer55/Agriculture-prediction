# User Manual

## 1. Start the Application

Install dependencies, generate sample data, train the model, and run:

```bash
python run_app.py
```

## 2. Upload Dataset

Open the Data Upload tab and choose a CSV file. The application validates required columns, removes duplicates, normalizes column names, and previews the records.

## 3. Train Models

Use the Dashboard tab and click Train / Retrain Models. This trains Decision Tree, KNN, and Linear Regression models and saves them as a single joblib bundle.

## 4. Run Prediction

Open the Prediction tab, enter farm conditions, and click Run Unified Prediction. The output includes crop health, yield forecast, nearest farms, explanations, and recommendations.

## 5. Generate Analytics

Open the Analytics tab and click Generate Analytics Visualizations. Charts are saved in `outputs/plots`.

## 6. Generate Reports

After a prediction, open the Reports tab and generate PDF or CSV reports. Files are saved in `outputs/reports`.
