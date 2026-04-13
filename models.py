from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime, timedelta


class StudyTopic(BaseModel):
    name: str = Field(..., description="Name of the study topic")
    priority: str = Field(..., description="Priority level: high, medium, low")
    estimated_hours: int = Field(..., description="Estimated hours needed to master this topic")
    resources: List[str] = Field(default_factory=list, description="Recommended resources for this topic")


class StudyGoal(BaseModel):
    title: str = Field(..., description="Title of the study goal")
    description: str = Field(..., description="Description of what you want to achieve")
    deadline: Optional[str] = Field(None, description="Target completion date")
    topics: List[StudyTopic] = Field(default_factory=list, description="List of topics to study")


class StudySession(BaseModel):
    day: str = Field(..., description="Day of the week")
    date: str = Field(..., description="Date for the session")
    time_slot: str = Field(..., description="Time slot for the session")
    topic: str = Field(..., description="Topic to study")
    duration: int = Field(..., description="Duration in minutes")
    activities: List[str] = Field(default_factory=list, description="Specific activities for the session")


class StudyPlan(BaseModel):
    goal: StudyGoal
    sessions: List[StudySession]
    total_duration: int = Field(..., description="Total study time in hours")
    created_at: datetime = Field(default_factory=datetime.now)
