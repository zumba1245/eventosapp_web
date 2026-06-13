from datetime import datetime
from unittest.mock import patch

from django.test import SimpleTestCase
from rest_framework import status
from rest_framework.test import APIRequestFactory

from .serializers import EventoSerializer
from .views import EventoViewSet


class EventoSerializerTicketsTests(SimpleTestCase):
    def build_payload(self, **overrides):
        payload = {
            'titulo': 'Conferencia de Arquitectura',
            'descripcion': 'Sesiones sobre diseno de software y escalabilidad.',
            'fecha': '2099-08-15T19:00:00-05:00',
            'lugar': 'Auditorio Central',
            'cupo': 120,
            'tickets': [
                {'tipo': 'General', 'precio': 35.0, 'cantidad': 90},
                {'tipo': 'VIP', 'precio': 80.0, 'cantidad': 30},
            ],
        }
        payload.update(overrides)
        return payload

    def test_requiere_al_menos_un_ticket(self):
        serializer = EventoSerializer(data=self.build_payload(tickets=[]))

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors['tickets'][0],
            'Debe registrar al menos un ticket para el evento.',
        )

    def test_requiere_tipo_en_cada_ticket(self):
        serializer = EventoSerializer(
            data=self.build_payload(
                tickets=[{'precio': 35.0, 'cantidad': 90}]
            )
        )

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors['tickets'][0]['tipo'][0],
            'Cada ticket debe incluir el tipo.',
        )

    def test_requiere_precio_en_cada_ticket(self):
        serializer = EventoSerializer(
            data=self.build_payload(
                tickets=[{'tipo': 'General', 'cantidad': 90}]
            )
        )

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors['tickets'][0]['precio'][0],
            'Cada ticket debe incluir el precio.',
        )

    def test_requiere_precio_mayor_a_cero_en_cada_ticket(self):
        serializer = EventoSerializer(
            data=self.build_payload(
                tickets=[{'tipo': 'General', 'precio': 0, 'cantidad': 90}]
            )
        )

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors['tickets'][0]['precio'][0],
            'Cada ticket debe tener un precio mayor a 0.',
        )

    def test_requiere_cantidad_en_cada_ticket(self):
        serializer = EventoSerializer(
            data=self.build_payload(
                tickets=[{'tipo': 'General', 'precio': 35.0}]
            )
        )

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors['tickets'][0]['cantidad'][0],
            'Cada ticket debe incluir la cantidad.',
        )

    def test_rechaza_tipos_de_ticket_duplicados(self):
        serializer = EventoSerializer(
            data=self.build_payload(
                tickets=[
                    {'tipo': 'General', 'precio': 35.0, 'cantidad': 60},
                    {'tipo': 'general', 'precio': 50.0, 'cantidad': 20},
                ]
            )
        )

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors['tickets'][0],
            'Los tipos de ticket no deben repetirse dentro del mismo evento.',
        )

    def test_rechaza_si_la_cantidad_total_supera_el_cupo(self):
        serializer = EventoSerializer(
            data=self.build_payload(
                cupo=50,
                tickets=[
                    {'tipo': 'General', 'precio': 35.0, 'cantidad': 40},
                    {'tipo': 'VIP', 'precio': 80.0, 'cantidad': 20},
                ],
            )
        )

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors['tickets'][0],
            'La cantidad total de tickets no puede exceder el cupo del evento.',
        )

    @patch('eventos.serializers.Evento.save', autospec=True)
    def test_calcula_total_pagado_de_participante_con_ticket_compras(
        self,
        mocked_save,
    ):
        serializer = EventoSerializer(
            data=self.build_payload(
                participantes=[
                    {
                        'nombre': 'Ana',
                        'ticket_compras': [
                            {
                                'ticket_tipo': 'General',
                                'precio_unitario': 35.0,
                                'cantidad': 2,
                            },
                            {
                                'ticket_tipo': 'VIP',
                                'precio_unitario': 80.0,
                                'cantidad': 1,
                            },
                        ],
                    }
                ]
            )
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)

        evento = serializer.save()

        mocked_save.assert_called_once()
        self.assertEqual(len(evento.participantes), 1)
        self.assertEqual(evento.participantes[0].total_pagado, 150.0)

    def test_rechaza_compras_de_ticket_inexistente_en_participante(self):
        serializer = EventoSerializer(
            data=self.build_payload(
                participantes=[
                    {
                        'nombre': 'Luis',
                        'ticket_compras': [
                            {
                                'ticket_tipo': 'Box',
                                'precio_unitario': 100.0,
                                'cantidad': 1,
                            }
                        ],
                    }
                ]
            )
        )

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors['participantes'][0],
            (
                'Todas las compras de tickets deben referenciar '
                'tipos de ticket existentes en el evento.'
            ),
        )

    def test_rechaza_compra_repetida_del_mismo_tipo_para_un_participante(self):
        serializer = EventoSerializer(
            data=self.build_payload(
                participantes=[
                    {
                        'nombre': 'Marta',
                        'ticket_compras': [
                            {
                                'ticket_tipo': 'General',
                                'precio_unitario': 35.0,
                                'cantidad': 1,
                            },
                            {
                                'ticket_tipo': 'general',
                                'precio_unitario': 35.0,
                                'cantidad': 2,
                            },
                        ],
                    }
                ]
            )
        )

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors['participantes'][0]['ticket_compras'][0],
            (
                'Un participante no debe repetir el mismo tipo '
                'de ticket en sus compras.'
            ),
        )

    @patch('eventos.serializers.Evento.save', autospec=True)
    def test_guarda_evento_con_lista_embebida_de_tickets(self, mocked_save):
        serializer = EventoSerializer(data=self.build_payload())

        self.assertTrue(serializer.is_valid(), serializer.errors)

        evento = serializer.save()

        mocked_save.assert_called_once()
        self.assertEqual(len(evento.tickets), 2)
        self.assertEqual(evento.tickets[0].tipo, 'General')
        self.assertEqual(evento.tickets[1].cantidad, 30)

    @patch('eventos.serializers.Evento.save', autospec=True)
    def test_actualiza_evento_reemplazando_tickets(self, mocked_save):
        evento = EventoViewSetCreateTests.build_event_instance()
        serializer = EventoSerializer(
            instance=evento,
            data={
                'titulo': 'Festival Tecnologico Actualizado',
                'tickets': [
                    {'tipo': 'Platinum', 'precio': 120.0, 'cantidad': 25},
                ],
            },
            partial=True,
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)

        updated = serializer.save()

        mocked_save.assert_called_once()
        self.assertEqual(updated.titulo, 'Festival Tecnologico Actualizado')
        self.assertEqual(len(updated.tickets), 1)
        self.assertEqual(updated.tickets[0].tipo, 'Platinum')
        self.assertEqual(updated.tickets[0].cantidad, 25)


class EventoViewSetCreateTests(SimpleTestCase):
    @staticmethod
    def build_event_instance():
        from .models import Evento, Ticket

        return Evento(
            titulo='Festival Tecnologico',
            descripcion='Charlas y talleres durante todo el dia.',
            fecha=datetime.fromisoformat('2099-10-12T16:00:00-05:00'),
            lugar='Centro de Convenciones',
            cupo=150,
            tickets=[
                Ticket(tipo='General', precio=45.0, cantidad=100),
                Ticket(tipo='VIP', precio=90.0, cantidad=50),
            ],
        )

    def setUp(self):
        self.factory = APIRequestFactory()
        self.view = EventoViewSet.as_view({'post': 'create'})
        self.partial_update_view = EventoViewSet.as_view({'patch': 'partial_update'})

    def build_payload(self):
        return {
            'titulo': 'Festival Tecnologico',
            'descripcion': 'Charlas y talleres durante todo el dia.',
            'fecha': '2099-10-12T16:00:00-05:00',
            'lugar': 'Centro de Convenciones',
            'cupo': 150,
            'tickets': [
                {'tipo': 'General', 'precio': 45.0, 'cantidad': 100},
                {'tipo': 'VIP', 'precio': 90.0, 'cantidad': 50},
            ],
        }

    @patch('eventos.serializers.Evento.save', autospec=True)
    def test_crea_evento_con_tickets_desde_el_endpoint(self, mocked_save):
        request = self.factory.post(
            '/api/eventos/',
            self.build_payload(),
            format='json',
        )

        response = self.view(request)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(response.data['tickets']), 2)
        self.assertEqual(response.data['tickets'][0]['tipo'], 'General')
        self.assertEqual(response.data['tickets'][1]['cantidad'], 50)
        mocked_save.assert_called_once()

    @patch('eventos.serializers.Evento.save', autospec=True)
    def test_crea_evento_con_participantes_y_ticket_compras_desde_el_endpoint(
        self,
        mocked_save,
    ):
        payload = self.build_payload()
        payload['participantes'] = [
            {
                'nombre': 'Ana',
                'ticket_compras': [
                    {
                        'ticket_tipo': 'General',
                        'precio_unitario': 45.0,
                        'cantidad': 2,
                    }
                ],
            }
        ]

        request = self.factory.post('/api/eventos/', payload, format='json')

        response = self.view(request)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['participantes'][0]['nombre'], 'Ana')
        self.assertEqual(
            response.data['participantes'][0]['ticket_compras'][0]['ticket_tipo'],
            'General',
        )
        self.assertEqual(response.data['participantes'][0]['total_pagado'], 90.0)
        mocked_save.assert_called_once()

    @patch('eventos.views.EventoViewSet.get_object')
    @patch('eventos.serializers.Evento.save', autospec=True)
    def test_actualiza_evento_reemplazando_tickets_desde_el_endpoint(
        self,
        mocked_save,
        mocked_get_object,
    ):
        mocked_get_object.return_value = self.build_event_instance()
        request = self.factory.patch(
            '/api/eventos/abc123/',
            {
                'tickets': [
                    {'tipo': 'General', 'precio': 50.0, 'cantidad': 70},
                    {'tipo': 'Box', 'precio': 150.0, 'cantidad': 10},
                ]
            },
            format='json',
        )

        response = self.partial_update_view(request, id='abc123')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['tickets']), 2)
        self.assertEqual(response.data['tickets'][0]['cantidad'], 70)
        self.assertEqual(response.data['tickets'][1]['tipo'], 'Box')
        mocked_save.assert_called_once()
