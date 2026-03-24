from django.apps import apps
from django.http import HttpResponse
import jwt
from functools import wraps
from django.http import HttpResponse, JsonResponse
from shopify import ApiAccess, Session, session_token
from shopify_app.models import Shop
from shopify_app.views import get_sanitized_shop_param, authenticate

HTTP_AUTHORIZATION_HEADER = "HTTP_AUTHORIZATION"

def remove_prefix(text, prefix):
    #print("prefix")
    if text.startswith(prefix):
        return text[len(prefix):]
    return text

def session_token_required(func):
    #print("session_token")
    def wrapper(*args, **kwargs):
        try:
            decoded_session_token = session_token.decode_from_header(
                authorization_header=authorization_header(args[0]),
                api_key=apps.get_app_config("shopify_app").SHOPIFY_API_KEY,
                secret=apps.get_app_config("shopify_app").SHOPIFY_API_SECRET,
            )
            with shopify_session(decoded_session_token):
                return func(*args, **kwargs)
        except session_token.SessionTokenError:
            return HttpResponse(status=401)
    return wrapper

def shopify_session(session_token):
    #print("shopify session")
    shopify_domain = remove_prefix(session_token.get("dest"),"https://")
    api_version = apps.get_app_config("shopify_app").SHOPIFY_API_VERSION
    access_token = Shop.objects.get(shopify_domain=shopify_domain).shopify_token
    return Session.temp(shopify_domain, api_version, access_token)

def authorization_header(request):
    #print("authoization_header")
    return request.META.get(HTTP_AUTHORIZATION_HEADER)


def known_shop_required(func):
    #print("known_shop_required")
    def wrapper(*args, **kwargs):
        print("wrapperclass")
        request = args[1]
        try:
            check_shop_domain(request, kwargs)
            check_shop_known(request, kwargs)
            return func(*args, **kwargs)
        except:
            return authenticate(request)
    return wrapper

def check_shop_domain(request, kwargs):
    print("check_shop_domain")
    kwargs["shopify_domain"] = get_sanitized_shop_param(request)

def check_shop_known(request, kwargs):
    print("check_shop_known")
    kwargs["shop"] = Shop.objects.get(shopify_domain=kwargs.get("shopify_domain"))

def latest_access_scopes_required(func):
    #print("latest_access_scopes_required")
    def wrapper(*args, **kwargs):
        print("wrapper")
        shop = kwargs.get("shop")
        print(shop)
        request = args[1]
        try:
            configured_access_scopes = apps.get_app_config("shopify_app").SHOPIFY_API_SCOPES
            current_access_scopes = shop.access_scopes
            print("access_scopes-:",current_access_scopes)
            assert ApiAccess(configured_access_scopes) == ApiAccess(current_access_scopes)
        except:
            return authenticate(request)
        return func(*args, **kwargs)
    return wrapper

def jwt_authentication_required(view_func):
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        jwt_token = request.headers.get('Authorization', '').split('Bearer ')[-1]
        
        if not jwt_token:
            return JsonResponse({'error': 'Unauthorized: Missing JWT token'}, status=401)
        
        try:
            
            decoded_payload = jwt.decode(jwt_token, 'your-secret-key', algorithms=['HS256'])
  
            return view_func(request, *args, **kwargs)
        
        except jwt.ExpiredSignatureError:
            return JsonResponse({'error': 'Unauthorized: JWT token expired'}, status=401)
        
        except jwt.InvalidTokenError:
            return JsonResponse({'error': 'Unauthorized: Invalid JWT token'}, status=401)
        
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return wrapped_view
