from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .views import CustomPasswordChangeView, CustomPasswordChangeDoneView


urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('activate/<uidb64>/<token>/', views.activate_account, name='activate'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    # Кастомные URL для смены пароля
    path('password_change/',
         CustomPasswordChangeView.as_view(),
         name='password_change'),
    path('password_change/done/',
         CustomPasswordChangeDoneView.as_view(),
         name='password_change_done'),
]
