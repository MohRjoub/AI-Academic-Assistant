# summarize_topics.py
import json
import sys
import os
 
# إضافة المسار الصحيح للاستيراد
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
 
from app.bootstrap.summary_factory import build_summary_service
from app.services.Summarization.topic_summarizer import TopicSummarizer
from dotenv import load_dotenv
 
load_dotenv()
 
def main():
    try:
        service = build_summary_service()
        adapter = TopicSummarizer(service)
 
        # المسار الصحيح بالنسبة لموقع البرنامج النصي
        current_dir = os.path.dirname(__file__)
        extracted_path = os.path.join(current_dir, "extracted_topics.json")
       
        # إذا لم يوجد extracted_topics.json في المجلد الحالي، ابحث في المجلدات الأخرى
        if not os.path.exists(extracted_path):
            extracted_path = os.path.join(current_dir, "..", "..", "app", "services", "Summarization", "extracted_topics.json")
       
        if not os.path.exists(extracted_path):
            print("Error: extracted_topics.json not found!")
            return False
           
        with open(extracted_path, "r", encoding="utf-8") as f:
            data = json.load(f)
 
        summarized = adapter.run(data)
 
        # المسار الصحيح لحفظ النتيجة
        output_path = os.path.join(current_dir, "summarized_topics.json")
       
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(summarized, f, indent=2, ensure_ascii=False)
           
        print("Summarization completed successfully!")
        print(f"Output saved to: {output_path}")
        return True
       
    except Exception as e:
        print(f"Error occurred: {e}")
        import traceback
        traceback.print_exc()
        return False
 
if __name__ == "__main__":
    main()