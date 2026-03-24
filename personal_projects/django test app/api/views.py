from django.http import HttpResponse, JsonResponse
from shopify_app.decorators import session_token_required
import shopify
import random   
from django.views.decorators.csrf import csrf_exempt


@session_token_required
def products(request):
    products = shopify.Product.find()
    return JsonResponse({'products': [p.to_dict() for p in products]})


@session_token_required
def draft_order_get(request):
    draft = shopify.DraftOrder.find()
    return JsonResponse({'products': [p.to_dict() for p in draft]})

@session_token_required
def staged_url(request):
    filename = str(random.randint(5000,50000))+request.GET.get("filename")
    filetype = request.GET.get("filetype")
    stageUrlResult = shopify.GraphQL().execute(
        'mutation MyMutation { stagedUploadsCreate(input: {resource: IMAGE, filename: "%s", mimeType: "%s"}) { stagedTargets { url } } } ' % (filename, filetype))
    return HttpResponse(stageUrlResult)

@session_token_required
def upload_img_to_shopify(request):
    uploadUrl = request.GET.get("uploadUrl")
    stageUrlResult = shopify.GraphQL().execute('mutation MyMutation { fileCreate(files: {originalSource: "%s", contentType: IMAGE}) { files { ... on MediaImage { id } } userErrors { code field message } } }' % (uploadUrl))
    return HttpResponse(stageUrlResult)

@session_token_required
def get_final_img_url(request):
    imgId = request.GET.get("imgId")
    stageUrlResult = shopify.GraphQL().execute('{ node(id: "%s") { ... on MediaImage { image { originalSrc } } } } ' % (imgId))
    return HttpResponse(stageUrlResult)

