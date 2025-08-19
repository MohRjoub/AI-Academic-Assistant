import os
from dotenv import load_dotenv
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential
from models.preprocess import Preprocessor

load_dotenv() # we will reblace this with azure key vault

ENDPOINT = os.getenv("AZURE_ENDPOINT")
API_KEY = os.getenv("AZURE_API_KEY")
PROJECT_NAME = os.getenv("AZURE_PROJECT_NAME")
DEPLOYMENT_NAME = os.getenv("AZURE_DEPLOYMENT_NAME")

class PrePostProcessor:
    """Class for preprocessing and postprocessing"""
    def __init__(self):
        self.preprocessor = Preprocessor()

    def preprocess(self, texts=None):
        if texts is None:
            texts = self.preprocessor.get_training_data()
        else:
            texts = [self.preprocessor.preprocess_text(t) for t in texts]
        return texts

    def postprocess(self, results):
        processed_results = []
        for r in results:
            if r is None:
                processed_results.append([])
                continue
            try:
                topics = [cat.category for cat in r[0].classifications]
                processed_results.append(topics)
            except Exception:
                processed_results.append([])
        return processed_results

class TopicGenerator:
    """Main class to generate topics using Azure Custom Text Classification"""
    def __init__(self, endpoint, api_key, project_name, deployment_name):
        self.endpoint = endpoint
        self.api_key = api_key
        self.project_name = project_name
        self.deployment_name = deployment_name
        self.client = self.authenticate_client()
        self.processor = PrePostProcessor()

    def authenticate_client(self):
        credential = AzureKeyCredential(self.api_key)
        client = TextAnalyticsClient(endpoint=self.endpoint, credential=credential)
        return client

    def generate_topics(self, texts=None):
        texts = self.processor.preprocess(texts)
        results = []
        for text in texts:
            try:
                response = self.client.analyze_text(
                    project_name=self.project_name,
                    deployment_name=self.deployment_name,
                    input_texts=[text]
                )
                results.append(response)
            except Exception as e:
                print("Error:", e)
                results.append(None)
        return self.processor.postprocess(results)

if __name__ == "__main__":
    generator = TopicGenerator(ENDPOINT, API_KEY, PROJECT_NAME, DEPLOYMENT_NAME)
    topics = generator.generate_topics() 

