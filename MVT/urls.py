from django.urls import path
from .views import register, verify_email, loginn, logout_view,profile, edit_profile, change_password,reset_password, veryfiy_code, new_password


urlpatterns = [
    path('register/',register,name='register'),
    path('login/',loginn,name='login'),
    path('logout/',logout_view,name='logout'),
    path('verify-email/<uidb64>/<token>/',verify_email,name='verify_email'),
    path('profile/',profile,name='profile'),
    path('profile/edit/',edit_profile,name='edit_profile'),
    path('change-password/',change_password,name='change_password'),
    path('reset/email/',reset_password,name='reset_password'),
    path('reset/code/',veryfiy_code,name='veryfiy_code'),
    path('reset/password/',new_password,name='new_password'),
]
