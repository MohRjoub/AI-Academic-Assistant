from typing import Dict, Any
from ..generate_topics.models import CourseMaterial
class FileProcessor:
    def __init__(self):
        self.summary_visibility = {}  
        self.explanation_visibility = {}  
    
    def process_file(self, file) -> Dict[str, Any]:
        if not file:
            return {"error": "No file provided"}
        
        file_path = file.name if hasattr(file, 'name') else str(file)
        filename = self._extract_filename(file_path)
        
        title = f"📄 {filename}"
        if filename.lower().endswith(('.docx', '.pptx')):
            title += "..📋"
        
        file_type = filename.split('.')[-1].lower() if '.' in filename else 'unknown'
        
        course_material = CourseMaterial(
            title=title,
            topics=[f"Topic {i+1}" for i in range(5)],
            file_path=file_path,  
            file_type=file_type   
        )
        
        topics_html = self._generate_topics_html(course_material)
        
        return {
            "filename": filename,
            "title": title,
            "topics_html": topics_html,
            "processed": True,
            "message": "File processed successfully"
        }
       
    def _extract_filename(self, file_path: str) -> str:
        if '/' in file_path:
            return file_path.split('/')[-1]
        elif '\\' in file_path:
            return file_path.split('\\')[-1]
        return file_path
    
    def _generate_topics_html(self, course_material: CourseMaterial) -> str:
        if not course_material or not course_material.topics:
            return "<p>No topics found.</p>"
        
        html = f'''
        <div class="topics-section">
            <div class="topics-header">
                <h3>📋 Extracted Topics</h3>
                <p>Key topics identified in {course_material.title}</p>
            </div>
            <div class="document-title">
                Analyzing: <span>{course_material.title.replace('📄 ', '')}</span>
            </div>
            
            <div class="topics-grid-container">
        '''
        
        for index, topic in enumerate(course_material.topics):
            html += f'''
            <div class="topic-card" id="topic-card-{index}">
                <div class="topic-card-content">
                    <div class="topic-icon">📝</div>
                    <div class="topic-placeholder">{topic}</div>
                    <div class="topic-links">
                        <a href="#" class="summary-link">summary</a>
                        <a href="#" class="explanation-link">explaine</a>
                    </div>
                </div>
            </div>
            '''
        
        html += '''
            </div>
        </div>
        '''
        return html