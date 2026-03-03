from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('contracts', views.contracts_list, name='contracts-list'),
    path('contracts/<int:contract_id>', views.contract_detail, name='contract-detail'),
    path('search', views.search_contracts, name='search-contracts'),
    path('alerts', views.get_alerts, name='get-alerts'),
    path('chat', views.chat_with_ollama, name='chat'),
    path('chat/history/<str:chat_id>', views.get_chat_history, name='chat-history'),
]