# Script to create a .env file in the current folder

ENV_FILE=".env"

if [ -f "$ENV_FILE" ]; then
  echo ".env file already exists. Skipping creation."
else
  echo "Creating .env file..."

  cat <<EOL > $ENV_FILE
# Environment variables for AI Academic Assistant

# Azure OpenAI Config
API_VERSION=2024-12-01-preview
DEPLOYMENT=gpt-35-turbo
VAULT_URL=https://keyvaultteamf.vault.azure.net/
ENDPOINT=https://teamfopenai.openai.azure.com/

# Local dev configs
DEBUG=true

# Azure Document Intelligence
AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT=https://teamf-document-intelligence.cognitiveservices.azure.com/
EOL

  echo ".env file created successfully at $ENV_FILE"
fi
