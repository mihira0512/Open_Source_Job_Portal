"""
AI Job Matcher & Recommendation Engine
Provides intelligent job recommendations based on user profile and skills
"""

from typing import List, Dict, Tuple, Optional
import logging
import numpy as np

try:
    from sentence_transformers import SentenceTransformer, util
    RECOMMENDATION_AVAILABLE = True
except ImportError:
    RECOMMENDATION_AVAILABLE = False

from django.core.cache import cache

from jobsapp.models import Job
from .models import JobRecommendation, ResumeAnalysis

logger = logging.getLogger(__name__)


class JobRecommendationEngine:
    """
    Intelligent job recommendation system using semantic similarity
    Recommends jobs based on user skills, experience, and preferences
    
    Uses singleton pattern and caching for optimal performance
    """
    
    _instance = None
    _model = None
    
    def __new__(cls):
        """Singleton pattern to ensure only one instance exists"""
        if cls._instance is None:
            cls._instance = super(JobRecommendationEngine, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize the recommendation engine"""
        if not RECOMMENDATION_AVAILABLE:
            raise ImportError("sentence-transformers is not installed. Install with: pip install sentence-transformers")
        
        # Load model only once (singleton)
        if JobRecommendationEngine._model is None:
            logger.info("Loading SentenceTransformer model...")
            JobRecommendationEngine._model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
            logger.info("SentenceTransformer model loaded successfully")
    
    @property
    def model(self):
        """Get the shared model instance"""
        return JobRecommendationEngine._model
    
    def get_user_profile_text(self, user) -> str:
        """
        Generate a comprehensive profile text from user data
        
        Args:
            user: User object
            
        Returns:
            Concatenated profile text for embedding
        """
        try:
            resume_analysis = ResumeAnalysis.objects.get(user=user)
            skills = ' '.join(resume_analysis.extracted_skills)
            education = ' '.join([f"{ed.get('degree', '')} in {ed.get('field', '')}" 
                                for ed in resume_analysis.education])
            job_titles = ' '.join(resume_analysis.job_titles)
            experience = f"{resume_analysis.years_of_experience} years of experience"
            
            profile_text = f"{skills} {job_titles} {experience} {education}".lower()
        except ResumeAnalysis.DoesNotExist:
            # Fallback if no resume analysis
            profile_text = f"{user.get_full_name()} {user.email}".lower()
        
        return profile_text
    
    def embed_job(self, job: Job) -> np.ndarray:
        """
        Create an embedding vector for a job with caching
        Cache key includes job ID and updated_at timestamp for cache invalidation
        
        Args:
            job: Job object
            
        Returns:
            Embedding vector (cached for 1 hour)
        """
        # Create cache key with timestamp to auto-invalidate when job is updated
        cache_key = f"job_embedding_{job.id}_{int(job.updated_at.timestamp())}"
        
        # Try to get from cache
        cached_embedding = cache.get(cache_key)
        if cached_embedding is not None:
            return cached_embedding
        
        # Generate new embedding
        job_text = f"{job.title} {job.description} {job.category} {job.company_name}".lower()
        embedding = self.model.encode(job_text, convert_to_tensor=True)
        
        # Cache for 1 hour (3600 seconds)
        cache.set(cache_key, embedding, 3600)
        
        return embedding
    
    def embed_profile(self, profile_text: str, user_id: int = None) -> np.ndarray:
        """
        Create an embedding vector for a user profile with caching
        
        Args:
            profile_text: User profile text
            user_id: Optional user ID for caching
            
        Returns:
            Embedding vector (cached for 30 minutes if user_id provided)
        """
        if user_id:
            # Create cache key for user profile
            cache_key = f"profile_embedding_{user_id}_{hash(profile_text)}"
            
            # Try to get from cache
            cached_embedding = cache.get(cache_key)
            if cached_embedding is not None:
                return cached_embedding
            
            # Generate new embedding
            embedding = self.model.encode(profile_text, convert_to_tensor=True)
            
            # Cache for 30 minutes (1800 seconds)
            cache.set(cache_key, embedding, 1800)
            
            return embedding
        
        # No caching if user_id not provided
        return self.model.encode(profile_text, convert_to_tensor=True)
    
    def recommend_jobs(self, user, limit: int = 10, min_similarity: float = 0.3) -> List[Dict]:
        """
        Get top job recommendations for a user
        
        Args:
            user: User object
            limit: Maximum number of recommendations
            min_similarity: Minimum similarity score to include
            
        Returns:
            List of recommendation dicts with job info and scores
        """
        try:
            # Get user profile
            profile_text = self.get_user_profile_text(user)
            profile_embedding = self.embed_profile(profile_text, user_id=user.id)
            
            # Get all available jobs (not filled, not applied)
            applied_job_ids = set(
                Job.applicants.through.objects.filter(
                    user=user
                ).values_list('job_id', flat=True)
            )
            
            available_jobs = Job.objects.filter(
                filled=False
            ).exclude(
                id__in=applied_job_ids
            ).exclude(
                user=user  # Don't recommend own jobs
            )
            
            recommendations = []
            
            for job in available_jobs[:100]:  # Limit to prevent performance issues
                try:
                    job_embedding = self.embed_job(job)
                    similarity = float(util.pytorch_cos_sim(profile_embedding, job_embedding)[0][0])
                    
                    if similarity >= min_similarity:
                        recommendations.append({
                            'job_id': job.id,
                            'title': job.title,
                            'company': job.company_name,
                            'location': job.location,
                            'salary': job.salary,
                            'similarity_score': similarity,
                            'description': job.description[:200],  # Truncated description
                            'url': job.get_absolute_url(),
                        })
                except Exception as e:
                    logger.warning(f"Error embedding job {job.id}: {str(e)}")
                    continue
            
            # Sort by similarity score
            recommendations.sort(key=lambda x: x['similarity_score'], reverse=True)
            
            # Save recommendations to database
            self._save_recommendations(user, recommendations[:limit])
            
            return recommendations[:limit]
        
        except Exception as e:
            logger.error(f"Error getting recommendations for user {user.id}: {str(e)}")
            return []
    
    def _save_recommendations(self, user, recommendations: List[Dict]):
        """Save recommendations to database for analytics"""
        for rec in recommendations:
            JobRecommendation.objects.update_or_create(
                user=user,
                job_id=rec['job_id'],
                defaults={
                    'similarity_score': rec['similarity_score'],
                    'reason': f"Recommended based on skills match: {rec['similarity_score']:.2%}",
                }
            )
    
    def get_similar_jobs(self, job: Job, limit: int = 5) -> List[Dict]:
        """
        Get jobs similar to a given job
        Useful for "similar jobs" section on job detail page
        
        Args:
            job: Reference job
            limit: Maximum number of similar jobs
            
        Returns:
            List of similar job dicts
        """
        try:
            job_embedding = self.embed_job(job)
            
            similar_jobs = []
            other_jobs = Job.objects.filter(filled=False).exclude(id=job.id)
            
            for other_job in other_jobs[:50]:
                try:
                    other_embedding = self.embed_job(other_job)
                    similarity = float(util.pytorch_cos_sim(job_embedding, other_embedding)[0][0])
                    
                    if similarity > 0.4:  # Higher threshold for "similar"
                        similar_jobs.append({
                            'job_id': other_job.id,
                            'title': other_job.title,
                            'company': other_job.company_name,
                            'similarity_score': similarity,
                        })
                except Exception as e:
                    logger.warning(f"Error comparing jobs: {str(e)}")
                    continue
            
            similar_jobs.sort(key=lambda x: x['similarity_score'], reverse=True)
            return similar_jobs[:limit]
        
        except Exception as e:
            logger.error(f"Error getting similar jobs for job {job.id}: {str(e)}")
            return []
    
    def get_job_skill_match(self, user, job: Job) -> Dict:
        """
        Detailed skill matching between user and job
        
        Args:
            user: User object
            job: Job object
            
        Returns:
            Dict with skill match analysis
        """
        try:
            resume_analysis = ResumeAnalysis.objects.get(user=user)
            user_skills = set(resume_analysis.extracted_skills)
            
            # Extract skills from job description (simplified)
            job_description_lower = job.description.lower()
            common_tech_skills = {
                'python', 'java', 'javascript', 'react', 'django', 'rust',
                'golang', 'cpp', 'csharp', 'nodejs', 'typescript', 'sql',
                'mongodb', 'postgresql', 'aws', 'azure', 'docker', 'kubernetes',
                'machine learning', 'ai', 'data science', 'analytics', 'devops',
            }
            
            job_skills = {skill for skill in common_tech_skills 
                         if skill in job_description_lower}
            
            matched_skills = user_skills & job_skills
            missing_skills = job_skills - user_skills
            
            match_percentage = len(matched_skills) / len(job_skills) if job_skills else 0
            
            return {
                'user_skills': list(user_skills)[:10],
                'job_skills': list(job_skills),
                'matched_skills': list(matched_skills),
                'missing_skills': list(missing_skills),
                'match_percentage': int(match_percentage * 100),
                'experience_level': resume_analysis.years_of_experience,
            }
        
        except ResumeAnalysis.DoesNotExist:
            return {
                'user_skills': [],
                'job_skills': [],
                'matched_skills': [],
                'missing_skills': [],
                'match_percentage': 0,
                'experience_level': 0,
            }
        except Exception as e:
            logger.error(f"Error getting skill match: {str(e)}")
            return {
                'error': str(e),
                'match_percentage': 0,
            }


# Singleton instance for efficient memory usage
_recommendation_engine_instance = None


def get_recommendation_engine():
    """Get or create recommendation engine instance"""
    global _recommendation_engine_instance
    if _recommendation_engine_instance is None and RECOMMENDATION_AVAILABLE:
        _recommendation_engine_instance = JobRecommendationEngine()
    return _recommendation_engine_instance
