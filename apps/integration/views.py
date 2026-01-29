from rest_framework.views import APIView
from rest_framework.response import Response
from .models import LocalData
from .serializers import CombinedDataSerializer
from .services.external_api import ExternalAPIService
from .services.dynamics_service import DynamicsService
from .services.sync_service import ProductSyncService

class SyncProductsView(APIView):
    """
    Endpoint para disparar la sincronización manual de productos desde Dynamics.
    """
    def post(self, request):
        sync_service = ProductSyncService()
        try:
            stats = sync_service.sync_products()
            return Response({
                "status": "success",
                "message": "Sincronización finalizada",
                "stats": stats
            })
        except Exception as e:
            return Response({
                "status": "error",
                "message": str(e)
            }, status=500)

class CheckClientView(APIView):
    def get(self, request):
        client_code = request.query_params.get('code')
        if not client_code:
            return Response(
                {"error": "Parámetro 'code' es requerido"}, 
                status=400
            )

        try:
            # Instanciar servicio (requiere variables de entorno configuradas)
            service = DynamicsService()
            result = service.check_client_exists(client_code)
            return Response(result)
        except ValueError as e:
            # Error de configuración
            return Response(
                {"error": str(e), "hint": "Configura .env con credenciales de Dynamics"},
                status=501
            )
        except Exception as e:
            # Error de conexión o autenticación
            return Response(
                {"error": "Falló la comunicación con Dynamics", "details": str(e)}, 
                status=502
            )

class IntegrationView(APIView):
    def get(self, request):
        # 1. Llamar al servicio externo
        service = ExternalAPIService()
        external_users = service.get_users()
        
        # 2. Consultar BD local
        local_data = LocalData.objects.all()
        
        # 3. Combinar y serializar
        serializer = CombinedDataSerializer({
            'local_data': local_data,
            'external_users': external_users
        })
        
        return Response(serializer.data)
