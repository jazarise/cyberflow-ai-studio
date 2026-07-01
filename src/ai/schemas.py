from typing import List
from pydantic import BaseModel, Field

class ScriptContent(BaseModel):
    title: str = Field(description="Catchy title for the video.")
    hook: str = Field(description="A captivating hook that grabs attention in the first 3 seconds.")
    body: List[str] = Field(description="The main educational content, broken down into key bullet points or short paragraphs.")
    cta: str = Field(description="A strong Call-To-Action to engage with the content.")
    keywords: List[str] = Field(description="5-10 SEO keywords as a list.")
    visuals: List[str] = Field(description="List of suggested visual concepts or b-roll ideas for the video.")

class Scene(BaseModel):
    description: str = Field(description="Description of what is happening visually.")
    visual_prompt: str = Field(description="A specific prompt that can be sent to an AI video generator.")
    narration_snippet: str = Field(description="The exact snippet of the narration that corresponds to this scene.")
    duration_seconds: int = Field(default=5, description="Estimated duration of this scene in seconds.")
    visual_objective: str = Field(default="", description="The educational goal of this scene.")
    on_screen_text: str = Field(default="", description="Text to be displayed on screen.")
    required_assets: List[str] = Field(default_factory=list, description="List of required asset IDs.")
    suggested_animations: List[str] = Field(default_factory=list, description="List of suggested animation effect names.")
    transition_out: str = Field(default="fade", description="Transition effect to the next scene.")

class StoryboardContent(BaseModel):
    scenes: List[Scene] = Field(description="A list of scenes that make up the storyboard.")

class MetadataContent(BaseModel):
    youtube_title: str = Field(description="Catchy, SEO-optimized title under 60 characters.")
    youtube_description: str = Field(description="2-3 engaging sentences summarizing the video.")
    instagram_caption: str = Field(description="Engaging caption formatted for Instagram.")
    hashtags: List[str] = Field(description="5-8 relevant hashtags.")
    cta: str = Field(description="A strong Call-To-Action to engage with the content.")
    keywords: List[str] = Field(description="5-10 SEO keywords as a list.")

class ContentPackage(BaseModel):
    lesson_id: str
    script: ScriptContent
    storyboard: StoryboardContent
    metadata: MetadataContent
