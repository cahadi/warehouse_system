from django.contrib import admin
from .models import Product, Incoming, Outgoing

admin.site.register(Product)
admin.site.register(Incoming)
admin.site.register(Outgoing)