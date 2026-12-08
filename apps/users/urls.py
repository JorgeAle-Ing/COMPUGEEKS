# apps/users/urls.py
from django.urls import path
from .views import (
    login_view,
    logout_view,
    password_reset_request_view,
    register_view,
    user_delete_view,
    user_edit_view,
    user_list_view,
    user_password_view,
)

app_name = 'users'

urlpatterns = [
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),
    path('password-reset-request/', password_reset_request_view, name='password_reset_request'),
    path('manage/', user_list_view, name='user_list'),
    path('manage/<int:user_id>/edit/', user_edit_view, name='user_edit'),
    path('manage/<int:user_id>/delete/', user_delete_view, name='user_delete'),
    path('manage/<int:user_id>/password/', user_password_view, name='user_password'),
]