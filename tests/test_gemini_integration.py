import pytest
import os
from unittest.mock import patch, MagicMock
from src.ai.generator import AIGenerator
from src.curriculum.models import LessonNode, Domain, Difficulty

@pytest.fixture
def mock_genai_client():
    with patch("src.ai.client.genai.Client") as MockClient:
        mock_instance = MagicMock()
        MockClient.return_value = mock_instance
        
        # Mock the models.generate_content method
        mock_response = MagicMock()
        # To simulate structured output successfully parsing, we just return a JSON string
        mock_response.text = '''{
            "title": "Test Title",
            "hook": "Test Hook",
            "body": ["Point 1", "Point 2"],
            "cta": "Test CTA",
            "keywords": ["test", "keyword"],
            "visuals": ["Visual 1"]
        }'''
        
        # In generator.py, it expects ScriptContent, StoryboardContent, and MetadataContent
        # We need to mock responses for all three stages!
        mock_responses = [
            # ScriptContent
            '''{
                "title": "Test Title",
                "hook": "Test Hook",
                "body": ["Point 1", "Point 2"],
                "cta": "Test CTA",
                "keywords": ["test", "keyword"],
                "visuals": ["Visual 1"]
            }''',
            # StoryboardContent
            '''{
                "scenes": [
                    {
                        "description": "Scene 1",
                        "visual_prompt": "Prompt 1",
                        "narration_snippet": "Snippet 1",
                        "duration_seconds": 5,
                        "visual_objective": "Obj 1",
                        "on_screen_text": "Text 1",
                        "required_assets": [],
                        "suggested_animations": [],
                        "transition_out": "fade"
                    }
                ]
            }''',
            # MetadataContent
            '''{
                "youtube_title": "YT Title",
                "youtube_description": "YT Desc",
                "instagram_caption": "IG Cap",
                "hashtags": ["#test"],
                "cta": "Click here",
                "keywords": ["key"]
            }'''
        ]
        
        def side_effect(*args, **kwargs):
            mock = MagicMock()
            mock.text = mock_responses.pop(0)
            return mock
            
        mock_instance.models.generate_content.side_effect = side_effect
        yield mock_instance

def test_ai_generator_pipeline(mock_genai_client, tmp_path):
    # Use tmp_path for output dir
    generator = AIGenerator(
        prompts_dir="data/prompts",
        output_dir=str(tmp_path),
        api_key="test_key"
    )
    
    lesson = LessonNode(
        lesson_id="test_lesson_123",
        title="Test Lesson",
        domain=Domain.NETWORKING,
        difficulty=Difficulty.BEGINNER,
        prerequisites=[],
        tags=[]
    )
    
    package = generator.generate_content_package(
        lesson=lesson,
        brand_voice="Professional",
        audience="Experts",
        kb_context="This is a test context"
    )
    
    assert package.lesson_id == "test_lesson_123"
    assert package.script.title == "Test Title"
    assert package.script.hook == "Test Hook"
    assert len(package.script.body) == 2
    
    assert len(package.storyboard.scenes) == 1
    assert package.metadata.youtube_title == "YT Title"
