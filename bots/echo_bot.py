from botbuilder.core import ActivityHandler, MessageFactory, TurnContext
from botbuilder.schema import ChannelAccount
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential
import os


class EchoBot(ActivityHandler):
    def __init__(self):
        self.endpoint = os.environ.get("AZURE_LANGUAGE_ENDPOINT")
        self.key = os.environ.get("AZURE_LANGUAGE_KEY")

        if self.endpoint and self.key:
            self.client = TextAnalyticsClient(
                endpoint=self.endpoint,
                credential=AzureKeyCredential(self.key)
            )
        else:
            self.client = None

    async def on_members_added_activity(
        self, members_added: [ChannelAccount], turn_context: TurnContext
    ):
        for member in members_added:
            if member.id != turn_context.activity.recipient.id:
                await turn_context.send_activity(
                    "Hello and welcome! I am a Student Assistant Chatbot with Azure AI sentiment analysis."
                )

    async def on_message_activity(self, turn_context: TurnContext):
        user_text = turn_context.activity.text.strip()

        if user_text.lower() in ["hi", "hello", "hey"]:
            reply = "Hello! I can help with courses, assignments, deadlines, library, exams, and sentiment analysis."
        elif user_text.lower() in ["help", "capabilities", "what can you do"]:
            reply = (
                "I can answer student-related questions and analyze your message sentiment using Azure AI Language.\n\n"
                "Try asking about courses, assignments, deadlines, exams, faculty, library, or campus support."
            )
        elif "course" in user_text.lower():
            reply = "You can check your course materials, weekly readings, and assignments from the course content page."
        elif "assignment" in user_text.lower():
            reply = "Assignments should be submitted through Blackboard before the due date. Make sure to include required files and references."
        elif "deadline" in user_text.lower() or "due" in user_text.lower():
            reply = "Please check the course assignment page for the official deadline and submission requirements."
        elif "library" in user_text.lower():
            reply = "The university library provides access to textbooks, journals, databases, and research support."
        elif "exam" in user_text.lower():
            reply = "For exams, review weekly materials, lecture notes, textbook chapters, and instructor announcements."
        elif "faculty" in user_text.lower() or "professor" in user_text.lower():
            reply = "You can contact your professor through Blackboard messages or university email."
        elif "bye" in user_text.lower():
            reply = "Goodbye! Good luck with your coursework."
        else:
            reply = "I am not sure how to answer that yet, but I can still analyze the sentiment of your message."

        sentiment_reply = self.analyze_sentiment(user_text)

        await turn_context.send_activity(
            MessageFactory.text(f"{reply}\n\n{sentiment_reply}")
        )

    def analyze_sentiment(self, text):
        if not self.client:
            return "Azure AI sentiment analysis is not configured. Please set AZURE_LANGUAGE_ENDPOINT and AZURE_LANGUAGE_KEY."

        try:
            result = self.client.analyze_sentiment([text])[0]

            return (
                f"Azure AI Sentiment Analysis:\n"
                f"Sentiment: {result.sentiment}\n"
                f"Positive: {result.confidence_scores.positive:.2f}\n"
                f"Neutral: {result.confidence_scores.neutral:.2f}\n"
                f"Negative: {result.confidence_scores.negative:.2f}"
            )
        except Exception as error:
            return f"Sentiment analysis failed: {str(error)}"
