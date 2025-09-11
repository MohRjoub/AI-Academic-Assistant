from app.services.Summarization.summary_service import SummaryService
from app.services.key_vault_service import KeyVaultService
 
def build_summary_service(vault_url: str | None = None) -> SummaryService:
    """
   
    Args:
        vault_url (str | None): رابط Key Vault، إذا كان None سيستخدم VAULT_URL من البيئة
   
    Returns:
        SummaryService: instance of SummaryService configured with credentials
    """
    kv = KeyVaultService(vault_url)  # uses VAULT_URL if None
    endpoint = kv.get_secret("AzureLanguageEndpoint")
    key = kv.get_secret("AzureLanguageKey")
    return SummaryService(endpoint, key)