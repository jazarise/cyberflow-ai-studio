import os
import shutil

class OutputExporter:
    @staticmethod
    def export(source_mp4: str, destination_dir: str, lesson_id: str):
        os.makedirs(destination_dir, exist_ok=True)
        dest_path = os.path.join(destination_dir, f"lesson_{lesson_id}.mp4")
        
        if source_mp4 != dest_path:
            shutil.copy2(source_mp4, dest_path)
            
        return dest_path
