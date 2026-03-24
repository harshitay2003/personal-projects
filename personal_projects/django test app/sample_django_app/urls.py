from django.urls import include, path
from shopify_app import views
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.contrib import admin 
from home.views import HomeView

urlpatterns = [
    path('', HomeView.as_view(), name='root_path'),  
    path('api/', include('api.urls')),
    path('callback', views.callback, name='callback'),  
    path('uninstall', views.uninstall, name='uninstall'),
    path('create_bundle/<str:shop_origin>',views.create_bundle, name='create_bundle'),
    path('uninstall_shop',views.uninstall_shop,name='uninstall_shop')
]
