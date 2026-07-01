class Validator:
    @staticmethod
    def validate_content_package(data: dict) -> bool:
        return "metadata_json_path" in data and "video_path" in data
