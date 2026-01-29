from django.core.management.base import BaseCommand
from apps.integration.services.sync_service import ProductSyncService

class Command(BaseCommand):
    help = 'Sincroniza los productos desde Dynamics 365 a la base de datos local'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Iniciando sincronización de productos...'))
        
        try:
            sync_service = ProductSyncService()
            stats = sync_service.sync_products()
            
            self.stdout.write(self.style.SUCCESS(
                f"Sincronización completada exitosamente.\n"
                f"Resumen:\n"
                f"- Total obtenidos: {stats['total_fetched']}\n"
                f"- Creados: {stats['created']}\n"
                f"- Actualizados: {stats['updated']}\n"
                f"- Sin cambios: {stats['unchanged']}"
            ))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error durante la sincronización: {str(e)}"))
