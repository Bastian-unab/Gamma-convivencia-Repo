from django.shortcuts import render
from django.http import HttpResponse

def solicitar_correo(request):
    return render(request, 'cambio_clave/solicitar_correo.html')