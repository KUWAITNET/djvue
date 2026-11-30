# -*- coding: utf-8 -*-
from django.urls import path
from .views import LoginView, ProfileView, PDFUploadView

app_name = "example"

urlpatterns = [
    path('login/', LoginView.as_view(), name='login'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('pdf-upload/', PDFUploadView.as_view(), name="pdf_upload")
]
