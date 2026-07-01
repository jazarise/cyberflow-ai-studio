import re
from typing import List

class SentenceSplitter:
    def __init__(self, max_chars_per_line: int = 25):
        self.max_chars = max_chars_per_line

    def split(self, text: str) -> List[str]:
        """
        Splits text into chunks prioritizing punctuation and keeping below max_chars when possible.
        """
        words = text.split()
        chunks = []
        current_chunk = []
        
        for word in words:
            current_len = sum(len(w) for w in current_chunk) + len(current_chunk) # Includes spaces
            if current_len + len(word) + 1 > self.max_chars and current_chunk:
                chunks.append(" ".join(current_chunk))
                current_chunk = [word]
            else:
                current_chunk.append(word)
                # If word ends with punctuation, strongly prefer breaking
                if re.match(r'.*[.,!?:]$', word):
                    chunks.append(" ".join(current_chunk))
                    current_chunk = []
                    
        if current_chunk:
            chunks.append(" ".join(current_chunk))
            
        return [c.strip() for c in chunks if c.strip()]
