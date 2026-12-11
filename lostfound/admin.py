from django.contrib import admin
from .models import *

# Register your models here.


admin.site.register(Profile)
admin.site.register(Category)
admin.site.register(Item)

admin.site.register(Match)

admin.site.register(Message)

admin.site.register(Notification)