import subprocess
import logging
from typing import Iterator
from .config import default_config

logger = logging.getLogger(__name__)

class FFmpegRunner:
    def __init__(self, config=default_config):
        self.config = config

    def execute(self, frame_generator: Iterator[bytes], output_path: str, audio_args: list, subtitle_filter: str):
        """
        Spawns FFmpeg and pipes raw frames into its stdin.
        """
        # Construct the FFmpeg command
        command = [
            "ffmpeg",
            "-y", # Overwrite output
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{self.config.width}x{self.config.height}",
            "-pix_fmt", "rgb24",
            "-r", str(self.config.fps),
            "-i", "-", # Input from stdin
        ]
        
        # Add audio inputs
        command.extend(audio_args)
        
        # Add video filters (subtitles)
        if subtitle_filter:
            command.extend(["-vf", subtitle_filter])
            
        # Add output settings
        command.extend([
            "-c:v", self.config.video_codec,
            "-b:v", self.config.bitrate,
            "-pix_fmt", "yuv420p", # Essential for broad player compatibility
        ])
        
        # If we have audio, specify codec
        if audio_args:
            command.extend(["-c:a", self.config.audio_codec])
            
        command.append(output_path)
        
        logger.info(f"Starting FFmpeg with command: {' '.join(command)}")
        
        # Start subprocess
        try:
            process = subprocess.Popen(
                command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Pipe frames
            frames_written = 0
            for frame_bytes in frame_generator:
                process.stdin.write(frame_bytes)
                frames_written += 1
                
            # Close stdin to signal end of stream
            process.stdin.close()
            process.wait()
            
            if process.returncode != 0:
                error = process.stderr.read().decode('utf-8')
                logger.error(f"FFmpeg failed: {error}")
                raise RuntimeError(f"FFmpeg failed with exit code {process.returncode}")
                
            logger.info(f"Successfully piped {frames_written} frames to FFmpeg.")
            
        except FileNotFoundError:
            logger.error("FFmpeg not found. Ensure it is installed and in your PATH.")
            raise
