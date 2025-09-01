"""Reusable service for fetching secrets from Azure Key Vault."""
import os
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient


class KeyVaultService:
    """
    Provides a minimal reusable wrapper around Azure Key Vault for fetching secrets.
    Used by SummaryService and other services to centralize secret management.
    Usage:
        kv = KeyVaultService()  # uses VAULT_URL from env
        api_key = kv.get_secret("AzureLanguageKey")
        endpoint = kv.get_secret("AzureLanguageEndpoint")
    """

    def __init__(self, vault_url: str | None = None):
        self.vault_url = vault_url or os.getenv("VAULT_URL")
        if not self.vault_url:
            raise RuntimeError(
                "VAULT_URL is not set; please configure your environment."
            )
        self._client = SecretClient(
            vault_url=self.vault_url,
            credential=DefaultAzureCredential()
        )

    def get_secret(self, name: str) -> str:
        """Fetch a secret value from Key Vault."""
        secret = self._client.get_secret(name)
        if not secret or not secret.value:
            raise RuntimeError(
                f"Secret '{name}' not found or empty in Key Vault.")
        return secret.value
