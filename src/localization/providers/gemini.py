from src.localization.translator import BaseTranslationProvider

class GeminiProvider(BaseTranslationProvider):
    def translate(self, text: str, target_language: str) -> str:
        # For MVP, mock translation by appending language code unless it's a known protected term
        if text.strip() in ["DHCP", "DNS", "Firewall", "Linux", "Active Directory"]:
            return text
        return f"{text} [{target_language}]"
