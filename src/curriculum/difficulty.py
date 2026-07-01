from .models import Difficulty, LessonNode

class DifficultyEngine:
    @staticmethod
    def weight_difficulty(node: LessonNode, last_difficulty: Difficulty) -> int:
        """
        Returns a score penalty. We prefer nodes that match or slightly increase difficulty.
        A huge jump (Beginner -> Expert) gets a large penalty.
        A drop (Expert -> Beginner) gets a medium penalty.
        """
        diff = node.difficulty.value - last_difficulty.value
        
        if diff == 0:
            return 0 # Perfect match
        elif diff == 1:
            return 1 # Smooth progression
        elif diff < 0:
            return 3 + abs(diff) # Dropping difficulty is slightly penalized, but acceptable for new tracks
        else:
            return 10 * diff # Huge jumps heavily penalized
