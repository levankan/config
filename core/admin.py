from django.contrib import admin
from .models import Company, Project, ExportDocument

admin.site.register(Company)
admin.site.register(Project)
admin.site.register(ExportDocument)
