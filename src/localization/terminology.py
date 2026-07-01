from .models import GlossaryTerm

# Protected technical terminology for Cybersecurity
DEFAULT_GLOSSARY = [
    GlossaryTerm(term="DHCP", target="DHCP", protected=True),
    GlossaryTerm(term="DNS", target="DNS", protected=True),
    GlossaryTerm(term="Active Directory", target="Active Directory", protected=True),
    GlossaryTerm(term="Firewall", target="Firewall", protected=True),
    GlossaryTerm(term="Linux", target="Linux", protected=True),
    GlossaryTerm(term="IP Address", target="IP Address", protected=True),
    GlossaryTerm(term="CyberFlow", target="CyberFlow", protected=True) # Brand
]
