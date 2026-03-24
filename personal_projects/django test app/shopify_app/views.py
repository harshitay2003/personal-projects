
from shopify import  Shop
from django.shortcuts import redirect, render
from django.urls import reverse
from django.http import HttpResponse,JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.clickjacking import xframe_options_exempt
from django.apps import apps
from .models import Shop,Collection_data          
from shopify.utils import shop_url
import shopify
import json

def callback(request):
    params = request.GET.dict()
    shop = params.get("shop")
    try:
        access_token, access_scopes = exchange_code_for_access_token(
            request, shop)
        store_shop_information(access_token, access_scopes, shop)
        after_authenticate_jobs(shop, access_token)

    except Exception as e:
        return HttpResponse("Some Error Occured")
    redirect_uri = build_callback_redirect_uri(request, params)
    return redirect(redirect_uri)           
    
@csrf_exempt
def uninstall(request):
    print("uninstall")
    try:
        uninstall_data = json.loads(request.body)
        shop = uninstall_data.get("domain")
        Shop.objects.filter(shopify_domain=shop).delete()       
        return HttpResponse(status=204)
    except:
        return HttpResponse("No Data")    
    
def authenticate(request):
    print("authenicate")
    try:
        shop = get_sanitized_shop_param(request)
        scopes, redirect_uri = build_auth_params(request)
       
        permission_url = _new_session(shop).create_permission_url(
            scopes, redirect_uri 
              )
        return HttpResponse("<script>window.top.location.href = '%s';</script>" % (permission_url))
    except ValueError as exception:
        return HttpResponse("No shop Provided")

def get_sanitized_shop_param(request):
    sanitized_shop_domain = shop_url.sanitize_shop_domain(
        request.GET.get("shop", request.POST.get("shop"))
    )
    if not sanitized_shop_domain:
        raise ValueError("Shop must match 'example.myshopify.com'")
    return sanitized_shop_domain

def build_auth_params(request):
    scopes = get_configured_scopes()
    redirect_uri = build_redirect_uri()
    return scopes, redirect_uri

def get_configured_scopes():
    return apps.get_app_config("shopify_app").SHOPIFY_API_SCOPES.split(",")

def build_redirect_uri():
    app_url = apps.get_app_config("shopify_app").APP_URL
    callback_path = reverse("callback")
    return "https://{app_url}{callback_path}".format(
        app_url=app_url, callback_path=callback_path
    )


def _new_session(shop_url):
    shopify_api_version = apps.get_app_config("shopify_app").SHOPIFY_API_VERSION
    shopify_api_key = apps.get_app_config("shopify_app").SHOPIFY_API_KEY
    shopify_api_secret = apps.get_app_config("shopify_app").SHOPIFY_API_SECRET
   
    shopify.Session.setup(api_key=shopify_api_key, secret=shopify_api_secret)
    return shopify.Session(shop_url, shopify_api_version)


def exchange_code_for_access_token(request, shop):
    session = _new_session(shop)
    access_token = session.request_token(request.GET)
    access_scopes = session.access_scopes
    return access_token, access_scopes
     
def store_shop_information(access_token, access_scopes, shop):
    shop_record = Shop.objects.get_or_create(shopify_domain=shop)[0]
    shop_record.shopify_token = access_token
    shop_record.access_scopes = access_scopes
    shop_record.save()

def build_callback_redirect_uri(request, params):
    base = request.session.get("return_to", reverse("root_path"))
    return "{base}?shop={shop}".format(base=base, shop=params.get("shop"))

def after_authenticate_jobs(shop, access_token):
    create_uninstall_webhook(shop, access_token)
    create_order_webhook(shop, access_token)
    # collection_data = get_collection_data(shop)
    # print("Collection data retrieved:", collection_data)
    
                                                                                                                                                                                                                                                                                                                                                                                                                                                    
def create_uninstall_webhook(shop, access_token):             
    with shopify_session(shop, access_token):
        print("inside uninstall webhook")
        app_url = apps.get_app_config("shopify_app").APP_URL
        webhook = shopify.Webhook()
        webhook.topic = "app/uninstalled"
        webhook.address = "https://{host}/uninstall".format(host=app_url)
        webhook.format = "json"
        webhook.save()

def create_order_webhook(shop, access_token):             
    with shopify_session(shop, access_token):
        app_url = apps.get_app_config("shopify_app").APP_URL
        webhook = shopify.Webhook()
        webhook.topic = "orders/create"
        webhook.address = "https://{host}/order_created".format(host=app_url)
        webhook.format = "json"
        webhook.save()


def shopify_session(shopify_domain, access_token):
    api_version = apps.get_app_config("shopify_app").SHOPIFY_API_VERSION
    return shopify.Session.temp(shopify_domain, api_version, access_token)

@csrf_exempt    
@xframe_options_exempt
def create_bundle(request, shop_origin, **kwargs):   
    try:      
        context = {
            "shop_origin": shop_origin,

            "api_key": apps.get_app_config("shopify_app").SHOPIFY_API_KEY
        }
        return render(request, "home/bundle.html", context)             

    except Exception as e:
        return HttpResponse("No Data")              

def uninstall_shop(request):
    shopify_domain="harshita-byob.myshopify.com"
    Shop.objects.filter(shopify_domain=shopify_domain).delete()

 # Adjust based on your app structure

# def get_collection_data(shop):
#     print("Inside collection")
#     print(shop)
    
#     api_version = apps.get_app_config("shopify_app").SHOPIFY_API_VERSION 
#     access_token = Shop.objects.get(shopify_domain=shop).shopify_token
#     session = shopify.Session(shop, api_version, access_token)
#     shopify.ShopifyResource.activate_session(session)

#     query = '''
#     {
#         collections(first: 10) {
#             edges {
#                 node {
#                     id
#                     title
#                     description
#                     handle
#                     updatedAt
#                     seo {
#                         title
#                         description
#                     }
#                 }
#             }
#         }
#     }
#     '''    
#     collection_data = shopify.GraphQL().execute(query)
#     collections=json.loads(collection_data)
#     for collection in collections['data']['collections']['edges']:
#         collection_json=collection['node']
#         print(collection_json)
#         collection_id=collection['node']['id']
#         print(collection_id)
#         collection_title=collection['node']['title']
#         print(collection_title)
#         collection_handle=collection['node']['handle']
#         print(collection_handle)
#         Collection_data.objects.create(collection_id=collection_id,collection_title=collection_title,collection_handle=collection_handle,collection_json=collection_json)



  
