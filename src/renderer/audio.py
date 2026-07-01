class AudioMixer:
    @staticmethod
    def get_ffmpeg_audio_args(narration_path: str, music_path: str, volume_music: float = 0.1) -> list:
        """
        Returns the FFmpeg arguments to mix narration and music with ducking/volume adjustment.
        """
        args = []
        filter_complex = []
        
        has_narration = narration_path and narration_path != ""
        has_music = music_path and music_path != ""
        
        if has_narration:
            args.extend(["-i", narration_path])
        if has_music:
            args.extend(["-i", music_path])
            
        if has_narration and has_music:
            # Mix both streams
            filter_complex.append(f"[1:a]volume={volume_music}[music];[0:a][music]amix=inputs=2:duration=first[aout]")
            args.extend(["-filter_complex", "".join(filter_complex), "-map", "[aout]"])
        elif has_narration:
            args.extend(["-map", "0:a"])
        elif has_music:
            filter_complex.append(f"[0:a]volume={volume_music}[aout]")
            args.extend(["-filter_complex", "".join(filter_complex), "-map", "[aout]"])
            
        return args
