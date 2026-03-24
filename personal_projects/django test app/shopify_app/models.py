from django.db import connection, models


class Shop(models.Model):
    shopify_domain = models.CharField(max_length=255)
    shopify_token = models.CharField(max_length=255)
    access_scopes = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    page_id=models.CharField(default=0,max_length=100)
    def __str__(self):
        return "id: {id}, shop: {shop}, token: {token}, access_scopes: {access_scopes}".format(
            id=self.pk,
            shop=self.shopify_domain,
            token=self.shopify_token,
            access_scopes=self.access_scopes,
        )
    
class Collection_data(models.Model):
    collection_id=models.CharField(max_length=255,primary_key=True,unique=True)
    collection_title=models.CharField(max_length=255,unique=True)
    collection_handle=models.CharField(max_length=255,unique=True)
    collection_json=models.JSONField(max_length=300,unique=True)


