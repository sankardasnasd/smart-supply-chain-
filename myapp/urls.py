
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path,include

from myapp import views
from sh_supply_chain import settings

urlpatterns = [

    path('public_page/',views.public_page),


]
