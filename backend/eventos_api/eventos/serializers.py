"""
🔄 Serializers — convierten entre documentos MongoEngine y JSON.

🎯 Puntos didácticos:
   • Usamos `DocumentSerializer` de rest_framework_mongoengine
     (análogo a `ModelSerializer` de DRF estándar).
   • Declaramos qué campos se exponen en la API.
   • Validaciones personalizadas con `validate_<campo>`.
"""

from datetime import timezone as dt_timezone
from zoneinfo import ZoneInfo

from django.utils import timezone
from rest_framework import serializers
from rest_framework_mongoengine.serializers import (
    DocumentSerializer,
    EmbeddedDocumentSerializer,
)

from .models import Evento, Participante, Ticket, TicketCompra

LIMA_TZ = ZoneInfo('America/Lima')


class TicketSerializer(EmbeddedDocumentSerializer):
    tipo = serializers.CharField(
        required=True,
        allow_blank=False,
        max_length=50,
        error_messages={
            'required': 'Cada ticket debe incluir el tipo.',
            'blank': 'Cada ticket debe incluir el tipo.',
        },
    )
    precio = serializers.FloatField(
        required=True,
        error_messages={
            'required': 'Cada ticket debe incluir el precio.',
        },
    )
    cantidad = serializers.IntegerField(
        required=True,
        min_value=1,
        error_messages={
            'required': 'Cada ticket debe incluir la cantidad.',
        },
    )

    class Meta:
        model = Ticket
        fields = ('tipo', 'precio', 'cantidad')

    def validate_tipo(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError(
                'Cada ticket debe incluir el tipo.'
            )
        return value

    def validate_precio(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Cada ticket debe tener un precio mayor a 0.'
            )
        return value


class TicketCompraSerializer(EmbeddedDocumentSerializer):
    ticket_tipo = serializers.CharField(
        required=True,
        allow_blank=False,
        max_length=50,
        error_messages={
            'required': 'Cada compra debe incluir el tipo de ticket.',
            'blank': 'Cada compra debe incluir el tipo de ticket.',
        },
    )
    precio_unitario = serializers.FloatField(
        required=True,
        error_messages={
            'required': 'Cada compra debe incluir el precio unitario.',
        },
    )
    cantidad = serializers.IntegerField(
        required=True,
        min_value=1,
        error_messages={
            'required': 'Cada compra debe incluir la cantidad.',
        },
    )

    class Meta:
        model = TicketCompra
        fields = ('ticket_tipo', 'precio_unitario', 'cantidad')

    def validate_ticket_tipo(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError(
                'Cada compra debe incluir el tipo de ticket.'
            )
        return value

    def validate_precio_unitario(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Cada compra debe tener un precio unitario mayor a 0.'
            )
        return value


class ParticipanteSerializer(EmbeddedDocumentSerializer):
    nombre = serializers.CharField(
        required=True,
        allow_blank=False,
        max_length=100,
        error_messages={
            'required': 'Cada participante debe incluir su nombre.',
            'blank': 'Cada participante debe incluir su nombre.',
        },
    )
    ticket_compras = TicketCompraSerializer(
        many=True,
        required=True,
        allow_empty=False,
    )
    total_pagado = serializers.FloatField(read_only=True)

    class Meta:
        model = Participante
        fields = ('nombre', 'ticket_compras', 'total_pagado')

    def validate_nombre(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError(
                'Cada participante debe incluir su nombre.'
            )
        return value

    def validate(self, attrs):
        attrs = super().validate(attrs)
        compras = attrs.get('ticket_compras', [])

        tipos = set()
        total_pagado = 0

        for compra in compras:
            ticket_tipo = self._get_nested_value(compra, 'ticket_tipo').strip().lower()
            if ticket_tipo in tipos:
                raise serializers.ValidationError(
                    {
                        'ticket_compras': (
                            'Un participante no debe repetir el mismo tipo '
                            'de ticket en sus compras.'
                        )
                    }
                )
            tipos.add(ticket_tipo)
            total_pagado += (
                self._get_nested_value(compra, 'precio_unitario')
                * self._get_nested_value(compra, 'cantidad')
            )

        attrs['total_pagado'] = round(total_pagado, 2)
        return attrs

    def _get_nested_value(self, instance, key):
        if isinstance(instance, dict):
            return instance.get(key)
        return getattr(instance, key)


class EventoSerializer(DocumentSerializer):
    tickets = TicketSerializer(many=True, required=False, default=list)
    participantes = ParticipanteSerializer(many=True, required=False, default=list)

    class Meta:
        model = Evento
        fields = '__all__'
        read_only_fields = ('id', 'creado_en')

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        fecha = getattr(instance, 'fecha', None)
        if fecha is not None:
            dt = fecha
            if timezone.is_naive(dt):
                dt = timezone.make_aware(dt, dt_timezone.utc)
            ret['fecha'] = self.fields['fecha'].to_representation(
                dt.astimezone(LIMA_TZ)
            )
        return ret

    def validate(self, attrs):
        attrs = super().validate(attrs)

        tickets = attrs.get('tickets')

        if self.instance is None and not tickets:
            raise serializers.ValidationError(
                {'tickets': 'Debe registrar al menos un ticket para el evento.'}
            )

        if self.instance is not None and tickets is not None and len(tickets) == 0:
            raise serializers.ValidationError(
                {'tickets': 'El evento debe conservar al menos un ticket.'}
            )

        if tickets:
            self._validate_ticket_types(tickets)

        should_validate_participantes = (
            self.instance is None
            or 'tickets' in attrs
            or 'participantes' in attrs
        )
        if should_validate_participantes:
            self._validate_participantes_against_tickets(attrs, tickets)

        should_validate_capacity = (
            self.instance is None
            or 'tickets' in attrs
            or 'cupo' in attrs
        )
        if should_validate_capacity:
            self._validate_ticket_capacity(attrs, tickets)

        return attrs

    def validate_fecha(self, value):
        if timezone.is_naive(value):
            value = timezone.make_aware(value, LIMA_TZ)
        else:
            value = value.astimezone(LIMA_TZ)

        if self.instance is None and value < timezone.now():
            raise serializers.ValidationError(
                'La fecha del evento debe ser futura.'
            )
        return value

    def validate_cupo(self, value):
        if value > 10000:
            raise serializers.ValidationError(
                'El cupo no puede exceder 10,000 personas.'
            )
        return value

    def create(self, validated_data):
        tickets_data = validated_data.pop('tickets', [])
        participantes_data = validated_data.pop('participantes', [])

        evento = Evento(
            **validated_data,
            tickets=self._build_tickets(tickets_data),
            participantes=self._build_participantes(participantes_data),
        )
        evento.save()
        return evento

    def update(self, instance, validated_data):
        tickets_data = validated_data.pop('tickets', None)
        participantes_data = validated_data.pop('participantes', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if tickets_data is not None:
            # Reemplaza la lista completa para mantener consistencia.
            instance.tickets = self._build_tickets(tickets_data)

        if participantes_data is not None:
            instance.participantes = self._build_participantes(participantes_data)

        instance.save()
        return instance

    def _build_tickets(self, tickets_data):
        return [
            ticket if isinstance(ticket, Ticket) else Ticket(**ticket)
            for ticket in tickets_data
        ]

    def _build_participantes(self, participantes_data):
        participantes = []
        for participante in participantes_data:
            if isinstance(participante, Participante):
                participantes.append(participante)
                continue

            participante_fields = dict(participante)
            compras_data = participante_fields.pop('ticket_compras', [])
            ticket_compras = self._build_ticket_compras(compras_data)
            participante_fields['ticket_compras'] = ticket_compras
            participante_fields['total_pagado'] = self._calculate_total_pagado(
                ticket_compras
            )
            participantes.append(Participante(**participante_fields))
        return participantes

    def _build_ticket_compras(self, compras_data):
        return [
            compra if isinstance(compra, TicketCompra) else TicketCompra(**compra)
            for compra in compras_data
        ]

    def _calculate_total_pagado(self, ticket_compras):
        return round(
            sum(
                self._get_nested_value(compra, 'precio_unitario')
                * self._get_nested_value(compra, 'cantidad')
                for compra in ticket_compras
            ),
            2,
        )

    def _validate_ticket_types(self, tickets):
        tipos = set()
        for ticket in tickets:
            tipo = self._get_nested_value(ticket, 'tipo').strip().lower()
            if tipo in tipos:
                raise serializers.ValidationError(
                    {
                        'tickets': (
                            'Los tipos de ticket no deben repetirse '
                            'dentro del mismo evento.'
                        )
                    }
                )
            tipos.add(tipo)

    def _validate_ticket_capacity(self, attrs, tickets):
        cupo = attrs.get('cupo', getattr(self.instance, 'cupo', None))
        effective_tickets = (
            tickets if tickets is not None else getattr(self.instance, 'tickets', [])
        )

        if cupo is None or not effective_tickets:
            return

        total_tickets = sum(
            self._get_nested_value(ticket, 'cantidad') for ticket in effective_tickets
        )
        if total_tickets > cupo:
            raise serializers.ValidationError(
                {
                    'tickets': (
                        'La cantidad total de tickets no puede exceder '
                        'el cupo del evento.'
                    )
                    }
                )

    def _validate_participantes_against_tickets(self, attrs, tickets):
        effective_tickets = (
            tickets if tickets is not None else getattr(self.instance, 'tickets', [])
        )
        effective_participantes = attrs.get(
            'participantes',
            getattr(self.instance, 'participantes', []),
        )

        if not effective_tickets or not effective_participantes:
            return

        tipos_ticket = {
            self._get_nested_value(ticket, 'tipo').strip().lower()
            for ticket in effective_tickets
        }

        for participante in effective_participantes:
            compras = self._get_nested_value(participante, 'ticket_compras') or []
            for compra in compras:
                ticket_tipo = self._get_nested_value(compra, 'ticket_tipo').strip().lower()
                if ticket_tipo not in tipos_ticket:
                    raise serializers.ValidationError(
                        {
                            'participantes': (
                                'Todas las compras de tickets deben referenciar '
                                'tipos de ticket existentes en el evento.'
                            )
                        }
                    )

    def _get_nested_value(self, instance, key):
        if isinstance(instance, dict):
            return instance.get(key)
        return getattr(instance, key)
