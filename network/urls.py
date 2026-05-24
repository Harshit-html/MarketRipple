from django.urls import path
from .views import CorrelationMatrixView, GraphDataView, ShockView, NetworkPageView, AIAnalysisView

urlpatterns = [
    path('correlation/', CorrelationMatrixView.as_view(), name='correlation'),
    path('graph/', GraphDataView.as_view(), name='graph'),
    path('shock/', ShockView.as_view(), name='shock'),
    path('ai-analysis/', AIAnalysisView.as_view(), name='ai-analysis'),
    path('', NetworkPageView.as_view(), name='network-page'),
]