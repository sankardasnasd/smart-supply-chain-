from django.shortcuts import render

# Create your views here.


def public_page(request):
    return render(request,'public_page.html')