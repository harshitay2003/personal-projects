from django.urls import path
from . import views

urlpatterns = [
  path("products/", views.products, name="products"),
  path("getdraft/", views.draft_order_get, name="draft_order_get"),
  path("createStagedUrl/",views.staged_url,name='staged_url'),
  path("uploadImgToShop/",views.upload_img_to_shopify,name='upload_img_to_shopify'),
  path("getFinalImgUrl/",views.get_final_img_url,name='get_final_img_url')
]