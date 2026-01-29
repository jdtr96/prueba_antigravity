from celery import shared_task
from .services.sync_service import ProductSyncService
import logging

logger = logging.getLogger(__name__)

@shared_task
def sync_products_task():
    """
    Tarea programada para sincronizar productos con Dynamics 365.
    """
    logger.info("Iniciando tarea periódica de sincronización de productos...")
    try:
        sync_service = ProductSyncService()
        stats = sync_service.sync_products()
        logger.info(f"Sincronización exitosa: {stats}")
        return stats
    except Exception as e:
        logger.error(f"Error en la tarea de sincronización: {str(e)}")
        raise
