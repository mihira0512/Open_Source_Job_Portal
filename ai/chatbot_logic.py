"""
AI Chatbot Logic Module
Handles conversational AI responses, intent detection, and command processing
"""

import re
from typing import Dict, List, Tuple, Optional
from django.utils import timezone

try:
    from sentence_transformers import SentenceTransformer, util
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False


class IntentClassifier:
    """Classify user intents from text input"""
    
    # Intent patterns and keywords
    INTENT_PATTERNS = {
        'search': [
            r'(find|search|show|look for|find me).*(job|position|role)',
            r'(job|position|role).*(available|open)',
            r'(python|java|javascript|react|django|rust|golang).*job',
        ],
        'apply': [
            r'apply.*job',
            r'apply.*position',
            r'submit.*application',
            r'apply for',
        ],
        'profile': [
            r'(my profile|profile|resume|cv|my resume)',
            r'edit.*profile',
            r'update.*profile',
        ],
        'nav': [
            r'(go to|open|navigate to|show me).*(dashboard|applications|saved)',
            r'(my applications|applications dashboard)',
        ],
        'info': [
            r'(tell me about|what is|how does|explain).*(job|company|position)',
            r'(more info|details).*job',
        ],
        'help': [
            r'(help|support|assist|can you help)',
            r'(how to|how do i)',
        ],
        'salary_negotiation': [
            r'(salary|compensation|pay|wage).*(negotiat|discuss|talk about)',
            r'(how much|what is).*(salary|pay|compensation)',
            r'negotiat.*(salary|compensation|offer)',
            r'salary range',
            r'expected salary',
        ],
        'interview_tips': [
            r'(interview|interviews).*(tip|advice|help|prepare)',
            r'(prepare|preparing) for interview',
            r'interview question',
            r'how to.*(interview|interview well)',
            r'(what to|how to).*(say|do|wear).*interview',
        ],
        'resume_review': [
            r'(review|check|improve|update).*(resume|cv)',
            r'(resume|cv).*(tip|advice|help|feedback)',
            r'(my resume|resume).*(good|effective|better)',
            r'fix.*(resume|cv)',
            r'optimize.*(resume|cv)',
        ],
    }
    
    @classmethod
    def classify_intent(cls, text: str) -> Tuple[str, float]:
        """
        Classify user intent from text
        
        Args:
            text: User input text
            
        Returns:
            Tuple of (intent, confidence)
        """
        text_lower = text.lower()
        intent_scores = {}
        
        for intent, patterns in cls.INTENT_PATTERNS.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    score += 1
            intent_scores[intent] = score
        
        if max(intent_scores.values()) > 0:
            intent = max(intent_scores, key=intent_scores.get)
            confidence = min(max(intent_scores.values()) / len(intent_scores), 1.0)
            return intent, confidence
        
        return 'other', 0.0


class ChatbotResponder:
    """
    Generate AI responses to user queries
    Uses simple rule-based responses with optional LLM integration
    """
    
    GREETING_RESPONSES = [
        "Hello! I'm your AI job portal assistant. How can I help you today?",
        "Hi there! What can I assist you with?",
        "Welcome! I can help you find jobs, apply, manage your profile, and more.",
    ]
    
    INTENT_RESPONSES = {
        'search': [
            "I can help you search for jobs. What type of position are you looking for? (e.g., Python developer, data scientist)",
            "Let's find your next job! Tell me: what role, technology, or location interests you?",
        ],
        'apply': [
            "To apply for a job, please provide the job ID or title. Which job would you like to apply for?",
            "I can help you apply! Which job are you interested in?",
        ],
        'salary_negotiation': [
            "💰 Salary negotiation tips:\n\n1. Research market rates for your role and location\n2. Consider total compensation (benefits, equity, bonuses)\n3. Wait for the employer to mention salary first if possible\n4. Be prepared with a specific range based on research\n5. Emphasize your value and unique skills\n6. Practice your pitch beforehand\n\nWould you like me to help you research typical salaries for a specific role?",
            "Great question! When negotiating salary:\n- Know your worth (research similar roles)\n- Delay salary discussions until you have an offer\n- Ask about the full compensation package\n- Be confident but respectful\n- Have a minimum acceptable number in mind\n\nNeed help finding salary data for a specific position?",
        ],
        'interview_tips': [
            "🎯 Interview preparation tips:\n\n1. Research the company thoroughly\n2. Prepare STAR method stories (Situation, Task, Action, Result)\n3. Practice common questions out loud\n4. Prepare 3-5 questions to ask them\n5. Dress appropriately for company culture\n6. Arrive 10-15 minutes early\n7. Bring extra copies of your resume\n\nWant tips for a specific type of interview (technical, behavioral, phone screen)?",
            "Here are my top interview tips:\n\n✓ Study the job description - align your answers\n✓ Use specific examples from your experience\n✓ Show enthusiasm and cultural fit\n✓ Ask thoughtful questions\n✓ Follow up with a thank-you email\n\nAre you preparing for a specific interview? I can provide more targeted advice!",
        ],
        'resume_review': [
            "📝 Resume optimization tips:\n\n1. Keep it to 1-2 pages\n2. Use action verbs (Led, Developed, Implemented)\n3. Quantify achievements with numbers\n4. Tailor to each job description\n5. Include relevant keywords from job posting\n6. Format for ATS (Applicant Tracking Systems)\n7. Proofread multiple times\n\nWould you like me to analyze your uploaded resume for improvements?",
            "I can help improve your resume! Key points:\n\n✓ Clear contact information at top\n✓ Professional summary (2-3 lines)\n✓ Relevant work experience with metrics\n✓ Skills section with job-relevant keywords\n✓ Education and certifications\n✓ Clean, professional formatting\n\nHave you uploaded your resume? I can provide specific feedback!",
        ],
        'profile': [
            "You can update your profile by visiting the profile section. Would you like me to navigate you there?",
            "What would you like to update in your profile? Skills, experience, or contact info?",
        ],
        'nav': [
            "Let me navigate you to the right section. Where would you like to go?",
            "I can take you to your dashboard, saved jobs, or applications. Which one?",
        ],
        'info': [
            "I'd be happy to provide more information. Which job or company would you like to know more about?",
            "Tell me which job you'd like details on, and I'll share more information.",
        ],
        'help': [
            "I'm here to help! I can assist with job search, applications, profile management, and more.",
            "What do you need help with? Feel free to ask about finding jobs, applying, or using the platform.",
        ],
        'other': [
            "I didn't quite understand that. Could you rephrase? I can help with job search, applications, and profile management.",
            "Sorry, I'm not sure I understood. What would you like to do?",
        ],
    }
    
    @classmethod
    def generate_response(cls, user_input: str, intent: str = None, context: Dict = None) -> str:
        """
        Generate a response to user input
        
        Args:
            user_input: User's text input
            intent: Pre-classified intent (optional)
            context: Additional context (user data, preferences, etc.)
            
        Returns:
            Response string
        """
        if intent is None:
            intent, _ = IntentClassifier.classify_intent(user_input)
        
        # Get response options for intent
        responses = cls.INTENT_RESPONSES.get(intent, cls.INTENT_RESPONSES['other'])
        
        # Return first response (could be randomized in production)
        return responses[0] if responses else "How can I assist you?"
    
    @classmethod
    def process_command(cls, user_input: str, context: Dict = None) -> Dict:
        """
        Process user command and return structured response
        
        Args:
            user_input: User's text input
            context: User context (profile, preferences, etc.)
            
        Returns:
            Dict with action, response, and metadata
        """
        intent, confidence = IntentClassifier.classify_intent(user_input)
        response = cls.generate_response(user_input, intent, context)
        
        return {
            'intent': intent,
            'confidence': confidence,
            'response': response,
            'action': cls._get_action_for_intent(intent),
            'metadata': {
                'user_input': user_input,
                'intent': intent,
            }
        }
    
    @classmethod
    def _get_action_for_intent(cls, intent: str) -> str:
        """Map intent to frontend action"""
        action_map = {
            'search': 'navigate_to_search',
            'apply': 'show_application_form',
            'profile': 'navigate_to_profile',
            'nav': 'navigate',
            'info': 'show_job_details',
            'help': 'show_help',
            'other': 'none',
        }
        return action_map.get(intent, 'none')


class AdvancedChatbot:
    """
    Advanced chatbot with semantic understanding using sentence transformers
    Falls back to rule-based responses if LLM unavailable
    """
    
    def __init__(self):
        """Initialize the advanced chatbot"""
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            self.semantic_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
        else:
            self.semantic_model = None
    
    def understand_intent_semantic(self, user_input: str) -> Tuple[str, float]:
        """
        Understand user intent using semantic similarity
        
        Args:
            user_input: User input text
            
        Returns:
            Tuple of (intent, confidence)
        """
        if not self.semantic_model:
            return IntentClassifier.classify_intent(user_input)
        
        # Example intent embeddings
        intent_examples = {
            'search': [
                "Find me a Python developer job in San Francisco",
                "Show me remote React positions",
                "What jobs are available?",
            ],
            'apply': [
                "I want to apply for this job",
                "Submit my application",
                "Apply to this position",
            ],
            'profile': [
                "Let me update my profile",
                "Edit my resume",
                "View my information",
            ],
        }
        
        user_embedding = self.semantic_model.encode(user_input, convert_to_tensor=True)
        intent_scores = {}
        
        for intent, examples in intent_examples.items():
            example_embeddings = self.semantic_model.encode(examples, convert_to_tensor=True)
            similarities = util.pytorch_cos_sim(user_embedding, example_embeddings)[0]
            intent_scores[intent] = float(max(similarities))
        
        if max(intent_scores.values()) > 0.3:
            intent = max(intent_scores, key=intent_scores.get)
            confidence = intent_scores[intent]
            return intent, confidence
        
        return 'other', 0.0
    
    def generate_smart_response(self, user_input: str, context: Dict = None) -> Dict:
        """
        Generate a smart response with semantic understanding
        
        Args:
            user_input: User's text input
            context: User context
            
        Returns:
            Response dict
        """
        intent, confidence = self.understand_intent_semantic(user_input)
        response = ChatbotResponder.generate_response(user_input, intent, context)
        
        return {
            'response': response,
            'intent': intent,
            'confidence': confidence,
            'action': ChatbotResponder._get_action_for_intent(intent),
            'metadata': {
                'user_input': user_input,
                'intent': intent,
                'confidence': confidence,
                'method': 'semantic' if self.semantic_model else 'rule-based',
            }
        }


class ConversationalChatbot:
    """
    Chatbot with conversation memory and context-aware responses
    Maintains conversation history for better user experience
    """
    
    def __init__(self, user):
        """
        Initialize conversational chatbot for specific user
        
        Args:
            user: Django User object
        """
        self.user = user
        self.conversation_history = []
        self.context = self._build_initial_context()
        self.advanced_chatbot = AdvancedChatbot()
    
    def _build_initial_context(self) -> Dict:
        """Build initial context from user profile and activity"""
        from jobsapp.models import Applicant, Job
        
        # Get user statistics
        total_applications = Applicant.objects.filter(user=self.user).count()
        pending_applications = Applicant.objects.filter(
            user=self.user, 
            status='pending'
        ).count()
        
        # Get recent jobs applied to
        recent_applications = Applicant.objects.filter(
            user=self.user
        ).select_related('job').order_by('-created_at')[:3]
        
        recent_jobs = [
            {
                'title': app.job.title,
                'company': app.job.company_name,
                'status': app.status,
            }
            for app in recent_applications
        ]
        
        return {
            'user_name': self.user.get_full_name() or self.user.email,
            'user_email': self.user.email,
            'role': self.user.role,
            'total_applications': total_applications,
            'pending_applications': pending_applications,
            'recent_applications': recent_jobs,
            'conversation_count': 0,
        }
    
    def get_response(self, message: str) -> Dict:
        """
        Get context-aware response with conversation memory
        
        Args:
            message: User's message
            
        Returns:
            Response dict with message, intent, actions
        """
        # Add user message to history
        self.conversation_history.append({
            'role': 'user',
            'content': message,
            'timestamp': timezone.now().isoformat(),
        })
        
        # Update context
        self.context['conversation_count'] = len(self.conversation_history) // 2
        self.context['last_messages'] = self.conversation_history[-5:]
        
        # Check for context-dependent queries
        if self._is_context_query(message):
            response_dict = self._handle_context_query(message)
        else:
            # Generate response using advanced chatbot
            response_dict = self.advanced_chatbot.generate_smart_response(message, self.context)
        
        # Add assistant response to history
        self.conversation_history.append({
            'role': 'assistant',
            'content': response_dict['response'],
            'timestamp': timezone.now().isoformat(),
            'intent': response_dict.get('intent'),
        })
        
        # Add conversation context to response
        response_dict['conversation_context'] = {
            'message_count': len(self.conversation_history),
            'user_name': self.context['user_name'],
            'can_reference_history': True,
        }
        
        return response_dict
    
    def _is_context_query(self, message: str) -> bool:
        """Check if message requires conversation context"""
        context_keywords = [
            'what did i', 'tell me again', 'remind me', 'what was that',
            'my last', 'previous', 'earlier', 'before', 'repeat'
        ]
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in context_keywords)
    
    def _handle_context_query(self, message: str) -> Dict:
        """Handle queries that reference conversation history"""
        if len(self.conversation_history) < 2:
            return {
                'response': "This is the beginning of our conversation. How can I help you find a job today?",
                'intent': 'context',
                'confidence': 1.0,
                'action': None,
            }
        
        # Get last few messages
        recent_messages = self.conversation_history[-6:-1]  # Exclude current message
        
        # Build summary
        summary_parts = []
        for msg in recent_messages:
            if msg['role'] == 'user':
                summary_parts.append(f"You asked: \"{msg['content'][:100]}...\"")
            else:
                summary_parts.append(f"I responded about {msg.get('intent', 'your query')}.")
        
        response = f"Here's what we discussed recently:\n\n" + "\n".join(summary_parts)
        response += f"\n\nYou have {self.context['pending_applications']} pending applications. Would you like to know more?"
        
        return {
            'response': response,
            'intent': 'context',
            'confidence': 1.0,
            'action': None,
            'metadata': {
                'history_length': len(self.conversation_history),
            }
        }
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        self.context['conversation_count'] = 0
    
    def get_conversation_summary(self) -> Dict:
        """Get summary of conversation"""
        return {
            'total_messages': len(self.conversation_history),
            'user_messages': len([m for m in self.conversation_history if m['role'] == 'user']),
            'assistant_messages': len([m for m in self.conversation_history if m['role'] == 'assistant']),
            'intents_discussed': list(set(
                m.get('intent') for m in self.conversation_history 
                if m['role'] == 'assistant' and m.get('intent')
            )),
            'user_context': self.context,
        }


# Singleton instance
_chatbot_instance = None


def get_chatbot():
    """Get or create a chatbot instance"""
    global _chatbot_instance
    if _chatbot_instance is None:
        _chatbot_instance = AdvancedChatbot()
    return _chatbot_instance


def get_conversational_chatbot(user):
    """
    Get a conversational chatbot instance for specific user
    
    Args:
        user: Django User object
        
    Returns:
        ConversationalChatbot instance
    """
    return ConversationalChatbot(user)
