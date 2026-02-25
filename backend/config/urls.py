"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core.views import (
    UserRegistrationView, 
    UserLoginView,
    UserIncomeView,
    IncomeDetailView,
    RegistrationView,
    LoginView,
    LandingPageView,
    BaseView,
    DashboardView,
    income_list,
    ProfileView,
    LogoutView,
)

urlpatterns = [
    # Admin and API endpoints
    path('admin/', admin.site.urls),
    path('users/', UserRegistrationView.as_view(), name='user-registration'),
    path('users/login/', UserLoginView.as_view(), name='user-login'),
    path('incomes/', UserIncomeView.as_view(), name='user-incomes'),
    path('incomes/<uuid:user_id>/', IncomeDetailView.as_view(), name='income-detail'),
    # Frontend views
    path('register/', RegistrationView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('landing/', LandingPageView.as_view(), name='landing_page'),
    path('base/', BaseView.as_view(), name='base'),
    path('', LoginView.as_view(), name='home'),  # Default to login
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('incomes-list/', income_list, name='frontend-income-list'),  # Add this line  # Add this line
    path('profile/', ProfileView.as_view(), name='profile'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)