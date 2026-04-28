from django.contrib import admin
from .models import *


class CarAdmin(admin.ModelAdmin):
    list_display = ["name", "plate"]

class ClientAdmin(admin.ModelAdmin):
    list_per_page = 500

class ClientContractAdmin(admin.ModelAdmin):
    list_display = ["code", "client"]

class ServiceAdmin(admin.ModelAdmin):
    list_display = ["client", "employee", "contract"]

class ServiceTypeAdmin(admin.ModelAdmin):
    list_display = ["name", "code"]

admin.site.register(Car, CarAdmin)
admin.site.register(Client, ClientAdmin)
admin.site.register(ClientContract, ClientContractAdmin)
admin.site.register(Employee)
admin.site.register(Service, ServiceAdmin)
admin.site.register(Incident)
admin.site.register(ServiceType, ServiceTypeAdmin)
admin.site.register(Infestation)
admin.site.register(Biocide)
admin.site.register(BiocideType)
admin.site.register(BiocideWarning)

