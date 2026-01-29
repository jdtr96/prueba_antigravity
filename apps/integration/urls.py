from django.urls import path
from .views import IntegrationView, CheckClientView, SyncProductsView

urlpatterns = [
    path('combined-data/', IntegrationView.as_view(), name='combined-data'),
    path('check-client/', CheckClientView.as_view(), name='check-client'),
    path('sync-products/', SyncProductsView.as_view(), name='sync-products'),
]
