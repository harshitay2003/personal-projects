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
    path('view_analytics/<str:shop>',views.view_analytics,name='view_analytics'),
    path('view_inventory/<str:shop>',views.view_inventory,name='view_inventory'),
    path('customer_analytics/<str:shop>',views.customer_analytics,name='customer_analytics'),
    path('delete_shop',views.delete_shop,name='delete_shop'),
    path('fetch_orders_data',views.fetch_orders_data,name='fetch_orders_data'),
    path('fetch_products_data',views.fetch_products_data,name='fetch_products_data'),
    path('fetch_customers_data',views.fetch_customers_data,name='fetch_customers_data'),
    path('return_sales_data',views.return_sales_data,name='return_sales_data'),
    path('product_analytics/<str:shop>',views.product_analytics,name='product_analytics'),
    path('customer_analysis',views.customer_analysis,name='customer_analysis')

    
]
