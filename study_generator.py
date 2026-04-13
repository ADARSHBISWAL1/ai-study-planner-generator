import openai
from typing import List, Dict, Any
from datetime import datetime, timedelta
from models import StudyGoal, StudyTopic, StudySession, StudyPlan
from config import settings
import json


class StudyPlanGenerator:
    def __init__(self):
        self.client = openai.OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model
    
    def generate_study_topics(self, goal_description: str, current_knowledge: str = "") -> List[StudyTopic]:
        """Generate study topics based on the goal description using AI."""
        
        prompt = f"""
        Based on the following study goal, generate a comprehensive list of study topics with priorities and time estimates:
        
        Goal: {goal_description}
        Current Knowledge Level: {current_knowledge or "Beginner"}
        
        Please provide a JSON response with the following structure:
        {{
            "topics": [
                {{
                    "name": "Topic name",
                    "priority": "high|medium|low",
                    "estimated_hours": 10,
                    "resources": ["Resource 1", "Resource 2"]
                }}
            ]
        }}
        
        Consider:
        - Break down the goal into logical learning components
        - Prioritize foundational topics as high priority
        - Estimate realistic study hours for each topic
        - Suggest relevant learning resources
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert educational planner who creates structured study plans."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            result = json.loads(response.choices[0].message.content)
            topics = []
            
            for topic_data in result.get("topics", []):
                topic = StudyTopic(**topic_data)
                topics.append(topic)
            
            return topics
            
        except Exception as e:
            print(f"Error generating topics: {e}")
            # Fallback to sample topics for demo purposes
            return self._get_sample_topics(goal_description)
    
    def _get_sample_topics(self, goal_description: str) -> List[StudyTopic]:
        """Get sample topics based on common learning goals."""
        goal_lower = goal_description.lower()
        
        if "python" in goal_lower:
            return [
                StudyTopic(
                    name="Python Basics & Syntax",
                    priority="high",
                    estimated_hours=8,
                    resources=["Python.org Tutorial", "Real Python"]
                ),
                StudyTopic(
                    name="Data Types & Variables",
                    priority="high", 
                    estimated_hours=6,
                    resources=["W3Schools Python", "Codecademy"]
                ),
                StudyTopic(
                    name="Control Flow & Functions",
                    priority="high",
                    estimated_hours=10,
                    resources=["Automate the Boring Stuff", "Python Crash Course"]
                ),
                StudyTopic(
                    name="Object-Oriented Programming",
                    priority="medium",
                    estimated_hours=12,
                    resources=["Real Python OOP", "Python.org Classes"]
                ),
                StudyTopic(
                    name="Web Development with Flask/Django",
                    priority="medium",
                    estimated_hours=15,
                    resources=["Flask Documentation", "Django Tutorial"]
                ),
                StudyTopic(
                    name="Working with APIs",
                    priority="medium",
                    estimated_hours=8,
                    resources=["Requests Library Docs", "API Tutorial"]
                ),
                StudyTopic(
                    name="Testing & Debugging",
                    priority="low",
                    estimated_hours=6,
                    resources=["Pytest Docs", "Python Debugging Guide"]
                )
            ]
        else:
            return [
                StudyTopic(
                    name="Fundamentals",
                    priority="high",
                    estimated_hours=10,
                    resources=["Online Course", "Textbook"]
                ),
                StudyTopic(
                    name="Practical Application",
                    priority="medium",
                    estimated_hours=15,
                    resources=["Practice Projects", "Workshop"]
                ),
                StudyTopic(
                    name="Advanced Topics",
                    priority="low",
                    estimated_hours=8,
                    resources=["Advanced Course", "Specialized Books"]
                )
            ]
    
    def generate_study_schedule(self, topics: List[StudyTopic], available_hours_per_day: int, 
                              preferred_study_times: List[str], days_per_week: int) -> List[StudySession]:
        """Generate a study schedule based on topics and availability."""
        
        total_hours = sum(topic.estimated_hours for topic in topics)
        total_minutes = total_hours * 60
        
        # Sort topics by priority
        sorted_topics = sorted(topics, key=lambda x: {"high": 0, "medium": 1, "low": 2}[x.priority])
        
        sessions = []
        current_date = datetime.now()
        topic_index = 0
        remaining_topic_minutes = sorted_topics[0].estimated_hours * 60 if sorted_topics else 0
        
        # Generate sessions for the next 4 weeks
        for week in range(4):
            for day in range(days_per_week):
                if current_date.weekday() >= days_per_week:
                    current_date += timedelta(days=1)
                    continue
                
                day_name = current_date.strftime("%A")
                date_str = current_date.strftime("%Y-%m-%d")
                
                for time_slot in preferred_study_times:
                    if topic_index >= len(sorted_topics):
                        break
                    
                    session_duration = min(available_hours_per_day * 60 // len(preferred_study_times), 
                                         remaining_topic_minutes)
                    
                    if session_duration <= 0:
                        topic_index += 1
                        if topic_index < len(sorted_topics):
                            remaining_topic_minutes = sorted_topics[topic_index].estimated_hours * 60
                        continue
                    
                    session = StudySession(
                        day=day_name,
                        date=date_str,
                        time_slot=time_slot,
                        topic=sorted_topics[topic_index].name,
                        duration=session_duration,
                        activities=self._generate_activities(sorted_topics[topic_index])
                    )
                    
                    sessions.append(session)
                    remaining_topic_minutes -= session_duration
                
                current_date += timedelta(days=1)
        
        return sessions
    
    def _generate_activities(self, topic: StudyTopic) -> List[str]:
        """Generate specific learning activities for a topic."""
        activities = [
            f"Study {topic.name} concepts",
            "Practice exercises",
            "Review notes",
            "Take practice quiz"
        ]
        
        if topic.resources:
            activities.append(f"Review: {topic.resources[0]}")
        
        return activities[:3]  # Return top 3 activities
    
    def create_study_plan(self, goal_title: str, goal_description: str, deadline: str = None,
                         current_knowledge: str = "", available_hours_per_day: int = 2,
                         preferred_study_times: List[str] = None, days_per_week: int = 5) -> StudyPlan:
        """Create a complete study plan."""
        
        if preferred_study_times is None:
            preferred_study_times = ["Morning", "Evening"]
        
        # Generate study topics
        topics = self.generate_study_topics(goal_description, current_knowledge)
        
        # Create study goal
        goal = StudyGoal(
            title=goal_title,
            description=goal_description,
            deadline=deadline,
            topics=topics
        )
        
        # Generate study schedule
        sessions = self.generate_study_schedule(topics, available_hours_per_day, 
                                               preferred_study_times, days_per_week)
        
        # Calculate total duration
        total_duration = sum(topic.estimated_hours for topic in topics)
        
        # Create study plan
        study_plan = StudyPlan(
            goal=goal,
            sessions=sessions,
            total_duration=total_duration
        )
        
        return study_plan
