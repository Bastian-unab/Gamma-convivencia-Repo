import random
import hashlib
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from datetime import datetime, timedelta
from django.conf import settings
from django.db import connection

def recuperar_contraseña(request):
    paso = request.session.get('paso', 'correo')

    if request.method == 'POST':
        if paso == 'correo':
            email = request.POST.get('email')
            if email.endswith('@uandresbello.edu'):
                codigo = str(random.randint(100000, 999999))
                request.session['codigo'] = codigo
                request.session['codigo_expira'] = (datetime.now() + timedelta(minutes=20)).isoformat()
                with connection.cursor() as cursor:
                    cursor.execute("SELECT username FROM Estudiantes WHERE Email = %s", [email])
                    result = cursor.fetchone()
                if not result:
                    with connection.cursor() as cursor:
                        cursor.execute("SELECT Username FROM Docentes WHERE Email = %s", [email])
                        result = cursor.fetchone()
                if not result:
                    with connection.cursor() as cursor:
                        cursor.execute("SELECT username FROM Administrativos WHERE Email = %s", [email])
                        result = cursor.fetchone()
                if not result:
                    messages.error(request, 'Correo no registrado.')
                    return redirect('recuperar_contraseña')
                request.session['username'] = result[0]
                send_mail(
                    'Recuperación de contraseña UNAB',
                    f'Tu código de verificación es: {codigo}',
                    settings.EMAIL_HOST_USER,
                    [email],
                    fail_silently=False
                )
                request.session['paso'] = 'codigo'
                messages.success(request, 'Se envió un código a tu correo.')
            else:
                messages.error(request, 'Correo inválido o no institucional.')

        elif paso == 'codigo':
            codigo_ingresado = request.POST.get('codigo')
            if not codigo_ingresado:
                messages.error(request, 'Debes ingresar el código.')
                return redirect('recuperar_contraseña')
            expira = datetime.fromisoformat(request.session.get('codigo_expira'))
            if datetime.now() > expira:
                messages.error(request, 'El codigo expiro.')
                request.session.flush()
                return redirect('recuperar_contraseña')
            if codigo_ingresado == request.session.get('codigo'):
                request.session['paso'] = 'nueva_contraseña'
                messages.success(request, 'Código validado correctamente.')
            else:
                messages.error(request, 'Código incorrecto.')

        elif paso == 'nueva_contraseña':
            p1 = request.POST.get('password1')
            p2 = request.POST.get('password2')
            if p1 != p2:
                messages.error(request, 'Las contraseñas no coinciden.')
            elif len(p1) < 6:
                messages.error(request, 'La contraseña debe tener al menos 6 caracteres.')
            else:
                username = request.session.get('username')
                hashed_pwd = hashlib.sha256(p1.encode()).hexdigest()
                with connection.cursor() as cursor:
                    cursor.execute("""
                        UPDATE Usuarios SET password_hash = %s WHERE username = %s 
                    """, [hashed_pwd, username])
                messages.success(request, 'Contraseña actualizada correctamente.')
                request.session.flush()
                return redirect('recuperar_contraseña')

    return render(request, 'cambio_clave/recuperar.html', {'paso': request.session.get('paso', 'correo')})

#Conectar a la pagina de inicio de sesion para despues de cambiar la clave
#def confirmacion_cambio(request):
    #return render(request, '"archivo de pagina de inicio"')