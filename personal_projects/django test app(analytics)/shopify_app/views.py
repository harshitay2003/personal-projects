import jwt
from shopify import Session, ShopifyResource, DraftOrder, Shop
from datetime import datetime
from django.shortcuts import redirect, render, get_object_or_404
import datetime
import hmac
import matplotlib.pyplot as plt
from collections import defaultdict
import time
import hashlib
from django.urls import reverse
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.clickjacking import xframe_options_exempt
from django.apps import apps
from .models import Shop              
from shopify.utils import shop_url
import shopify
from io import BytesIO
import base64
from datetime import datetime, timedelta,date
import json
import requests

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
    try:
        uninstall_data = json.loads(request.body)
        shop = uninstall_data.get("domain")
        Shop.objects.filter(shopify_domain=shop).delete()       
        return HttpResponse(status=204)
    except:
        return HttpResponse("No Data")    
    
def authenticate(request):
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
                                                                                                                                                                                                                                                                                                                                                                                                                                                    
def create_uninstall_webhook(shop, access_token):             
    with shopify_session(shop, access_token):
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


from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.clickjacking import xframe_options_exempt
from datetime import datetime, timedelta
import shopify
import matplotlib.pyplot as plt
import base64
from io import BytesIO
from .models import Shop 

@csrf_exempt  
@xframe_options_exempt
def view_analytics(request, shop):
    api_version = apps.get_app_config("shopify_app").SHOPIFY_API_VERSION 
    access_token = Shop.objects.get(shopify_domain=shop).shopify_token
    session = shopify.Session(shop, api_version, access_token)
    shopify.ShopifyResource.activate_session(session)
    orders = shopify.Order.find()
    today = datetime.now().date()
    four_months_ago = today - timedelta(days=120)
    order_counts = {}
    product_quantities = defaultdict(int)
    current_year_quantities = defaultdict(int)
    previous_year_quantities = defaultdict(int)

    for order in orders:
        created_at_str = order.created_at     
        order_date = datetime.fromisoformat(created_at_str).date()  # Assuming the format is compatible
        month_start=order_date.replace(day=1)
        next_month_start = (month_start + timedelta(days=31)).replace(day=1)


        if order_date >= four_months_ago:
            order_counts[order_date] = order_counts.get(order_date, 0) + 1
            year = order_date.year
            line_items = order.line_items
            for line_item in line_items:
                product_name = line_item.name
                quantity = line_item.quantity 
                product_quantities[product_name] += quantity 
                if year == today.year:
                    current_year_quantities[product_name] += quantity
                elif year == today.year - 1:
                    previous_year_quantities[product_name] += quantity

    products = list(product_quantities.keys())
    quantities = list(product_quantities.values())
    yearly_products = list(set(current_year_quantities.keys()).union(previous_year_quantities.keys()))
    current_year_data = [current_year_quantities[product] for product in products]
    previous_year_data = [previous_year_quantities[product] for product in products]
    x = range(len(yearly_products))


    plt.figure(figsize=(8, 5))
    bar_width = 0.4  
    print(yearly_products)
    print(current_year_data)        
    plt.plot(products, current_year_data, marker='o', label='Current Year', color='skyblue', linestyle='-')
    plt.plot(products, previous_year_data, marker='o', label='Previous Year', color='orange', linestyle='-')

    plt.xlabel('Product Names')
    plt.ylabel('Total Quantity Ordered')
    plt.title('Comparison of Total Quantity Ordered per Product')
    plt.xticks(rotation=45, ha='right') 
    plt.legend()
    plt.grid(axis='y')

    buf = BytesIO()
    plt.tight_layout() 
    plt.savefig(buf, format='png')
    plt.close()
    buf.seek(0)
    image_base64 = base64.b64encode(buf.read()).decode('utf-8')
    image_src = f"data:image/png;base64,{image_base64}"

    plt.figure(figsize=(8, 5))
    plt.plot(products, quantities,marker='o',color='skyblue') 
    plt.xlabel('Product Names')
    plt.ylabel('Total Quantity Ordered')
    plt.title('Total Quantity Ordered per Product')
    plt.xticks(rotation=45, ha='right')
    plt.grid()
    buf = BytesIO()
    plt.savefig(buf, format='png')
    plt.close() 
    buf.seek(0)
    image_base64 = base64.b64encode(buf.read()).decode('utf-8')
    
    image_path = f"data:image/png;base64,{image_base64}"

    all_dates = [month_start + timedelta(days=i) for i in range((next_month_start - month_start).days)]
    counts = [order_counts.get(date, 0) for date in all_dates]

    plt.figure(figsize=(8, 5))
    plt.plot(all_dates, counts, marker='o',color='skyblue')
    plt.title('Number of Orders by Day of the Month')
    plt.xlabel('Date')
    plt.ylabel('Number of Orders')
    
    plt.xticks(all_dates, [date.strftime('%Y-%m-%d') for date in all_dates], rotation=45)
    plt.grid()

    buf = BytesIO()
    plt.savefig(buf, format='png')
    plt.close() 
    buf.seek(0)
    image_base64 = base64.b64encode(buf.read()).decode('utf-8')
    
    image_url = f"data:image/png;base64,{image_base64}"
    print("IMAGE_URL-:",image_url)

    context = {
        'shop_origin': shop,
        'image_url': image_url,
        'image_path':image_path,
        'image_src':image_src
    }

    return render(request, 'home/analytics.html', context)

def delete_shop( request):
    shop_origin="harshita-byob.myshopify.com"
    Shop.objects.filter(shopify_domain=shop_origin).delete()

@csrf_exempt  
@xframe_options_exempt
def view_inventory(request,shop):
    api_version = apps.get_app_config("shopify_app").SHOPIFY_API_VERSION 
    access_token = Shop.objects.get(shopify_domain=shop).shopify_token
    session = shopify.Session(shop, api_version, access_token)
    shopify.ShopifyResource.activate_session(session)
    products=shopify.Product.find()
    product_names=[]
    stock_levels=[]
    low_inventory_level=[]
    low_inventory_names=[]    
    zero_inventory_level=[]
    zero_inventory_names=[]
    for product in products:
        variants=product.variants
        name=product.title
        product_names.append(name)
        total_stock = sum(max(0, variant.inventory_quantity) for variant in variants)
        stock_levels.append(total_stock)
        if total_stock == 0:
            zero_inventory_level.append(total_stock)
            zero_inventory_names.append(name)

        elif total_stock<=10:
            low_inventory_names.append(name)
            low_inventory_level.append(total_stock) 
        
    plt.figure(figsize=(8, 5))
    plt.plot(product_names, stock_levels, color='skyblue',marker='o')
    plt.xlabel('Product Names')
    plt.ylabel('Total Stock')
    plt.title('Total Stock Left')
    plt.xticks(rotation=45, ha='right')
    plt.grid(axis='y')
    
    buf = BytesIO()
    plt.savefig(buf, format='png')
    plt.close() 
    buf.seek(0)
    image_base64 = base64.b64encode(buf.read()).decode('utf-8')
    
    image_path = f"data:image/png;base64,{image_base64}"

    plt.figure(figsize=(8, 5))
    plt.plot(low_inventory_names, low_inventory_level, color='skyblue',marker='o')
    plt.xlabel('Product Names')
    plt.ylabel('Total Stock')
    plt.title('Total Stock Left')
    plt.xticks(rotation=45, ha='right')
    plt.grid(axis='y')
    
    buf = BytesIO()
    plt.savefig(buf, format='png')
    plt.close() 
    buf.seek(0)
    image_base64 = base64.b64encode(buf.read()).decode('utf-8')
    
    image_url = f"data:image/png;base64,{image_base64}"
    #zero
    plt.figure(figsize=(8, 5))
    plt.plot(zero_inventory_names, zero_inventory_level, color='skyblue',marker='o')
    plt.xlabel('Product Names')
    plt.ylabel('Total Stock')
    plt.title('Total Stock Left')
    plt.xticks(rotation=45, ha='right')
    plt.grid(axis='y')
    
    buf = BytesIO()
    plt.savefig(buf, format='png')
    plt.close() 
    buf.seek(0)
    image_base64 = base64.b64encode(buf.read()).decode('utf-8')
    
    image_src = f"data:image/png;base64,{image_base64}"
    context = {
        'shop_origin': shop,
        'image_path': image_path,
        'image_url':image_url,
        "image_src":image_src
    }

    return render(request, 'home/inventory.html', context)

def fetch_orders_data(request):
    shop = request.GET.get('shop', None)
    if not shop:
        return JsonResponse({'error': 'Insufficient data provided'}, status=400)
    api_version = apps.get_app_config("shopify_app").SHOPIFY_API_VERSION
    try:
        access_token = Shop.objects.get(shopify_domain=shop).shopify_token
        session = shopify.Session(shop, api_version, access_token)
        shopify.ShopifyResource.activate_session(session)
        orders=shopify.Order.find()
        orders_data=[]
        for order in orders:
            orders_data.append(order.to_dict())
        
        return JsonResponse({"orders_data":orders_data})
    except Exception as e:
        error_message = str(e)
        return JsonResponse({'error': error_message}, status=500) 
    
def fetch_products_data(request):
    shop=request.GET.get('shop',None)
    if not shop:
        return JsonResponse({'error': 'Insufficient data provided'}, status=400)
    api_version = apps.get_app_config("shopify_app").SHOPIFY_API_VERSION
    try:
        access_token = Shop.objects.get(shopify_domain=shop).shopify_token
        session = shopify.Session(shop, api_version, access_token)
        shopify.ShopifyResource.activate_session(session)
        products=shopify.Product.find()
        products_data=[]
        for product in products:
            products_data.append(product.to_dict())
        
        return JsonResponse({"Product_data":products_data})
    except Exception as e:
        error_message = str(e)
        return JsonResponse({'error': error_message}, status=500) 

def fetch_customers_data(request):
    shop=request.GET.get('shop',None)
    if not shop:
        return JsonResponse({'error': 'Insufficient data provided'}, status=400)
    api_version = apps.get_app_config("shopify_app").SHOPIFY_API_VERSION
    try:
        access_token = Shop.objects.get(shopify_domain=shop).shopify_token
        session = shopify.Session(shop, api_version, access_token)
        shopify.ShopifyResource.activate_session(session)
        customers=shopify.Customer.find()
        customers_data=[]
        for customer in customers:
            customers_data.append(customer.to_dict())
        
        return JsonResponse({"Customer_data":customers_data})
    except Exception as e:
        error_message = str(e)
        return JsonResponse({'error': error_message}, status=500) 

@csrf_exempt  
@xframe_options_exempt
def customer_analytics(request,shop):
    api_version = apps.get_app_config("shopify_app").SHOPIFY_API_VERSION 
    access_token = Shop.objects.get(shopify_domain=shop).shopify_token
    session = shopify.Session(shop, api_version, access_token)
    shopify.ShopifyResource.activate_session(session)
    customers=shopify.Customer.find()
    customer_ids=[]
    purchase_value=[]
    total_spend=[]

    # for customer in products:
    #     variants=product.variants
    #     name=product.title
    #     product_names.append(name)
    #     total_stock = sum(max(0, variant.inventory_quantity) for variant in variants)
    #     stock_levels.append(total_stock)
    #     if total_stock == 0:
    #         zero_inventory_level.append(total_stock)
    #         zero_inventory_names.append(name)

    #     elif total_stock<=10:
    #         low_inventory_names.append(name)
    #         low_inventory_level.append(total_stock) 
        
    for customer in customers:
        id=customer.id
        order_count=customer.orders_count
        if order_count>0:
        
            orders=shopify.Order.find(customer_id=id)
            for order in orders:
                custom=order.customer
                customer_id=custom.id
                customer_ids.append(id)
                order_count=customer.orders_count
                purchase_value.append(order_count)
                total_spent=customer.total_spent
                total_spend.append(total_spent)
            print(total_spend)
            sorted_total_spend = sorted(float(value) for value in total_spend)
            print(sorted_total_spend)
        else:
            customer_ids.append(id)
            print(customer_ids)
            order_count=customer.orders_count
            purchase_value.append(order_count)
            total_spent=customer.total_spent
            total_spend.append(total_spent)
        print(total_spend) 
        sorted_total_spend = sorted(float(value) for value in total_spend)
        print(sorted_total_spend)
    plt.figure(figsize=(8, 5))
    plt.plot(customer_ids, purchase_value, color='skyblue',marker='o')
    plt.xlabel('Customer Ids')
    plt.ylabel('Order Count')
    plt.title('Purchase Value of Customer')
    plt.xticks(rotation=90, ha='right')   


    plt.grid(axis='y')
    
    buf = BytesIO()
    plt.savefig(buf, format='png')
    plt.close() 
    buf.seek(0)
    image_base64 = base64.b64encode(buf.read()).decode('utf-8')
    
    image_path = f"data:image/png;base64,{image_base64}"

    
    plt.figure(figsize=(8, 5))
    plt.plot(customer_ids, sorted_total_spend, color='skyblue',marker='o')
    plt.xlabel('Customer Ids')
    plt.ylabel('Order Count')
    plt.title('Purchase Value of Customer')
    plt.xticks(rotation=90, ha='right')   


    plt.grid(axis='y')
    
    buf = BytesIO()
    plt.savefig(buf, format='png')
    plt.close() 
    buf.seek(0)
    image_base64 = base64.b64encode(buf.read()).decode('utf-8')
    
    image_url = f"data:image/png;base64,{image_base64}"

    
    context = {
        'shop_origin': shop,
        'image_path': image_path,
        'image_url':image_url
 
    }

    return render(request, 'home/customer_analytics.html', context)


def return_sales_data(request):
    if request.method == 'POST':
        data = request.body 
        if data:
            return JsonResponse({"status": "success", "data": data.decode('utf-8')}), 200
    return JsonResponse({"status": "error", "message": "No data received"}), 400

@csrf_exempt  
@xframe_options_exempt
def product_analytics(request, shop):
    api_version = apps.get_app_config("shopify_app").SHOPIFY_API_VERSION 
    access_token = Shop.objects.get(shopify_domain=shop).shopify_token
    session = shopify.Session(shop, api_version, access_token)
    shopify.ShopifyResource.activate_session(session)
    
    products = shopify.Product.find()
    max_profit = 0
    max_profit_product = None
    profit_earned=[]
    product_title=[]

    for product in products:
        variants = product.variants
        for variant in variants:
            actual_price = variant.compare_at_price
            selling_price = variant.price
            
            if selling_price and actual_price:
                try:
                    actual_price_float = float(actual_price)
                    selling_price_float = float(selling_price)
                    
                    if selling_price_float > actual_price_float:
                        profit = selling_price_float - actual_price_float
                        product_title.append(product.title)
                        profit_earned.append(profit)
                        if profit > max_profit:
                            max_profit = profit
                            max_profit_product = product.title
                except ValueError:
                    print(f"Could not convert prices to float: selling_price={selling_price}, actual_price={actual_price}")

    if max_profit_product:
        plt.figure(figsize=(8 , 5))
        plt.bar(max_profit_product, max_profit, color='skyblue')
        plt.xlabel('Product Name')
        plt.ylabel('Profit')
        plt.title('Product with Highest Profit')
        plt.xticks(rotation=90, ha='right')
        plt.grid(axis='y')
    
        buf = BytesIO()
        plt.savefig(buf, format='png')
        plt.close()
        buf.seek(0)
        image_base64 = base64.b64encode(buf.read()).decode('utf-8')
    
        image_src = f"data:image/png;base64,{image_base64}"
    
    plt.figure(figsize=(8 , 5))
    plt.plot(product_title, profit_earned , color='skyblue',marker='o')
    plt.xlabel('Product Name')
    plt.ylabel('Profit')
    plt.title('Products with Profit')
    plt.xticks(rotation=90, ha='right')
    plt.grid(axis='y')
    
    buf = BytesIO()
    plt.savefig(buf, format='png')
    plt.close()
    buf.seek(0)
    image_base64 = base64.b64encode(buf.read()).decode('utf-8')    
    image_url = f"data:image/png;base64,{image_base64}"

    context = {
        'shop_origin': shop,
        "image_src": image_src,
        "image_url" : image_url
    }

    return render(request, 'home/product_analytics.html', context)

def customer_analysis(request):
    shop=request.GET.get('shop',None)
    api_version = apps.get_app_config("shopify_app").SHOPIFY_API_VERSION 
    access_token = Shop.objects.get(shopify_domain=shop).shopify_token
    session = shopify.Session(shop, api_version, access_token)
    shopify.ShopifyResource.activate_session(session)
    orders=shopify.Order.find()
    today=date.today()
    one_months_ago = today - timedelta(days=30)
    old_orders=[]
    for order in orders:
        created_at_str = order.created_at     
        order_date = datetime.fromisoformat(created_at_str).date()

        if order_date < one_months_ago:
            print(order)
            print(order_date)

            customers=order.customer    
            print(customers)
            customer_id=customers.id    
            old_orders.append(customer_id)

    return JsonResponse({
        "success": "yes",
        "old_orders_count": old_orders,
    })

def product_analytics_second(request, shop):
    api_version = apps.get_app_config("shopify_app").SHOPIFY_API_VERSION 
    access_token = Shop.objects.get(shopify_domain=shop).shopify_token
    session = shopify.Session(shop, api_version, access_token)
    shopify.ShopifyResource.activate_session(session)
    
    products = shopify.Product.find()
    profit_earned=[]
    product_title=[]

    for product in products:
        variants = product.variants
        for variant in variants:
            actual_price = variant.compare_at_price
            selling_price = variant.price
            
            if selling_price and actual_price:
                try:
                    actual_price_float = float(actual_price)
                    selling_price_float = float(selling_price)
                    
                    if selling_price_float > actual_price_float:
                        product_title.append(product.title)
                        print(product_title)
                        profit = selling_price_float - actual_price_float
                        profit_earned.append(profit)
                        print(profit_earned)
                        
                except ValueError:
                    print(f"Could not convert prices to float: selling_price={selling_price}, actual_price={actual_price}")

        plt.figure(figsize=(8, 5))
        plt.bar(product_title, profit_earned, color='skyblue')
        plt.xlabel('Product Name')
        plt.ylabel('Profit')
        plt.title('Product with Highest Profit')
        plt.xticks(rotation=45, ha='right')
        plt.grid(axis='y')
    
        buf = BytesIO()
        plt.savefig(buf, format='png')
        plt.close()
        buf.seek(0)
        image_base64 = base64.b64encode(buf.read()).decode('utf-8')
    
        image_src = f"data:image/png;base64,{image_base64}"
    else:
        image_src = None 

    context = {
        'shop_origin': shop,
        "image_src": image_src
    }

    return render(request, 'home/product_analytics.html', context)




    

    