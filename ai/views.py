"""
AI Module REST API Views
Endpoints for voice assistant, chat, recommendations, and resume parsing
"""

import logging
import uuid
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page

from .voice_transcription import get_transcriber
from .chatbot_logic import get_chatbot, ChatbotResponder, IntentClassifier
from .ai_job_matcher import get_recommendation_engine
from .models import VoiceInteraction, ChatMessage, JobRecommendation
from jobsapp.models import Job

logger = logging.getLogger(__name__)


class VoiceAssistantAPI(APIView):
    """
    Handle voice input: transcribe audio and generate AI response
    
    POST /api/ai/voice/
    Body: {
        "audio": "base64_encoded_audio",
        "language": "en"
    }
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Transcribe audio and get AI response"""
        try:
            audio_b64 = request.data.get('audio')
            language = request.data.get('language', 'en')
            
            if not audio_b64:
                return Response(
                    {'error': 'Audio data required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Transcribe audio
            transcriber = get_transcriber()
            if not transcriber:
                return Response(
                    {'error': 'Voice service unavailable'},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            
            transcription = transcriber.transcribe_base64_audio(audio_b64, language)
            
            if 'error' in transcription:
                logger.error(f"Transcription error: {transcription['error']}")
                return Response(
                    {'error': 'Transcription failed'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            transcribed_text = transcription['text']
            
            # Get AI response
            chatbot = get_chatbot()
            response_data = chatbot.generate_smart_response(transcribed_text)
            
            # Save interaction
            intent, confidence = IntentClassifier.classify_intent(transcribed_text)
            VoiceInteraction.objects.create(
                user=request.user,
                transcribed_text=transcribed_text,
                ai_response=response_data['response'],
                intent=intent,
                confidence=confidence,
            )
            
            return Response({
                'success': True,
                'transcribed_text': transcribed_text,
                'ai_response': response_data['response'],
                'intent': response_data['intent'],
                'confidence': response_data['confidence'],
                'action': response_data['action'],
                'language': transcription['language'],
            })
        
        except Exception as e:
            logger.error(f"Voice assistant error: {str(e)}")
            return Response(
                {'error': f'Server error: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ChatAssistantAPI(APIView):
    """
    Handle text chat with AI assistant
    
    POST /api/ai/chat/
    Body: {
        "text": "user message",
        "session_id": "optional_session_id"
    }
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Process text input and generate response"""
        try:
            user_text = request.data.get('text')
            session_id = request.data.get('session_id', str(uuid.uuid4()))
            
            if not user_text:
                return Response(
                    {'error': 'Message text required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Get chatbot response
            chatbot = get_chatbot()
            response_data = chatbot.generate_smart_response(user_text)
            
            # Save chat message
            ChatMessage.objects.create(
                user=request.user,
                user_message=user_text,
                bot_response=response_data['response'],
                session_id=session_id,
            )
            
            return Response({
                'success': True,
                'user_message': user_text,
                'bot_response': response_data['response'],
                'intent': response_data['intent'],
                'confidence': response_data['confidence'],
                'action': response_data['action'],
                'session_id': session_id,
            })
        
        except Exception as e:
            logger.error(f"Chat assistant error: {str(e)}")
            return Response(
                {'error': f'Server error: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class JobRecommendationAPI(APIView):
    """
    Get AI-recommended jobs for current user
    
    GET /api/ai/recommendations/?limit=10&min_score=0.3
    """
    permission_classes = [IsAuthenticated]
    
    @method_decorator(cache_page(60 * 15))  # Cache for 15 minutes
    def get(self, request):
        """Get job recommendations"""
        try:
            limit = int(request.query_params.get('limit', 10))
            min_similarity = float(request.query_params.get('min_score', 0.3))
            
            # Limit bounds
            limit = min(limit, 50)
            min_similarity = max(0, min(min_similarity, 1))
            
            # Get recommendations
            engine = get_recommendation_engine()
            if not engine:
                return Response(
                    {'error': 'Recommendation service unavailable'},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            
            recommendations = engine.recommend_jobs(
                request.user,
                limit=limit,
                min_similarity=min_similarity
            )
            
            return Response({
                'success': True,
                'recommendations': recommendations,
                'count': len(recommendations),
            })
        
        except Exception as e:
            logger.error(f"Recommendation error: {str(e)}")
            return Response(
                {'error': f'Server error: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class SimilarJobsAPI(APIView):
    """
    Get jobs similar to a given job
    
    GET /api/ai/similar-jobs/<job_id>/?limit=5
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, job_id):
        """Get similar jobs"""
        try:
            limit = int(request.query_params.get('limit', 5))
            limit = min(limit, 20)
            
            try:
                job = Job.objects.get(id=job_id)
            except Job.DoesNotExist:
                return Response(
                    {'error': 'Job not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Get similar jobs
            engine = get_recommendation_engine()
            if not engine:
                return Response(
                    {'error': 'Recommendation service unavailable'},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            
            similar_jobs = engine.get_similar_jobs(job, limit=limit)
            
            return Response({
                'success': True,
                'reference_job': job.id,
                'similar_jobs': similar_jobs,
                'count': len(similar_jobs),
            })
        
        except Exception as e:
            logger.error(f"Similar jobs error: {str(e)}")
            return Response(
                {'error': f'Server error: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class SkillMatchAPI(APIView):
    """
    Get detailed skill match between user and a job
    
    GET /api/ai/skill-match/<job_id>/
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, job_id):
        """Get skill match analysis"""
        try:
            try:
                job = Job.objects.get(id=job_id)
            except Job.DoesNotExist:
                return Response(
                    {'error': 'Job not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Get skill match
            engine = get_recommendation_engine()
            if not engine:
                return Response(
                    {'error': 'Recommendation service unavailable'},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            
            skill_match = engine.get_job_skill_match(request.user, job)
            
            return Response({
                'success': True,
                'job_id': job.id,
                'job_title': job.title,
                'skill_match': skill_match,
            })
        
        except Exception as e:
            logger.error(f"Skill match error: {str(e)}")
            return Response(
                {'error': f'Server error: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class VoiceInteractionHistoryAPI(APIView):
    """
    Get user's voice interaction history
    
    GET /api/ai/voice-history/?limit=20
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get voice interaction history"""
        try:
            limit = int(request.query_params.get('limit', 20))
            limit = min(limit, 100)
            
            interactions = VoiceInteraction.objects.filter(
                user=request.user
            ).values(
                'id', 'transcribed_text', 'ai_response', 'intent',
                'confidence_score', 'created_at'
            )[:limit]
            
            return Response({
                'success': True,
                'interactions': list(interactions),
                'count': interactions.count(),
            })
        
        except Exception as e:
            logger.error(f"History error: {str(e)}")
            return Response(
                {'error': f'Server error: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ChatHistoryAPI(APIView):
    """
    Get chat conversation history
    
    GET /api/ai/chat-history/?session_id=xxx&limit=50
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get chat history"""
        try:
            session_id = request.query_params.get('session_id')
            limit = int(request.query_params.get('limit', 50))
            limit = min(limit, 200)
            
            query = ChatMessage.objects.filter(user=request.user)
            if session_id:
                query = query.filter(session_id=session_id)
            
            messages = query.values(
                'id', 'user_message', 'bot_response', 'session_id', 'created_at'
            ).order_by('created_at')[:limit]
            
            return Response({
                'success': True,
                'messages': list(messages),
                'count': len(list(messages)),
            })
        
        except Exception as e:
            logger.error(f"Chat history error: {str(e)}")
            return Response(
                {'error': f'Server error: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class FeedbackAPI(APIView):
    """
    Submit feedback on AI responses
    
    POST /api/ai/feedback/
    Body: {
        "interaction_id": 123,
        "is_helpful": true
    }
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Submit feedback"""
        try:
            interaction_id = request.data.get('interaction_id')
            is_helpful = request.data.get('is_helpful')
            
            if interaction_id is None or is_helpful is None:
                return Response(
                    {'error': 'interaction_id and is_helpful required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            try:
                interaction = VoiceInteraction.objects.get(
                    id=interaction_id,
                    user=request.user
                )
                interaction.is_helpful = is_helpful
                interaction.save()
                
                return Response({
                    'success': True,
                    'message': 'Feedback recorded, thank you!'
                })
            except VoiceInteraction.DoesNotExist:
                return Response(
                    {'error': 'Interaction not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        except Exception as e:
            logger.error(f"Feedback error: {str(e)}")
            return Response(
                {'error': f'Server error: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
