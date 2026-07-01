class AnimationPlanner:
    """
    Maps semantic animation requests to specific coordinate logic.
    For example, 'tcp_handshake' means drawing 3 lines with arrows sequentially.
    """
    
    AVAILABLE_ANIMATIONS = [
        "packet_flow",
        "tcp_handshake",
        "dora_process"
    ]
    
    @staticmethod
    def plan_animation(animation_type: str, duration: float) -> dict:
        if animation_type not in AnimationPlanner.AVAILABLE_ANIMATIONS:
            return {"valid": False}
            
        return {
            "valid": True,
            "type": animation_type,
            "duration": duration,
            "instructions": f"Execute procedural logic for {animation_type}"
        }
