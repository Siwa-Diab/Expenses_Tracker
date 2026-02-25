from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from .serializers import UserRegistrationSerializer, UserLoginSerializer
from .models import Income, Category 
from django.db import IntegrityError
from django.db.models.functions import ExtractMonth
from django.db.models import Sum, Q
from .serializers import IncomeSerializer
from rest_framework.authtoken.models import Token
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from django.shortcuts import render
from django.views import View
from django.shortcuts import redirect
from django.contrib import messages
from django.http import JsonResponse, HttpResponseRedirect
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.contrib.auth import login as auth_login, logout
from django.conf import settings
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
import requests
from .forms import RegistrationForm, LoginForm
import logging

logger = logging.getLogger(__name__)

from django.core.paginator import Paginator  # Import Paginator
from rest_framework.pagination import PageNumberPagination  # Import PageNumberPagination
from rest_framework import generics  # Import generics

from .forms import ProfilePictureForm  # Import the missing form

User = get_user_model()

class UserRegistrationView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()
            token, created = Token.objects.get_or_create(user=user)

            # Create an Income object with a budget_amount of 0 for the new user
            Income.objects.create(user=user, budget_amount=0)

            return Response({
                'user_id': str(user.id),
                'token': token.key
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserLoginView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                'user_id': str(user.id),
                'token': token.key
            }, status=status.HTTP_200_OK)
        
        return Response({
            'error': serializer.errors.get('non_field_errors', ['Invalid credentials'])[0]
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    # NEW Income Views
class UserIncomeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Fetch the income for the authenticated user
        try:
            income = Income.objects.get(user=request.user)
            serializer = IncomeSerializer(income)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Income.DoesNotExist:
            return Response({"error": "Income not found for this user."}, status=status.HTTP_404_NOT_FOUND)

    def post(self, request):
        serializer = IncomeSerializer(data=request.data)

        if serializer.is_valid():
            try:
                # Pass the authenticated user instance to the save method
                serializer.save(user=request.user)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            except IntegrityError as e:
                return Response(
                    {"error": "A database integrity error occurred.", "details": str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class IncomeDetailView(APIView):
    permission_classes = [IsAuthenticated]
    
    def put(self, request, user_id):
        # Get the income object for the authenticated user and the provided user_id
        income = get_object_or_404(Income, user__id=user_id, user=request.user)
        
        # Update the income object with the provided data
        serializer = IncomeSerializer(income, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    


    # Frontend views

class RegistrationView(View):
    def get(self, request):
        form = RegistrationForm()
        return render(request, 'core/register.html', {'form': form})

    def post(self, request):
        form = RegistrationForm(request.POST)
        if form.is_valid():
            response = requests.post(
                f'{settings.API_BASE_URL}/users/',
                json={
                    'username': form.cleaned_data['username'],
                    'email': form.cleaned_data['email'],
                    'password': form.cleaned_data['password']
                }
            )
            if response.status_code == 201:  # User successfully registered
                return redirect('login')
            elif response.status_code == 400:  # Handle API errors (e.g., user already exists)
                errors = response.json()
                for field, error_messages in errors.items():
                    for error in error_messages:
                        form.add_error(field, error)
        return render(request, 'core/register.html', {'form': form})

class LoginView(View):
    def get(self, request):
        form = LoginForm()
        return render(request, 'core/login.html', {'form': form})

    def post(self, request):
        form = LoginForm(request.POST)
        if form.is_valid():
            response = requests.post(
                f'{settings.API_BASE_URL}/users/login/',
                json={
                    'email': form.cleaned_data['email'],
                    'password': form.cleaned_data['password']
                }
            )
            if response.status_code == 200:  # Login successful
                response_data = response.json()
                try:
                    request.session['token'] = response_data['token']
                    request.session['user_id'] = response_data['user_id']
                    
                    # Fetch user profile to get profile picture URL
                    profile_response = requests.get(
                        f"{settings.API_BASE_URL}/users/profile/",
                        headers={'Authorization': f"Token {response_data['token']}"}
                    )
                    
                    if profile_response.status_code == 200:
                        profile_data = profile_response.json()
                        if profile_data.get('profile_picture'):
                            request.session['profile_picture_url'] = profile_data['profile_picture']
                    
                    return redirect('dashboard')
                except KeyError:
                    form.add_error(None, "Invalid response from the server.")
            elif response.status_code in [400, 401]:  # Invalid credentials or unauthorized
                try:
                    error_message = response.json().get('error', "Invalid email or password.")
                except ValueError:
                    error_message = "Invalid email or password."
                form.add_error(None, error_message)
            else:  # Handle unexpected errors
                form.add_error(None, "An unexpected error occurred. Please try again.")
        return render(request, 'core/login.html', {'form': form})

class LandingPageView(View):
    def get(self, request):
        if not request.user.is_authenticated:
            return redirect('login')
        return render(request, 'core/landing_page.html')
    

class LogoutView(View):
    def get(self, request):
        # Clear the session data
        if 'token' in request.session:
            del request.session['token']
        if 'user_id' in request.session:
            del request.session['user_id']
        if 'profile_picture_url' in request.session:
            del request.session['profile_picture_url']
        
        # Perform Django logout
        logout(request)
        
        # Redirect to login page
        return redirect('login')
  
    
class BaseView(View):
    def get(self, request):
        return render(request, 'core/base.html')
    
class HomeView(View):
    def get(self, request):
        return render(request, 'core/home.html')
    
method_decorator(login_required, name='dispatch')
class DashboardView(View):
    def get(self, request):
        return render(request, "core/dashboard.html")
    
def income_list(request):
    token = request.session.get("token")  # Retrieve the token from the session
    user_id = request.session.get("user_id")  # Retrieve the user_id from the session

    if not token:
        messages.error(request, "You are not authenticated. Please log in again.")
        return redirect("login")

    headers = {"Authorization": f"Token {token}"}

    if request.method == "POST":
        # Handle income update
        budget_amount = request.POST.get("budget_amount")
        data = {"budget_amount": budget_amount}

        # Send the updated income to the API
        response = requests.put(f"{settings.API_BASE_URL}/incomes/{user_id}/", headers=headers, json=data)

        if response.status_code == 200:  # Income updated successfully
            messages.success(request, "Income updated successfully!")
        else:  # Handle errors
            messages.error(request, "Failed to update income. Please try again.")
        return redirect("frontend-income-list")

    # Handle GET request to fetch the user's current income
    response = requests.get(f"{settings.API_BASE_URL}/incomes/", headers=headers)
    if response.status_code == 200:
        income = response.json()  # Fetch the current income details
    else:
        income = None
        messages.error(request, "Failed to fetch income details. Please try again.")

    return render(request, "core/income_list.html", {"income": income})


class ProfileView(View):
    def get(self, request):
        # Check if user is authenticated
        token = request.session.get('token')
        user_id = request.session.get('user_id')
        
        if not token or not user_id:
            messages.error(request, "Authentication required. Please log in again.")
            return redirect('login')
            
        headers = {'Authorization': f'Token {token}'}
        
        try:
            # Get user profile data
            response = requests.get(f"{settings.API_BASE_URL}/users/profile/", headers=headers)
            if response.status_code == 200:
                user_data = response.json()
                form = ProfilePictureForm()
                return render(request, 'core/profile.html', {'user_data': user_data, 'form': form})
            else:
                messages.error(request, "Failed to fetch user profile.")
                return redirect('dashboard')
        except requests.exceptions.RequestException:
            messages.error(request, "Error connecting to the server.")
            return redirect('dashboard')
    
    def post(self, request):
        token = request.session.get('token')
        user_id = request.session.get('user_id')
        
        if not token or not user_id:
            messages.error(request, "Authentication required. Please log in again.")
            return redirect('login')
            
        form = ProfilePictureForm(request.POST, request.FILES)
        if form.is_valid():
            # Create a multipart form data request
            headers = {'Authorization': f'Token {token}'}
            files = {'profile_picture': request.FILES['profile_picture']}
            
            try:
                response = requests.put(
                    f"{settings.API_BASE_URL}/users/profile/",
                    headers=headers,
                    files=files
                )
                
                if response.status_code == 200:
                    # Update the profile picture URL in the session
                    response_data = response.json()
                    if response_data.get('profile_picture'):
                        request.session['profile_picture_url'] = response_data['profile_picture']
                    
                    messages.success(request, "Profile picture updated successfully!")
                else:
                    messages.error(request, "Failed to update profile picture.")
            except requests.exceptions.RequestException:
                messages.error(request, "Error connecting to the server.")
                
        return redirect('profile')


    