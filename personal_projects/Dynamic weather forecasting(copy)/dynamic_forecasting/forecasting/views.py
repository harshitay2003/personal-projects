from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.conf import settings
import pandas as pd
import google.generativeai as genai
from prophet import Prophet
import os
import json

genai.configure(api_key=settings.GEMINI_API_KEY)

data_df = None

@csrf_exempt
def home_view(request):
    return render(request,'index.html')


@csrf_exempt
def upload_file(request):
    print("upload file")
    global data_df

    if request.method == 'POST' and request.FILES.get('file'):
        file = request.FILES['file']
        data_df = pd.read_csv(file)


        csv_text = data_df.to_csv(index=False)
        dataset_path = os.path.join(settings.BASE_DIR, "dataset_text.txt")
        with open(dataset_path, "w", encoding="utf-8") as f:
            f.write(csv_text)

        return JsonResponse({
            "status": "uploaded",
            "columns": list(data_df.columns),
            "rows": len(data_df)
        })

    return JsonResponse({"error": "Invalid request"}, status=400)


@csrf_exempt
def ask(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            question = data.get('question')
            answer = get_answer(question)
            return JsonResponse({"answer": answer})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method"}, status=400)


def get_answer(question):
    dataset_path = os.path.join(settings.BASE_DIR, "dataset_text.txt")
    try:
        with open(dataset_path, "r", encoding="utf-8") as f:
            full_csv_text = f.read()
    except FileNotFoundError:
        return "Dataset file not found. Please upload the CSV again."

    prompt = f"""
You are a data analyst. Analyze the following CSV data and return only the final answer in simple human-readable form.

CSV Data (first 100 rows):
{full_csv_text[:100000]}  # Limit content size if needed

Question:
{question}

⚠️ IMPORTANT: DO NOT return code or explanations. Just give the direct answer.
"""
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)
    return response.text.strip()


@csrf_exempt
def forecast(request):
    global data_df

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            date_col = data.get('date_col')
            value_col = data.get('value_col')
            periods = int(data.get('periods'))
            freq = data.get('freq', 'monthly')

            allowed_freqs = {'daily': 'D', 'weekly': 'W', 'monthly': 'M'}
            freq_value = allowed_freqs.get(freq.lower(), 'M')

            df = data_df[[date_col, value_col]].rename(columns={date_col: 'ds', value_col: 'y'})
            df['ds'] = pd.to_datetime(df['ds'])

            model = Prophet()
            model.fit(df)

            future = model.make_future_dataframe(periods=periods, freq=freq_value)
            forecast = model.predict(future)
            result = forecast[['ds', 'yhat']].tail(periods).to_dict(orient='records')

            return JsonResponse(result, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method"}, status=400)
