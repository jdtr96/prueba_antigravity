import os
import requests
import msal
from django.conf import settings

class DynamicsService:
    def __init__(self):
        self.client_id = os.getenv('DYNAMICS_CLIENT_ID')
        self.client_secret = os.getenv('DYNAMICS_CLIENT_SECRET')
        self.tenant_id = os.getenv('DYNAMICS_TENANT_ID')
        self.resource_url = os.getenv('DYNAMICS_RESOURCE_URL') # https://orgname.crm.dynamics.com
        self.authority = f"https://login.microsoftonline.com/{self.tenant_id}"
    
    def _get_access_token(self):
        """
        Obtiene un token de acceso usando MSAL (Client Credentials Flow).
        """
        if not all([self.client_id, self.client_secret, self.tenant_id, self.resource_url]):
            raise ValueError("Faltan variables de entorno para Dynamics 365 (CLIENT_ID, SECRET, TENANT, RESOURCE_URL)")

        app = msal.ConfidentialClientApplication(
            self.client_id,
            authority=self.authority,
            client_credential=self.client_secret,
        )

        # El scope para Dynamics suele ser la URL + /.default
        scope = [f"{self.resource_url}/.default"]
        
        # Intentar obtener del cache o pedir uno nuevo
        result = app.acquire_token_silent(scope, account=None)
        if not result:
            result = app.acquire_token_for_client(scopes=scope)
            
        if "access_token" in result:
            return result["access_token"]
        else:
            error_description = result.get("error_description", "Unknown error")
            raise Exception(f"No se pudo obtener token de Dynamics: {error_description}")

    def check_client_exists(self, client_code):
        """
        Consulta Dynamics para ver si existe un cliente con el código dado.
        Asume que la entidad es 'accounts' o 'contacts' y el campo es 'accountnumber' o similar.
        Se debe ajustar 'entity_set' y 'filter_field' según el esquema real de Dynamics.
        """
        token = self._get_access_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "OData-MaxVersion": "4.0",
            "OData-Version": "4.0"
        }

        # EJEMPLO: Buscando en 'accounts' donde 'accountnumber' sea igual al código
        # Ajustar según tu Dataverse: accounts, contacts, leads, etc.
        entity_set = "accounts"
        filter_query = f"?$filter=accountnumber eq '{client_code}'&$select=name,accountnumber,emailaddress1"
        
        endpoint = f"{self.resource_url}/api/data/v9.2/{entity_set}{filter_query}"

        try:
            response = requests.get(endpoint, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Si 'value' tiene elementos, el cliente existe
            results = data.get('value', [])
            if results:
                return {
                    "exists": True,
                    "client": results[0] # Retornamos el primer match
                }
            else:
                return {"exists": False}
                
        except requests.RequestException as e:
            print(f"Error consultando Dynamics: {e}")
            # En un caso real querrás propagar el error o manejarlo mejor
            raise e

    def get_products(self):
        """
        Obtiene la lista de productos desde Dynamics 365.
        """
        token = self._get_access_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "OData-MaxVersion": "4.0",
            "OData-Version": "4.0"
        }

        # La entidad usualmente es 'products'.
        # Extraemos productid (ID único), name, productnumber (SKU), description y currentcost (precio)
        entity_set = "products"
        query = "?$select=productid,name,productnumber,description,currentcost"
        
        endpoint = f"{self.resource_url}/api/data/v9.2/{entity_set}{query}"

        try:
            response = requests.get(endpoint, headers=headers, timeout=15)
            response.raise_for_status()
            return response.json().get('value', [])
        except requests.RequestException as e:
            print(f"Error cargando productos de Dynamics: {e}")
            return []
