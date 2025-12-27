from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.upload_document, name='upload_document'),
    path('pay/<int:doc_id>/', views.initiate_payment, name='initiate_payment'),
    path('mpesa/callback/', views.mpesa_callback, name='mpesa_callback'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='liner/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
]