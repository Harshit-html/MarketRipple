from django.http import JsonResponse
from django.views import View
from django.shortcuts import render
import google.generativeai as genai

from .data_service import get_correlation_data, get_graph_data, calculate_shock, ALL_TICKERS

genai.configure(api_key="YOUR_API_KEY_HERE")


class CorrelationMatrixView(View):
    def get(self, request):
        tickers_param = request.GET.get("tickers", "")
        days_param = request.GET.get("days", "180")

        if tickers_param:
            tickers = [t.strip().upper() for t in tickers_param.split(",") if t.strip()]
        else:
            tickers = ALL_TICKERS

        try:
            period_days = int(days_param)
        except ValueError:
            return JsonResponse({"error": "days must be an integer."}, status=400)

        try:
            data = get_correlation_data(tickers=tickers, period_days=period_days)
        except RuntimeError as exc:
            return JsonResponse({"error": str(exc)}, status=502)
        except Exception as exc:
            return JsonResponse({"error": "Unexpected error.", "detail": str(exc)}, status=500)

        return JsonResponse(data)


class GraphDataView(View):
    def get(self, request):
        try:
            data = get_graph_data()
        except RuntimeError as exc:
            return JsonResponse({"error": str(exc)}, status=502)
        except Exception as exc:
            return JsonResponse({"error": "Unexpected error.", "detail": str(exc)}, status=500)

        return JsonResponse(data)


class ShockView(View):
    def get(self, request):
        ticker = request.GET.get("ticker", "BTC-USD")
        drop = request.GET.get("drop", "10")

        try:
            drop = float(drop)
        except ValueError:
            return JsonResponse({"error": "drop must be a number"}, status=400)

        try:
            data = calculate_shock(ticker, drop)
        except RuntimeError as exc:
            return JsonResponse({"error": str(exc)}, status=502)
        except Exception as exc:
            return JsonResponse({"error": "Unexpected error.", "detail": str(exc)}, status=500)

        return JsonResponse(data)


class NetworkPageView(View):
    def get(self, request):
        return render(request, 'network/index.html')


class AIAnalysisView(View):
    def get(self, request):
        ticker = request.GET.get("ticker", "BTC-USD")
        drop = request.GET.get("drop", "10")
        ripples = request.GET.get("ripples", "")

        model = genai.GenerativeModel("gemini-2.5-flash")

        prompt = f"""
        {ticker} just dropped {drop}%. Here are the ripple effects on other assets:
        {ripples}

        Explain the systemic risk of this crash in exactly 3 bullet points.
        Be concise, use financial language, and focus on real market connections.
        """

        response = model.generate_content(prompt)
        return JsonResponse({"analysis": response.text})