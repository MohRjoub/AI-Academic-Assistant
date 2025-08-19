import os

class Preprocessor:
    def __init__(self, folder_path='models/sample_data'):
        self.folder_path = folder_path

    def load_study_material(self):
        """Load all text files from the sample_data folder"""
        texts = []
        for filename in os.listdir(self.folder_path):
            if filename.endswith(".txt"):
                with open(os.path.join(self.folder_path, filename), "r", encoding="utf-8") as f:
                    texts.append(f.read())
        return texts

    def preprocess_text(self, text):
        """Simple preprocessing: lowercase, remove extra spaces"""
        text = " ".join(text.lower().split())
        return text

    def get_training_data(self):
        raw_texts = self.load_study_material()
        return [self.preprocess_text(t) for t in raw_texts]

if __name__ == "__main__":
    pre = Preprocessor()
    data = pre.get_training_data()

