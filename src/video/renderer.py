import os
import logging
import ffmpeg

logger = logging.getLogger(__name__)

class VideoRenderer:
    @staticmethod
    def stitch_scenes(scene_files: list[str], output_path: str):
        """
        Uses ffmpeg-python to concatenate multiple scene MP4 files into a single video.
        """
        logger.info(f"Stitching {len(scene_files)} scenes into {output_path}")
        
        if not scene_files:
            raise ValueError("No scenes provided for stitching.")
            
        if len(scene_files) == 1:
            # Just rename/copy if there's only one scene
            os.rename(scene_files[0], output_path)
            return

        # Prepare ffmpeg concat
        try:
            # Create a file list for ffmpeg concat demuxer
            list_file = output_path + ".list"
            with open(list_file, "w") as f:
                for sf in scene_files:
                    # ffmpeg concat requires paths to be escaped properly or relative
                    f.write(f"file '{os.path.abspath(sf)}'\n")
            
            ffmpeg.input(list_file, format='concat', safe=0).output(output_path, c='copy').run(overwrite_output=True, quiet=True)
            
            # Cleanup
            os.remove(list_file)
            for sf in scene_files:
                if os.path.exists(sf):
                    os.remove(sf)
                    
            logger.info(f"Stitching complete: {output_path}")
        except ffmpeg.Error as e:
            logger.error(f"FFmpeg error: {e.stderr.decode() if e.stderr else str(e)}")
            raise RuntimeError(f"Failed to stitch scenes: {e}")
