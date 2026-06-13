"""
🎛️  Views — lógica del CRUD vía ViewSets.

🎯 Puntos didácticos:
   • `ModelViewSet` de rest_framework_mongoengine nos da GRATIS:
       - list()     → GET    /eventos/
       - create()   → POST   /eventos/
       - retrieve() → GET    /eventos/{id}/
       - update()   → PUT    /eventos/{id}/
       - partial_update() → PATCH /eventos/{id}/
       - destroy()  → DELETE /eventos/{id}/
   • Añadimos acciones extra con @action.
"""

from rest_framework_mongoengine.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status

from .models import Evento
from .serializers import EventoSerializer


class EventoViewSet(ModelViewSet):
    """CRUD completo de eventos + acciones personalizadas."""

    lookup_field = 'id'             # Usar el _id de MongoDB en la URL
    serializer_class = EventoSerializer
    queryset = Evento.objects.all()

    # 🔎 Filtro simple: permite listar solo eventos activos con ?activo=true
    def get_queryset(self):
        qs = Evento.objects.all()
        activo = self.request.query_params.get('activo')
        if activo is not None:
            qs = qs.filter(activo=(activo.lower() == 'true'))
        return qs

    def create(self, request, *args, **kwargs):
        """
        Permite crear eventos enviando tickets embebidos en el mismo payload.

        Ejemplo esperado:
        {
            "titulo": "Concierto",
            "descripcion": "Evento en vivo",
            "fecha": "2026-05-20T18:00:00-05:00",
            "lugar": "Auditorio",
            "cupo": 100,
            "tickets": [
                {"tipo": "General", "precio": 35, "cantidad": 80},
                {"tipo": "VIP", "precio": 60, "cantidad": 20}
            ]
        }
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        evento = serializer.save()

        output_serializer = self.get_serializer(evento)
        headers = self.get_success_headers(output_serializer.data)
        return Response(
            output_serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers,
        )

    def update(self, request, *args, **kwargs):
        """
        Permite editar eventos junto con sus tickets.

        Si el payload incluye `tickets`, la lista anterior se reemplaza
        completamente para mantener consistencia.
        """
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(
            instance,
            data=request.data,
            partial=partial,
        )
        serializer.is_valid(raise_exception=True)
        evento = serializer.save()
        return Response(self.get_serializer(evento).data, status=status.HTTP_200_OK)

    # ➕ Acción extra: alternar estado activo/inactivo
    #    Ruta: POST /api/eventos/{id}/toggle/
    @action(detail=True, methods=['post'])
    def toggle(self, request, id=None):
        evento = self.get_object()
        evento.activo = not evento.activo
        evento.save()
        return Response(
            {'id': str(evento.id), 'activo': evento.activo},
            status=status.HTTP_200_OK,
        )
