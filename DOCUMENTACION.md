# Sistema de Gestión de Eventos — EventosApp

## Introducción

En el presente trabajo se desarrolla **EventosApp**, una aplicación web full-stack funcional para la gestión integral de eventos académicos y profesionales. El proyecto surge como respuesta a la necesidad de digitalizar y centralizar los procesos de creación, administración y seguimiento de eventos, incluyendo la gestión de tickets, registro de participantes y control de aforo. La solución implementa una arquitectura de dos capas: una **API REST** construida con Django 5 + Django REST Framework y MongoDB como base de datos NoSQL, y un **cliente web** desarrollado con Astro + Tailwind CSS que proporciona una interfaz moderna, responsiva e interactiva.

El sistema fue desarrollado como parte del curso de **Lenguaje de Programación II (LP2)** en SENATI, con el objetivo de demostrar la integración de tecnologías modernas de backend y frontend en un flujo de desarrollo completo, desde el modelado de datos hasta el despliegue de interfaces de usuario dinámicas.

---

## Características Principales

### 1. API REST Completa con Django + MongoDB
Implementación de un CRUD completo sobre la entidad `Evento` utilizando Django REST Framework con MongoEngine como ODM para MongoDB. La API expone 7 endpoints funcionales que permiten listar, crear, obtener, actualizar (total y parcial), eliminar y alternar el estado activo/inactivo de los eventos. La integración con MongoDB Atlas permite almacenamiento en la nube con documentos embebidos para tickets y participantes.

### 2. Modelo de Datos Embebido con Documentos Anidados
La arquitectura NoSQL emplea **documentos embebidos** para representar relaciones jerárquicas sin necesidad de joins:
- **Evento**: Contiene campos como título, descripción, fecha, lugar, cupo, organizador, categoría, imagen y datos de contacto.
- **Ticket[]**: Lista embebida con tipo, precio y cantidad disponible por categoría (VIP, General, Estudiante).
- **Participante[]**: Lista embebida con nombre, compras realizadas y total pagado calculado automáticamente.
- **TicketCompra[]**: Lista embebida dentro de cada participante con referencia al tipo de ticket, precio unitario y cantidad adquirida.

### 3. Validaciones Inteligentes en el Backend
El serializador de eventos implementa reglas de validación robustas:
- **Mínimo un ticket** por evento (no se permiten eventos sin entradas).
- **Sin tipos duplicados** de ticket dentro del mismo evento.
- **Control de aforo**: la cantidad total de tickets no puede exceder el cupo del evento.
- **Coherencia compras-tickets**: las compras de los participantes deben referenciar tipos de ticket existentes.
- **Sin compras duplicadas**: un participante no puede comprar el mismo tipo de ticket más de una vez.
- **Cálculo automático** del `total_pagado` por participante.
- **Fecha futura** obligatoria para eventos nuevos.
- **Cupo máximo** de 10,000 asistentes.

### 4. Dashboard Interactivo con Métricas en Tiempo Real
La página principal muestra un panel de control con tres indicadores clave:
- **Recaudación total**: suma de todos los pagos realizados por participantes.
- **Total de eventos**: conteo de eventos registrados en el sistema.
- **Total de participantes**: suma de todos los participantes inscritos.

Cada evento se despliega en tarjetas visuales con información completa: fecha, lugar, capacidad, tickets disponibles, detalle de participantes, e indicador visual de estado activo/inactivo.

### 5. Formulario Multi-paso para Creación y Edición de Eventos
Interfaz de usuario dividida en 4 pasos lógicos:
1. **Paso 1 — Base del evento**: título, descripción, fecha, lugar y cupo.
2. **Paso 2 — Detalles complementarios**: organizador, categoría, ubicación, contacto e imagen.
3. **Paso 3 — Tickets**: gestión dinámica de tipos de ticket con precios y cantidades.
4. **Paso 4 — Participantes**: registro dinámico de participantes con compras de tickets y cálculo automático de total.

Los formularios incluyen validación visual, sincronización de tipos de ticket entre pasos, y soporte para carga de imágenes convertidas a data URL.

### 6. Lógica de Formularios Compartida (Create / Edit)
El módulo `event-form.js` (505 líneas de JavaScript vanilla) implementa un patrón de fábrica con dos modos de operación:
- **Modo creación**: formulario vacío listo para ingresar un nuevo evento.
- **Modo edición**: carga automática del evento existente mediante `?id=` en la URL, rellena todos los campos y permite modificación parcial (PATCH).

Incluye gestión dinámica de listas (agregar/eliminar tickets, participantes y compras), actualización de totales en tiempo real y sincronización de opciones disponibles entre tickets y compras.

### 7. Cliente API Modular con Fetch Nativo
El módulo `api.js` encapsula todas las operaciones HTTP contra el backend utilizando `fetch` estándar:
- 6 funciones exportadas: `listarEventos`, `obtenerEvento`, `crearEvento`, `actualizarEvento`, `eliminarEvento` y `toggleEvento`.
- Manejo consistente de errores con mensajes descriptivos.
- URL base configurable mediante variable de entorno `PUBLIC_API_URL`.

### 8. Diseño Moderno con Tailwind CSS + Google Fonts
Interfaz de usuario con:
- **Paleta de colores**: rosa como color primario, combinado con tonos stone/neutral y acentos en ámbar, esmeralda y azul.
- **Glassmorphism**: efectos de desenfoque y transparencia en tarjetas y menús.
- **Tipografía**: fuente Inter de Google Fonts con todos los pesos y variantes itálicas.
- **Responsive design**: layouts adaptativos con grid de 2 columnas en escritorio y columna única en móvil.
- **Modo oscuro automático**: la interfaz se adapta limpiamente al tema del sistema operativo.

### 9. Arquitectura de Tests con Mocks
El backend incluye **362 líneas de pruebas unitarias** organizadas en dos clases:
- `EventoSerializerTicketsTests`: 12 pruebas de validación de serializador (tickets, participantes, cupo, cálculos).
- `EventoViewSetCreateTests`: 4 pruebas de integración del ViewSet usando `APIRequestFactory`.

Todas las pruebas utilizan `unittest.mock.patch` para evitar dependencia de base de datos, permitiendo ejecución sin MongoDB.

### 10. Endpoint Personalizado para Alternar Estado
El ViewSet incluye una acción personalizada `toggle/` (POST) que permite activar o desactivar un evento de forma simple, útil para control de visibilidad sin eliminar el registro.

---

## Tecnologías Utilizadas

### Backend

| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| Python | 3.12+ | Lenguaje de programación principal del backend |
| Django | 5.0.6 | Framework web para construcción de la API REST |
| Django REST Framework | 3.15.1 | Framework para exposición de endpoints RESTful |
| django-rest-framework-mongoengine | 3.4.1 | Puente entre DRF y MongoEngine para documentos embebidos |
| MongoEngine | 0.28.2 | ODM (Object-Document Mapper) para MongoDB |
| PyMongo | 4.6.3 | Driver nativo de MongoDB para Python |
| django-cors-headers | 4.3.1 | Middleware para permitir CORS desde el frontend |
| python-decouple | 3.8 | Gestión de variables de entorno |
| dnspython | 2.6.1 | Resolución DNS para conexiones SRV de MongoDB Atlas |

### Frontend

| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| Astro | 4.16.0 | Framework web para construcción de sitios estáticos/SSR |
| Tailwind CSS | 3.4.13 | Framework CSS utilitario para diseño rápido |
| @astrojs/tailwind | 5.1.2 | Integración oficial de Tailwind en Astro |
| Google Fonts (Inter) | — | Tipografía principal del sistema |
| JavaScript (ES Modules) | — | Lógica interactiva del lado cliente |

### Base de Datos

| Tecnología | Propósito |
|------------|-----------|
| MongoDB Atlas | Base de datos NoSQL en la nube para almacenamiento de eventos |
| SQLite | Base de datos embebida para tablas internas de Django |

---

## Estructura del Proyecto

```
eventos-app/
├── backend/
│   ├── .env                          # Variables de entorno (conexión MongoDB, secret key)
│   ├── .env.example                  # Plantilla de variables de entorno
│   ├── requirements.txt              # Dependencias de Python
│   ├── venv/                         # Entorno virtual de Python
│   └── eventos_api/                  # Proyecto Django
│       ├── manage.py                 # Punto de entrada de Django
│       ├── db.sqlite3                # Base de datos SQLite (uso interno de Django)
│       ├── eventos_api/              # Configuración del proyecto Django
│       │   ├── __init__.py
│       │   ├── settings.py           # Configuración general (bases de datos, apps, middleware)
│       │   ├── urls.py               # Enrutamiento raíz del proyecto
│       │   └── wsgi.py               # Punto de entrada WSGI para despliegue
│       └── eventos/                  # Aplicación Django principal
│           ├── __init__.py
│           ├── apps.py               # Configuración de la app
│           ├── models.py             # Modelos: Evento, Ticket, Participante, TicketCompra
│           ├── serializers.py        # Serializadores con validaciones de negocio
│           ├── views.py              # ViewSet con CRUD + acción toggle
│           ├── urls.py               # Enrutamiento de la app (registro en DefaultRouter)
│           └── tests.py              # Pruebas unitarias (362 líneas)
│
└── frontend/
    ├── .env.example                  # Plantilla con URL base de la API
    ├── astro.config.mjs              # Configuración de Astro (puerto 4321, Tailwind)
    ├── tailwind.config.mjs           # Configuración de Tailwind (fuente Inter)
    ├── package.json                  # Dependencias y scripts de Node
    ├── node_modules/                 # Dependencias instaladas
    └── src/
        ├── env.d.ts                  # Referencia de tipos de Astro
        ├── layouts/
        │   └── Layout.astro          # Layout principal (nav, footer, slot, Google Fonts)
        ├── lib/
        │   ├── api.js                # Cliente HTTP con fetch (6 funciones)
        │   └── event-form.js         # Lógica compartida de formularios (crear/editar)
        └── pages/
            ├── index.astro           # Dashboard con listado de eventos y métricas
            ├── nuevo.astro           # Formulario multi-paso para crear evento
            ├── editar.astro          # Formulario para editar evento existente
            └── agregar-participante.astro  # Página para agregar participante a evento existente
```

---

## Endpoints de la API

| Método | URL | Descripción |
|--------|-----|-------------|
| `GET` | `/api/eventos/` | Listar todos los eventos (soporta filtro `?activo=true/false`) |
| `POST` | `/api/eventos/` | Crear un nuevo evento con tickets y participantes |
| `GET` | `/api/eventos/{id}/` | Obtener un evento específico por ID |
| `PUT` | `/api/eventos/{id}/` | Actualizar un evento completo |
| `PATCH` | `/api/eventos/{id}/` | Actualización parcial de un evento |
| `DELETE` | `/api/eventos/{id}/` | Eliminar un evento |
| `POST` | `/api/eventos/{id}/toggle/` | Alternar estado activo/inactivo del evento |

---

## Rutas del Frontend

| Ruta | Archivo | Descripción |
|------|---------|-------------|
| `/` | `index.astro` | Dashboard con métricas y listado de eventos |
| `/nuevo` | `nuevo.astro` | Formulario multi-paso para crear evento |
| `/editar?id=` | `editar.astro` | Formulario para editar evento existente |
| `/agregar-participante?id=` | `agregar-participante.astro` | Agregar participante a evento existente |

---

## Requisitos para Ejecutar el Sistema

1. **Python 3.12** o superior.
2. **Node.js 18** o superior.
3. **pip** para instalación de dependencias Python.
4. **npm** para instalación de dependencias Node.
5. **Cuenta en MongoDB Atlas** (o instancia local de MongoDB).
6. **Navegador web moderno** (Chrome, Firefox, Edge).

---

## Pasos de Instalación

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

Configurar variables de entorno en `backend/.env`:

```env
SECRET_KEY=django-insecure-cambia-esto-en-produccion
DEBUG=True
MONGODB_URI=mongodb+srv://USUARIO:PASSWORD@cluster0.xxxxx.mongodb.net/
MONGODB_DB=eventos_db
CORS_ORIGIN=http://localhost:4321
```

Iniciar servidor:

```bash
cd eventos_api
python manage.py runserver
```

API disponible en: `http://localhost:8000/api/eventos/`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Web disponible en: `http://localhost:4321`

---

## Variables de Entorno

### Backend (`backend/.env`)

| Variable | Descripción |
|----------|-------------|
| `SECRET_KEY` | Clave secreta de Django (cambiar en producción) |
| `DEBUG` | Modo depuración (True/False) |
| `MONGODB_URI` | URI de conexión a MongoDB Atlas |
| `MONGODB_DB` | Nombre de la base de datos en MongoDB |
| `CORS_ORIGIN` | Origen permitido para CORS (ej: `http://localhost:4321`) |

### Frontend (`frontend/.env`)

| Variable | Descripción |
|----------|-------------|
| `PUBLIC_API_URL` | URL base de la API (ej: `http://localhost:8000/api`) |

---

## Casos de Uso

### Ejemplo: Creación de Evento con Tickets y Participantes

```bash
curl -X POST http://localhost:8000/api/eventos/ \
  -H "Content-Type: application/json" \
  -d '{
    "titulo": "Charla Python",
    "descripcion": "Introducción a Programación Orientada a Objetos",
    "fecha": "2026-08-20T18:00:00",
    "lugar": "FISI - UNAP",
    "cupo": 50,
    "tickets": [
      {"tipo": "General", "precio": 25, "cantidad": 40},
      {"tipo": "VIP", "precio": 60, "cantidad": 10}
    ],
    "participantes": [
      {
        "nombre": "Ana",
        "ticket_compras": [
          {"ticket_tipo": "General", "precio_unitario": 25, "cantidad": 2},
          {"ticket_tipo": "VIP", "precio_unitario": 60, "cantidad": 1}
        ]
      }
    ]
  }'
```

---

## Conclusión

Se logró implementar exitosamente un sistema web full-stack funcional para la gestión integral de eventos, cumpliendo con todos los objetivos planteados: creación, edición y eliminación de eventos con tickets y participantes, panel de control con métricas en tiempo real, interfaz de usuario moderna y responsiva con formularios multi-paso, y una API REST documentada con validaciones robustas de negocio.

La arquitectura de dos capas (Django REST Framework + Astro) demostró ser adecuada para el problema propuesto, separando claramente las responsabilidades de backend (lógica de negocio, persistencia en MongoDB, validaciones) y frontend (presentación, interacción con el usuario, consumo de API). El uso de MongoDB con documentos embebidos permitió modelar de forma natural las relaciones jerárquicas entre eventos, tickets y participantes, eliminando la necesidad de joins y simplificando las consultas.

Las validaciones implementadas en la capa de serializadores —control de aforo, coherencia entre tickets y compras, cálculo automático de totales— garantizan la integridad de los datos a nivel de aplicación. Por su parte, el frontend con JavaScript vanilla y Tailwind CSS ofrece una experiencia de usuario fluida sin depender de frameworks pesados, demostrando que es posible construir interfaces interactivas complejas con herramientas ligeras y eficientes.

Como trabajo futuro, se plantea la implementación de autenticación y autorización (registro de usuarios, inicio de sesión, roles), integración de pagos reales para la compra de tickets, notificaciones por correo electrónico, despliegue en producción con variables de entorno seguras, y la adición de búsqueda y filtros avanzados en el listado de eventos.

---

## Repositorio

Proyecto didáctico desarrollado para el curso de **Lenguaje de Programación II (LP2)** — SENATI.
