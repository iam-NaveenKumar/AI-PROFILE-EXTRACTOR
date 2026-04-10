import spacy
import re
from spacy.matcher import PhraseMatcher

class ProfileExtractor:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            # Fallback if model is not downloaded
            print("Warning: en_core_web_sm not found. Falling back to basic spaCy model if available or limited regex.")
            try:
                self.nlp = spacy.blank("en")
            except:
                self.nlp = None

        # Predefined list of common hard skills for proactive detection
        self.skill_keywords = [
            "Python", "Java", "C++", "React", "Angular", "Vue", "Node.js", "Express",
            "SQL", "NoSQL", "MongoDB", "PostgreSQL", "Docker", "Kubernetes", "AWS",
            "Azure", "GCP", "AI", "Machine Learning", "Data Science", "IT", "HTML", "CSS", "Javascript"
        ]

    def extract_name(self, text):
        """Extract name using spaCy PERSON entity or regex fallback."""
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                if ent.label_ == "PERSON":
                    return ent.text
        
        # Regex fallback: Look for "I'm [Name]", "I am [Name]", "Hi, I'm [Name]"
        patterns = [
            r"I'm\s+([A-Z][a-z]+)",
            r"I am\s+([A-Z][a-z]+)",
            r"Hi,\s+I'm\s+([A-Z][a-z]+)",
            r"Name\s+is\s+([A-Z][a-z]+)"
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return "Not found"

    def extract_skills(self, text):
        """Extract skills based on keywords and proactive matching."""
        skills = set()
        
        # 1. Proactive matching against common skills
        for skill in self.skill_keywords:
            if re.search(rf"\b{re.escape(skill)}\b", text, re.IGNORECASE):
                skills.add(skill)
        
        # 2. Extract skills following context keywords like "skilled in"
        context_patterns = [
            r"skilled in\s+([A-Z][\w\s,]+)",
            r"experienced in\s+([A-Z][\w\s,]+)",
            r"knowledge of\s+([A-Z][\w\s,]+)"
        ]
        for pattern in context_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                # Split by comma or 'and'
                found = re.split(r",|\s+and\s+", match.group(1))
                for s in found:
                    clean_s = s.strip()
                    if clean_s:
                        skills.add(clean_s)
        
        return sorted(list(skills))

    def extract_experience(self, text):
        """Extract experience patterns."""
        patterns = [
            r"(\d+\+?\s*(?:years?|yrs?))",
            r"(\d+\s*internships?)",
            r"(completed\s+\d+\s+internships?)",
            r"(worked at\s+[\w\s]+)"
        ]
        results = []
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                results.append(match.group(1))
        
        return ", ".join(results) if results else "Not found"

    def extract_education(self, text):
        """Extract education information."""
        patterns = [
            r"([A-Z][\w\s]+student)",
            r"([A-Z][\w\s]*(?:B\.Tech|Degree|B\.E|B\.Sc|M\.Tech|MBA))",
            r"(pursuing\s+[\w\s]+)",
            r"(\d+(?:st|nd|rd|th)?\s*year\s+[\w\s]+student)"
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "Not found"

    def parse(self, text):
        """Main parsing function."""
        if not text or not text.strip():
            return None
            
        return {
            "name": self.extract_name(text),
            "skills": self.extract_skills(text),
            "experience": self.extract_experience(text),
            "education": self.extract_education(text)
        }
