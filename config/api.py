from ninja import NinjaAPI
from django.http import HttpResponse
from accounts.api import router as accounts_router
from ecommerce.api import router as ecommerce_router

api = NinjaAPI()

@api.get('/health', tags=['default'])
def health(request):
    return HttpResponse(200, "OK")

api.add_router('/accounts', accounts_router, tags=['accounts'])
api.add_router('/ecommerce', ecommerce_router, tags=['ecommerce'])