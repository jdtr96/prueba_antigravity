from ..models import Product
from .dynamics_service import DynamicsService
from django.utils import timezone

class ProductSyncService:
    """
    Servicio encargado de sincronizar productos entre Dynamics 365 y la base de datos local.
    """
    def sync_products(self):
        dynamics_service = DynamicsService()
        external_products = dynamics_service.get_products()
        
        results = {
            "created": 0,
            "updated": 0,
            "unchanged": 0,
            "total_fetched": len(external_products)
        }
        
        for ext_prod in external_products:
            dyn_id = ext_prod.get('productid')
            name = ext_prod.get('name', '')
            sku = ext_prod.get('productnumber', '')
            description = ext_prod.get('description', '')
            # En Dynamics el precio puede venir como Decimal o Float
            price = ext_prod.get('currentcost') or 0.0

            # Intentar obtener el producto local
            product, created = Product.objects.get_or_create(
                dynamics_id=dyn_id,
                defaults={
                    'name': name,
                    'sku': sku,
                    'description': description,
                    'price': price
                }
            )

            if created:
                results["created"] += 1
            else:
                # Si ya existía, comparamos atributos para ver si requiere actualización
                has_changes = False
                
                if product.name != name:
                    product.name = name
                    has_changes = True
                
                if product.sku != sku:
                    product.sku = sku
                    has_changes = True
                
                if (product.description or '') != (description or ''):
                    product.description = description
                    has_changes = True
                
                # Comparación de precios (evitando problemas de precisión decimal si fuera necesario)
                if float(product.price) != float(price):
                    product.price = price
                    has_changes = True
                
                if has_changes:
                    product.save()
                    results["updated"] += 1
                else:
                    # Actualizamos el timestamp de sincronización aunque no haya cambios
                    product.save(update_fields=['last_sync'])
                    results["unchanged"] += 1
                    
        return results
