from django.shortcuts import render
from django.views import View
from django.apps import apps
from django.views.decorators.clickjacking import xframe_options_exempt
from django.views.decorators.csrf import csrf_exempt
from shopify_app.decorators import known_shop_required, latest_access_scopes_required
# import mysql.connector
from django.http import HttpResponse, JsonResponse
from shopify_app.models import Shop
import shopify


class HomeView(View):
    @xframe_options_exempt
    @csrf_exempt
    @known_shop_required
    @latest_access_scopes_required
    def get(self, request, *args, **kwargs):
        try:            
            shop_origin = kwargs.get("shopify_domain")  
            api_key = apps.get_app_config("shopify_app").SHOPIFY_API_KEY 
            context = {
                "shop_origin": shop_origin,
                "api_key": api_key,
            }
            print(context)
            return render(request, "home/index.html", context)
        except Exception as e:
            return HttpResponse(e)
   
