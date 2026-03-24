from flask import Flask, request, render_template, redirect, url_for
import pandas as pd
import calendar
import numpy as np

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        file = request.files['file']
        name=request.form['feature1']
        date=request.form['feature2']
        quantity=request.form['target']
        if file:
            data_path = './uploaded_data.csv'
            file.save(data_path)
            predictions_df = generate_predictions(data_path,name,date,quantity)
            predictions_df.to_csv("predicted_quantity.csv", index=False)
            return redirect(url_for('success'))
    return render_template('home.html')

@app.route('/success')
def success():
    return "Predictions saved to 'predicted_quantity.csv'"

def generate_predictions(data_path,name,date,quantity):
    data = pd.read_csv(data_path, encoding='latin1')
    data = data[[name, date, quantity]]
    data[date] = pd.to_datetime(data[date], errors='coerce', utc=True)    
    data['year'] = data[date].dt.year
    data['month'] = data[date].dt.month    
    monthly_data = data.groupby(['year', 'month', name])[quantity].sum().reset_index()
    month_data = list(calendar.month_name)[1:]


    predictions = {}
    for product in monthly_data[name].unique():
        monthly_avg = monthly_data[monthly_data[name] == product].groupby('month')[quantity].mean().reindex(range(1, 13))
        future_predictions = monthly_avg.values
        
        predictions[product] = future_predictions
    
    prediction_records = []
    for product, monthly_preds in predictions.items():
        for month_index, (month, qty) in enumerate(zip(month_data, monthly_preds)):
            rounded_qty = round(qty) if not np.isnan(qty) and qty >= 0 else 0
                    
            prediction_year = monthly_data['year'].max() + 1 + (month_index // 12) 
            prediction_records.append({
                'Product Name': product,
                'Year': prediction_year,
                'Month': month,
                'Predicted Orders': rounded_qty
            })

    return pd.DataFrame(prediction_records)

if __name__ == '__main__':
    app.run(debug=True)
