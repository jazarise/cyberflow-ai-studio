from src.localization.translator import BaseTranslationProvider

class GoogleTranslateProvider(BaseTranslationProvider):
    def translate(self, text: str, target_language: str) -> str:
        if text.strip() in ["DHCP", "DNS", "Firewall", "Linux", "Active Directory"]:
            return text
        return f"{text} [{target_language}]"
