# Library System

Este es un sistema web de biblioteca desarrollado en Django. Permite:
- Administrar catálogo de libros
- Gestionar usuarios y préstamos
- Registrar devoluciones y multas
- Control de acceso por rol (visitante, usuario autenticado, staff)

## Requisitos
- Python 3.14+
- Django 6.0.3
- Virtualenv recomendado

## Instalación

1. Clona el repositorio:
```
git clone <URL_DEL_REPO>
cd library_system
```

2. Crea y activa un entorno virtual:
```
python -m venv venv
```
# Windows
```
venv\Scripts\activate
```
# Linux / Mac
```
source venv/bin/activate
```

3. Instalar dependencias:
```
pip install -r requirements.txt
```

4. Aplica migraciones:
```
python manage.py migrate
```

5. Crea un superusuario (admin):
```
python manage.py createsuperuser
```

6. Corre el servidor:
```
python manage.py runserver
```

7. Abre en el navegador:
```
http://127.0.0.1:8000/
```

# Ejecutar pruebas

Para correr las pruebas automatizadas:
```
python manage.py test
```

# Notas

Solo usuarios staff pueden crear, editar o eliminar libros.
Los préstamos registran automáticamente la disponibilidad del libro y las multas si se devuelve tarde.