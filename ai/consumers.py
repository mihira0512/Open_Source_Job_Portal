"""
WebSocket Consumers for Real-time Voice Assistant
Handles WebSocket connections for streaming voice interactions
"""

import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async
from django.contrib.auth.models import AnonymousUser

from .chatbot_logic import get_chatbot, IntentClassifier
from .voice_transcription import get_transcriber
from .models import VoiceInteraction

logger = logging.getLogger(__name__)


class VoiceStreamConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for real-time voice streaming and interaction
    
    Messages:
    - Client -> Server: {"type": "transcribe", "audio": "base64_data"}
    - Server -> Client: {"type": "response", "text": "...", "intent": "..."}
    """
    
    async def connect(self):
        """Handle WebSocket connection"""
        self.user = self.scope.get('user')
        
        # Allow only authenticated users
        if isinstance(self.user, AnonymousUser):
            await self.close()
            return
        
        # Add user to channel group
        self.group_name = f'voice_assistant_{self.user.id}'
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )
        
        await self.accept()
        await self.send(text_data=json.dumps({
            'type': 'connection',
            'status': 'connected',
            'message': 'Voice assistant ready'
        }))
        logger.info(f"Voice consumer connected for user {self.user.id}")
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection"""
        # Remove from channel group
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )
        logger.info(f"Voice consumer disconnected for user {self.user.id}")
    
    async def receive(self, text_data):
        """Handle incoming WebSocket message"""
        try:
            data = json.loads(text_data)
            message_type = data.get('type', 'transcribe')
            
            if message_type == 'transcribe':
                await self.handle_transcribe(data)
            elif message_type == 'chat':
                await self.handle_chat(data)
            else:
                await self.send(text_data=json.dumps({
                    'type': 'error',
                    'error': f'Unknown message type: {message_type}'
                }))
        
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'error': 'Invalid JSON'
            }))
        except Exception as e:
            logger.error(f"WebSocket receive error: {str(e)}")
            await self.send(text_data=json.dumps({
                'type': 'error',
                'error': 'Internal server error'
            }))
    
    async def handle_transcribe(self, data):
        """Handle audio transcription request"""
        try:
            audio_b64 = data.get('audio')
            language = data.get('language', 'en')
            
            if not audio_b64:
                await self.send(text_data=json.dumps({
                    'type': 'error',
                    'error': 'Audio data required'
                }))
                return
            
            # Transcribe audio (run in thread pool to avoid blocking)
            transcriber = get_transcriber()
            if not transcriber:
                await self.send(text_data=json.dumps({
                    'type': 'error',
                    'error': 'Transcription service unavailable'
                }))
                return
            
            transcription = await sync_to_async(
                transcriber.transcribe_base64_audio
            )(audio_b64, language)
            
            if 'error' in transcription:
                await self.send(text_data=json.dumps({
                    'type': 'error',
                    'error': f'Transcription failed: {transcription["error"]}'
                }))
                return
            
            transcribed_text = transcription['text']
            
            # Get AI response
            chatbot = get_chatbot()
            response_data = chatbot.generate_smart_response(transcribed_text)
            
            # Save interaction
            await self._save_interaction(
                transcribed_text,
                response_data['response'],
                response_data['intent'],
                response_data['confidence']
            )
            
            # Send response
            await self.send(text_data=json.dumps({
                'type': 'response',
                'transcribed_text': transcribed_text,
                'ai_response': response_data['response'],
                'intent': response_data['intent'],
                'confidence': response_data['confidence'],
                'action': response_data['action'],
                'language': transcription['language'],
            }))
        
        except Exception as e:
            logger.error(f"Transcription error: {str(e)}")
            await self.send(text_data=json.dumps({
                'type': 'error',
                'error': f'Transcription error: {str(e)}'
            }))
    
    async def handle_chat(self, data):
        """Handle text chat message"""
        try:
            user_text = data.get('text')
            
            if not user_text:
                await self.send(text_data=json.dumps({
                    'type': 'error',
                    'error': 'Text required'
                }))
                return
            
            # Get AI response
            chatbot = get_chatbot()
            response_data = chatbot.generate_smart_response(user_text)
            
            # Send response
            await self.send(text_data=json.dumps({
                'type': 'chat_response',
                'user_message': user_text,
                'bot_response': response_data['response'],
                'intent': response_data['intent'],
                'confidence': response_data['confidence'],
                'action': response_data['action'],
            }))
        
        except Exception as e:
            logger.error(f"Chat error: {str(e)}")
            await self.send(text_data=json.dumps({
                'type': 'error',
                'error': f'Chat error: {str(e)}'
            }))
    
    @sync_to_async
    def _save_interaction(self, transcribed_text, response, intent, confidence):
        """Save interaction to database"""
        try:
            VoiceInteraction.objects.create(
                user=self.user,
                transcribed_text=transcribed_text,
                ai_response=response,
                intent=intent,
                confidence_score=confidence,
            )
        except Exception as e:
            logger.error(f"Error saving interaction: {str(e)}")


class NotificationConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for real-time notifications
    Notifies users about job applications, messages, etc.
    """
    
    async def connect(self):
        """Handle notification subscription"""
        self.user = self.scope.get('user')
        
        if isinstance(self.user, AnonymousUser):
            await self.close()
            return
        
        self.group_name = f'notifications_{self.user.id}'
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        """Handle notification unsubscription"""
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )
    
    async def notification_message(self, event):
        """Send notification to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': event['notification_type'],
            'title': event['title'],
            'message': event['message'],
            'data': event.get('data', {}),
        }))


class ChatConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for real-time chat between users
    """
    
    async def connect(self):
        """Handle chat connection"""
        self.user = self.scope.get('user')
        self.chat_id = self.scope['url_route']['kwargs']['chat_id']
        self.group_name = f'chat_{self.chat_id}'
        
        if isinstance(self.user, AnonymousUser):
            await self.close()
            return
        
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        """Handle chat disconnection"""
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Handle incoming chat message"""
        try:
            data = json.loads(text_data)
            message = data.get('message', '')
            
            if message:
                # Broadcast to group
                await self.channel_layer.group_send(
                    self.group_name,
                    {
                        'type': 'chat_message',
                        'user_id': self.user.id,
                        'username': self.user.get_full_name() or self.user.email,
                        'message': message,
                    }
                )
        except Exception as e:
            logger.error(f"Chat receive error: {str(e)}")
    
    async def chat_message(self, event):
        """Send chat message to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'message',
            'user_id': event['user_id'],
            'username': event['username'],
            'message': event['message'],
        }))
