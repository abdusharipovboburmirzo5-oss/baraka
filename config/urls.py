from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("food.urls")),
    path("api-auth/", include("rest_framework.urls")),
    path("", TemplateView.as_view(template_name="index.html"), name="home"),
]
