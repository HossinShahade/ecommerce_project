from django.urls import path
from . import views

urlpatterns = [
    path('products/', views.product_list, name='product_list'),
    path('order/', views.place_order, name='place_order'),
    path('sales-report/', views.daily_sales_report, name='sales_report'),
]