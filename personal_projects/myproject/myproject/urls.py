from django.contrib import admin
from django.urls import path
from web_chat_app import views  # Import views from your app

urlpatterns = [
    
    path('', views.home, name='home'),
    path('login_page/', views.login_page, name='login_page'),
    path('signup/', views.signup, name='signup'),
    path('chat_rooms/', views.chat_rooms, name='chat_rooms'),
    path('send_request/', views.send_request, name='send_request'),
    path('accept_request/', views.accept_request, name='accept_request'),
    path('logout/', views.logout_user, name='logout_user'),
    path('create_group',views.create_group,name='create_group'),
    path('chat_page/<str:user_name>', views.chat_page, name='chat_page')
]