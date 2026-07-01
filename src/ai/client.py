import os
from typing import Type, TypeVar, Optional
from pydantic import BaseModel
from google import genai
from google.genai import types
from google.genai.errors import APIError

T = TypeVar('T', bound=BaseModel)

class GeminiClient:
    def __init__(self, api_key: Optional[str] = None):
        key = api_key or os.getenv("GEMINI_API_KEY")
        if not key:
            raise ValueError("GEMINI_API_KEY is not set.")
        self.client = genai.Client(api_key=key)
        self.model_name = "gemini-2.5-flash"

    def generate_structured_output(self, prompt: str, schema: Type[T], system_prompt: Optional[str] = None) -> T:
        """
        Calls Gemini and expects a structured JSON output matching the given Pydantic schema.
        """
        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema,
            temperature=0.7,
        )
        if system_prompt:
            config.system_instruction = system_prompt
            
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=config
            )
            
            # The SDK can parse directly if we pass response_schema, but we can also just parse the text.
            # actually, response.parsed is available if response_schema is used in some versions. 
            # We'll just parse the JSON text directly to be safe and compatible.
            if response.text:
                return schema.model_validate_json(response.text)
            else:
                raise ValueError("Empty response from Gemini")
        except APIError as e:
            raise RuntimeError(f"Gemini API Error: {e}")
        except Exception as e:
            raise RuntimeError(f"Failed to generate structured output: {e}")
