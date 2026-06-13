"""
📄 Modelo de datos — Evento

🎯 Puntos didácticos:
   • Usamos `mongoengine.Document` en vez de `django.db.models.Model`.
   • Cada campo es un `Field` de MongoEngine (similar al ORM de Django).
   • MongoDB NO necesita migraciones: los documentos se crean dinámicamente.
   • `meta` permite configurar la colección, índices, etc.
"""

from datetime import datetime

from mongoengine import (
    BooleanField,
    DateTimeField,
    Document,
    EmbeddedDocument,
    EmbeddedDocumentListField,
    EmailField,
    FloatField,
    IntField,
    StringField,
    URLField,
)

class Ticket(EmbeddedDocument):
    tipo = StringField(
        required=True,
        max_length=50,
        help_text='Tipo de ticket, por ejemplo General o VIP',
    )
    precio = FloatField(
        required=True,
        min_value=0.01,
        help_text='Precio unitario del ticket, debe ser mayor a 0',
    )
    cantidad = IntField(
        required=True,
        min_value=1,
        help_text='Cantidad disponible para este tipo de ticket',
    )

class TicketCompra(EmbeddedDocument):
    ticket_tipo = StringField(
        required=True,
        max_length=50,
        help_text='Tipo de ticket comprado por el participante',
    )
    precio_unitario = FloatField(
        required=True,
        min_value=0.01,
        help_text='Precio unitario pagado por el ticket comprado',
    )
    cantidad = IntField(
        required=True,
        min_value=1,
        help_text='Cantidad de tickets comprados de ese tipo',
    )

class Participante(EmbeddedDocument):
    nombre = StringField(
        required=True,
        max_length=100,
        help_text='Nombre del participante registrado',
    )
    ticket_compras = EmbeddedDocumentListField(
        TicketCompra,
        default=list,
        help_text='Lista de tickets comprados por el participante',
    )
    total_pagado = FloatField(
        default=0,
        min_value=0,
        help_text='Monto total pagado por el participante',
    )

class Evento(Document):
    """Representa un evento en la base de datos MongoDB."""

    titulo = StringField(
        required=True,
        max_length=200,
        help_text='Nombre del evento'
    )
    descripcion = StringField(
        required=True,
        help_text='Descripción detallada del evento'
    )
    fecha = DateTimeField(
        required=True,
        help_text='Fecha y hora del evento (ISO 8601)'
    )
    lugar = StringField(
        required=True,
        max_length=200,
        help_text='Ubicación del evento'
    )
    cupo = IntField(
        required=True,
        min_value=1,
        help_text='Número máximo de asistentes'
    )
    organizador = StringField(
        required=False,
        max_length=100,
        help_text='Nombre del organizador del evento'
    )
    ubicacion = StringField(
        required=False,
        max_length=200,
        help_text='Ubicación o dirección del evento (GPS o dirección)'
    )
    categoria = StringField(
        required=False,
        max_length=50,
        help_text='Categoría del evento (Concierto, Conferencia, Taller, etc.)'
    )
    imagen_url = StringField(
        required=False,
        help_text='URL de la imagen o data URL codificada en base64'
    )
    contacto_email = EmailField(
        required=False,
        help_text='Email de contacto para consultas del evento'
    )
    contacto_telefono = StringField(
        required=False,
        max_length=20,
        help_text='Teléfono de contacto del organizador'
    )
    activo = BooleanField(
        default=True,
        help_text='Indica si el evento está vigente'
    )
    creado_en = DateTimeField(
        default=datetime.utcnow,
        help_text='Timestamp de creación (auto)'
    )

    tickets = EmbeddedDocumentListField(
        Ticket,
        default=list,
        help_text='Lista embebida de tickets disponibles para el evento',
    )
    participantes = EmbeddedDocumentListField(
        Participante,
        default=list,
        help_text='Lista embebida de participantes registrados en el evento',
    )

    # ⚙️ Configuración del documento
    meta = {
        'collection': 'eventos',          # Nombre de la colección en MongoDB
        'ordering': ['-fecha'],           # Orden por defecto: más recientes primero
        'indexes': [
            'titulo',                     # Índice para búsquedas por título
            '-fecha',                     # Índice descendente por fecha
        ],
    }

    def __str__(self):
        return f'{self.titulo} ({self.fecha:%d/%m/%Y})'
