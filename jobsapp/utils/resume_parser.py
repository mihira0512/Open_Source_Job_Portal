"""
Resume Parser Module
Extracts text and structured information from resume files (PDF, DOCX, TXT)
Uses spaCy and other NLP tools for skill and experience extraction
"""

import logging
import re
from typing import Dict, List, Tuple, Optional
from pathlib import Path

try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False

logger = logging.getLogger(__name__)


class ResumeParser:
    """
    Parse resume files and extract structured information
    Supports PDF, DOCX, and TXT formats
    """
    
    # Common skill keywords
    PROGRAMMING_SKILLS = {
        'python', 'java', 'javascript', 'typescript', 'cpp', 'c++', 'c#', 'csharp',
        'php', 'ruby', 'swift', 'kotlin', 'go', 'golang', 'rust', 'scala', 'r',
        'matlab', 'perl', 'objective-c', 'objectivec', 'groovy', 'haskell',
        'clojure', 'elixir', 'erlang', 'julia', 'lua', 'shell', 'bash', 'powershell',
    }
    
    WEB_FRAMEWORKS = {
        'django', 'flask', 'fastapi', 'react', 'angular', 'vue', 'nextjs', 'next.js',
        'svelte', 'ember', 'backbone', 'polymer', 'spring', 'springboot', 'laravel',
        'symfony', 'rails', 'sinatra', 'gin', 'echo', 'actix', 'rocket', 'axum',
        'express', 'nestjs', 'hapi', 'koa', 'nuxt', 'gatsby', 'remix',
    }
    
    DATABASE_SKILLS = {
        'sql', 'mysql', 'postgresql', 'postgres', 'mariadb', 'sqlite', 'oracle',
        'mongodb', 'cassandra', 'redis', 'elasticsearch', 'dynamodb', 'firestore',
        'couchdb', 'neo4j', 'influxdb', 'timescaledb', 'cockroachdb', 'spanner',
    }
    
    CLOUD_SKILLS = {
        'aws', 'azure', 'gcp', 'google cloud', 'heroku', 'firebase', 'digitalocean',
        'linode', 'vultr', 'docker', 'kubernetes', 'openshift', 'rancher',
    }
    
    AI_ML_SKILLS = {
        'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'sklearn', 'pandas',
        'numpy', 'scipy', 'opencv', 'transformers', 'hugging face', 'bert',
        'gpt', 'llm', 'large language model', 'neural network', 'cnn', 'rnn',
        'lstm', 'gan', 'reinforcement learning', 'supervised learning',
        'unsupervised learning', 'classification', 'regression', 'clustering',
        'xgboost', 'lightgbm', 'catboost', 'random forest', 'gradient boosting',
    }
    
    DEVOPS_SKILLS = {
        'jenkins', 'gitlab-ci', 'github actions', 'circleci', 'travis ci',
        'bamboo', 'teamcity', 'drone', 'argocd', 'flux', 'helm', 'kustomize',
        'terraform', 'ansible', 'puppet', 'chef', 'saltstack', 'packer',
        'vagrant', 'prometheus', 'grafana', 'elk', 'elasticsearch', 'logstash',
        'kibana', 'datadog', 'new relic', 'splunk', 'nagios', 'zabbix',
        'ci/cd', 'continuous integration', 'continuous deployment',
    }
    
    TESTING_SKILLS = {
        'pytest', 'unittest', 'nose', 'jest', 'mocha', 'chai', 'jasmine',
        'selenium', 'cypress', 'puppeteer', 'playwright', 'webdriver',
        'junit', 'testng', 'cucumber', 'behave', 'robot framework',
        'postman', 'insomnia', 'jmeter', 'gatling', 'locust', 'k6',
        'test automation', 'integration testing', 'unit testing', 'e2e testing',
        'performance testing', 'load testing', 'stress testing', 'tdd', 'bdd',
    }
    
    OTHER_SKILLS = {
        'git', 'github', 'gitlab', 'bitbucket', 'subversion', 'svn', 'mercurial',
        'machine learning', 'deep learning', 'nlp', 'natural language processing',
        'computer vision', 'ai', 'artificial intelligence',
        'data science', 'analytics', 'business intelligence', 'tableau', 'power bi',
        'looker', 'metabase', 'superset', 'qlik',
        'agile', 'scrum', 'kanban', 'jira', 'confluence', 'slack', 'asana',
        'trello', 'monday', 'notion', 'linear',
        'restful api', 'rest api', 'graphql', 'grpc', 'soap', 'websocket',
        'microservices', 'monolith', 'serverless', 'lambda', 'api gateway',
        'oauth', 'jwt', 'saml', 'sso', 'authentication', 'authorization',
        'encryption', 'ssl', 'tls', 'https', 'security', 'penetration testing',
        'owasp', 'vulnerability assessment', 'web security',
    }
    
    # All skills combined
    ALL_SKILLS = (
        PROGRAMMING_SKILLS | WEB_FRAMEWORKS | DATABASE_SKILLS |
        CLOUD_SKILLS | AI_ML_SKILLS | DEVOPS_SKILLS | TESTING_SKILLS | OTHER_SKILLS
    )
    
    # Experience keywords
    EXPERIENCE_KEYWORDS = {
        'year': r'\d+\s*(?:years?|yrs?)\s*(?:of\s*)?experience',
        'months': r'\d+\s*(?:months?|mos?)\s*(?:of\s*)?experience',
        'duration': r'(?:19|20)\d{2}\s*-\s*(?:present|current|19|20)\d{2}',
    }
    
    # Education keywords
    EDUCATION_KEYWORDS = {
        'degrees': [
            r'(?:b\.?a\.?|bachelor)',
            r'(?:m\.?a\.?|master)',
            r'(?:b\.?s\.?|bachelor of science)',
            r'(?:m\.?s\.?|master of science)',
            r'(?:b\.?t\.?|bachelor of technology)',
            r'(?:m\.?t\.?|master of technology)',
            r'(?:ph\.?d\.?|doctorate)',
            r'diploma',
            r'certification',
        ],
        'fields': [
            'computer science', 'information technology', 'software engineering',
            'electrical engineering', 'mechanical engineering', 'civil engineering',
            'data science', 'machine learning', 'business administration', 'mba',
            'mathematics', 'physics', 'chemistry', 'biology', 'psychology',
        ]
    }
    
    # Configuration
    MAX_FILE_SIZE_MB = 5
    ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.doc', '.txt'}
    
    def __init__(self):
        """Initialize the resume parser"""
        self.nlp = None
        if SPACY_AVAILABLE:
            try:
                import spacy
                self.nlp = spacy.load('en_core_web_sm')
            except Exception as e:
                logger.warning(f"Could not load spaCy model: {str(e)}")
    
    def validate_file(self, file_path_or_obj, max_size_mb: Optional[int] = None) -> Tuple[bool, str]:
        """
        Validate resume file before parsing
        
        Args:
            file_path_or_obj: File path or file-like object
            max_size_mb: Maximum file size in MB (default: 5MB)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        max_size = (max_size_mb or self.MAX_FILE_SIZE_MB) * 1024 * 1024
        
        # Check file extension
        if isinstance(file_path_or_obj, str):
            file_path = Path(file_path_or_obj)
            
            if not file_path.exists():
                return False, "File does not exist"
            
            if file_path.suffix.lower() not in self.ALLOWED_EXTENSIONS:
                return False, f"Unsupported file type: {file_path.suffix}. Allowed: {', '.join(self.ALLOWED_EXTENSIONS)}"
            
            # Check file size
            if file_path.stat().st_size > max_size:
                return False, f"File size exceeds {max_size_mb or self.MAX_FILE_SIZE_MB}MB limit"
        else:
            # File-like object
            if hasattr(file_path_or_obj, 'name'):
                file_ext = Path(file_path_or_obj.name).suffix.lower()
                if file_ext not in self.ALLOWED_EXTENSIONS:
                    return False, f"Unsupported file type: {file_ext}. Allowed: {', '.join(self.ALLOWED_EXTENSIONS)}"
            
            # Check size for file-like objects
            if hasattr(file_path_or_obj, 'size'):
                if file_path_or_obj.size > max_size:
                    return False, f"File size exceeds {max_size_mb or self.MAX_FILE_SIZE_MB}MB limit"
        
        return True, ""
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """
        Extract text from PDF file
        
        Args:
            file_path: Path to PDF file or file-like object
            
        Returns:
            Extracted text
        """
        if not PDF_AVAILABLE:
            logger.warning("PyPDF2 not available for PDF parsing")
            return ""
        
        try:
            if isinstance(file_path, str):
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)  # type: ignore
                    text = ""
                    for page in pdf_reader.pages:
                        text += page.extract_text()
                    return text
            else:
                # Handle file-like objects
                pdf_reader = PyPDF2.PdfReader(file_path)  # type: ignore
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                return text
        except Exception as e:
            logger.error(f"Error extracting PDF text: {str(e)}")
            return ""
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """
        Extract text from DOCX file
        
        Args:
            file_path: Path to DOCX file or file-like object
            
        Returns:
            Extracted text
        """
        if not DOCX_AVAILABLE:
            logger.warning("python-docx not available for DOCX parsing")
            return ""
        
        try:
            if isinstance(file_path, str):
                doc = Document(file_path)  # type: ignore
            else:
                doc = Document(file_path)  # type: ignore
            
            text = "\n".join([para.text for para in doc.paragraphs])
            return text
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {str(e)}")
            return ""
    
    def extract_text_from_file(self, file_path_or_obj) -> str:
        """
        Extract text from any supported file format
        
        Args:
            file_path_or_obj: File path or file-like object
            
        Returns:
            Extracted text
        """
        if isinstance(file_path_or_obj, str):
            file_ext = Path(file_path_or_obj).suffix.lower()
        else:
            file_ext = Path(file_path_or_obj.name).suffix.lower() if hasattr(file_path_or_obj, 'name') else ''
        
        if file_ext == '.pdf':
            return self.extract_text_from_pdf(file_path_or_obj)
        elif file_ext in ['.docx', '.doc']:
            return self.extract_text_from_docx(file_path_or_obj)
        elif file_ext == '.txt':
            if isinstance(file_path_or_obj, str):
                with open(file_path_or_obj, 'r', encoding='utf-8') as f:
                    return f.read()
            else:
                return file_path_or_obj.read().decode('utf-8', errors='ignore')
        else:
            logger.warning(f"Unsupported file format: {file_ext}")
            return ""
    
    def extract_skills(self, text: str) -> List[str]:
        """
        Extract skills from resume text
        
        Args:
            text: Resume text
            
        Returns:
            List of extracted skills
        """
        text_lower = text.lower()
        found_skills = set()
        
        for skill in self.ALL_SKILLS:
            # Use word boundaries for more accurate matching
            if re.search(r'\b' + re.escape(skill) + r'\b', text_lower):
                found_skills.add(skill.title())
        
        return sorted(list(found_skills))
    
    def extract_experience_years(self, text: str) -> int:
        """
        Extract years of experience from resume text
        
        Args:
            text: Resume text
            
        Returns:
            Estimated years of experience
        """
        text_lower = text.lower()
        years = []
        
        # Look for "X years of experience" pattern
        year_matches = re.findall(r'(\d+)\s*(?:years?|yrs?)\s*(?:of\s*)?experience', text_lower)
        if year_matches:
            years.extend([int(y) for y in year_matches])
        
        # Look for date ranges
        date_matches = re.findall(r'(19|20)(\d{2})\s*[-–]\s*(?:present|current|(?:19|20)(\d{2}))', text_lower)
        for match in date_matches:
            try:
                start_year = int(match[0] + match[1])
                if match[2]:
                    end_year = int(match[0] + match[2])
                else:
                    from datetime import datetime
                    end_year = datetime.now().year
                years.append(end_year - start_year)
            except:
                pass
        
        return int(max(years)) if years else 0
    
    def extract_education(self, text: str) -> List[Dict]:
        """
        Extract education information
        
        Args:
            text: Resume text
            
        Returns:
            List of education entries
        """
        education_entries = []
        text_lower = text.lower()
        
        # Look for common degree patterns
        degrees_found = set()
        for degree_pattern in self.EDUCATION_KEYWORDS['degrees']:
            matches = re.finditer(degree_pattern, text_lower)
            for match in matches:
                start = max(0, match.start() - 50)
                end = min(len(text), match.end() + 100)
                context = text[start:end]
                
                # Extract field of study
                field = "Not Specified"
                for field_pattern in self.EDUCATION_KEYWORDS['fields']:
                    if field_pattern in context.lower():
                        field = field_pattern.title()
                        break
                
                degree = match.group(0).title()
                degrees_found.add((degree, field))
        
        for degree, field in degrees_found:
            education_entries.append({
                'degree': degree,
                'field': field,
            })
        
        return education_entries
    
    def extract_key_phrases(self, text: str) -> List[str]:
        """
        Extract key phrases from resume using spaCy
        
        Args:
            text: Resume text
            
        Returns:
            List of key phrases
        """
        if not self.nlp:
            return []
        
        try:
            # Limit text to first 5000 characters for performance
            text_sample = text[:5000]
            doc = self.nlp(text_sample)
            
            phrases = set()
            # Extract noun phrases
            for token in doc:
                if token.pos_ in ['NOUN', 'PROPN'] and len(token.text) > 3:
                    phrases.add(token.text)
            
            return sorted(list(phrases))[:20]  # Return top 20
        except Exception as e:
            logger.error(f"Error extracting key phrases: {str(e)}")
            return []
    
    def extract_contact_info(self, text: str) -> Dict[str, Optional[str]]:
        """
        Extract contact information
        
        Args:
            text: Resume text
            
        Returns:
            Dict with email and phone
        """
        contact: Dict[str, Optional[str]] = {'email': None, 'phone': None}
        
        # Extract email
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
        if email_match:
            contact['email'] = email_match.group(0)
        
        # Extract phone
        phone_match = re.search(r'(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}', text)
        if phone_match:
            contact['phone'] = phone_match.group(0)
        
        return contact
    
    def parse_resume(self, file_path_or_obj, validate: bool = True) -> Dict:
        """
        Complete resume parsing with validation
        
        Args:
            file_path_or_obj: File path or file-like object
            validate: Whether to validate file before parsing (default: True)
            
        Returns:
            Comprehensive resume data
            
        Raises:
            ValueError: If file validation fails
        """
        # Validate file
        if validate:
            is_valid, error_message = self.validate_file(file_path_or_obj)
            if not is_valid:
                raise ValueError(error_message)
        
        # Extract text
        text = self.extract_text_from_file(file_path_or_obj)
        
        if not text:
            return {
                'text': '',
                'skills': [],
                'experience_years': 0,
                'education': [],
                'key_phrases': [],
                'contact': {'email': None, 'phone': None},
                'summary': '',
            }
        
        return {
            'text': text,
            'skills': self.extract_skills(text),
            'experience_years': self.extract_experience_years(text),
            'education': self.extract_education(text),
            'key_phrases': self.extract_key_phrases(text),
            'contact': self.extract_contact_info(text),
            'summary': text[:500],  # First 500 characters as summary
        }


# Singleton instance
_parser_instance = None


def get_resume_parser():
    """Get or create a resume parser instance"""
    global _parser_instance
    if _parser_instance is None:
        _parser_instance = ResumeParser()
    return _parser_instance
