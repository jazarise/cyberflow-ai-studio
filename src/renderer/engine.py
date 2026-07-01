import logging
import os
from src.visuals.models import VisualPlan
from .config import default_config
from .timeline import TimelineEngine
from .composer import FrameComposer
from .ffmpeg import FFmpegRunner
from .audio import AudioMixer
from .subtitles import SubtitleEngine
from .validator import VideoValidator
from .exporter import OutputExporter

logger = logging.getLogger(__name__)

class RenderEngine:
    def __init__(self, config=default_config):
        self.config = config
        self.ffmpeg = FFmpegRunner(config)
        self.validator = VideoValidator(config)
        self.composer = FrameComposer(config)

    def render(self, plan: VisualPlan, output_dir: str,
               narration_path: str = "", music_path: str = "") -> str:
        
        logger.info(f"Starting rendering for lesson {plan.lesson_id}")
        
        temp_output = os.path.join(output_dir, f"temp_{plan.lesson_id}.mp4")
        srt_path = os.path.join(output_dir, f"{plan.lesson_id}.srt")
        
        # 1. Generate Subtitles
        SubtitleEngine.generate_srt(plan, srt_path)
        
        # 2. Setup audio args (silent fallback built in AudioMixer if empty)
        audio_args = AudioMixer.get_ffmpeg_audio_args(narration_path, music_path, self.config.music_volume)
        
        # 3. Setup subtitle filter. Use normalized absolute path for FFmpeg.
        # Escaping backslashes for Windows FFmpeg
        safe_srt = srt_path.replace('\\', '/')
        # Windows drives like C:/ need special escaping in filter syntax, e.g. C\\:/
        safe_srt = safe_srt.replace(':', '\\:')
        subtitle_filter = f"subtitles='{safe_srt}'"
        
        # 4. Timeline and Composer
        timeline = TimelineEngine(plan, self.config.fps)
        
        def frame_generator():
            for frame_num, time_sec, scene in timeline.frames():
                yield self.composer.compose_frame(scene, time_sec)
                
        # 5. Execute FFmpeg
        self.ffmpeg.execute(frame_generator(), temp_output, audio_args, subtitle_filter)
        
        # 6. Validate
        if not self.validator.validate(temp_output):
            raise RuntimeError("Video rendering validation failed.")
            
        # 7. Export final
        final_path = OutputExporter.export(temp_output, output_dir, plan.lesson_id)
        
        # Cleanup temp
        if temp_output != final_path and os.path.exists(temp_output):
            os.remove(temp_output)
            
        logger.info(f"Rendering complete: {final_path}")
        return final_path
