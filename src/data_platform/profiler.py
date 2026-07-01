class DataProfiler:
    """Profiles raw data to extract statistics and schema."""
    
    def profile(self, data_sample: list[dict]) -> dict:
        """Returns mock profiling stats."""
        return {
            "record_count": len(data_sample),
            "inferred_schema": {k: type(v).__name__ for k, v in data_sample[0].items()} if data_sample else {}
        }
