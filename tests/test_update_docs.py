"""U5 of docs/AUTO_UPDATE_PLAN.md: the FAQ (EN + FR), CHANGELOG and QA
checklist describe the update check as the code really does it."""

from pathlib import Path

import pytest

from core.updates import checker, version_check

ROOT = Path(__file__).resolve().parents[1]
FAQ = {"en": ROOT / "wiki" / "FAQ.md", "fr": ROOT / "wiki" / "FAQ_fr.md"}

# What each page must name, exactly as the code/UI has it.
UI = {
    "en": ["## Updates", "Help → Check for Updates…", "Tools → Preferences → Advanced → Updates",
           "Check for updates at startup", "What's new", "Download", "Later", "Skip this version",
           "48 hours"],
    "fr": ["## Mises à jour", "Aide → Rechercher des mises à jour…",
           "Outils → Préférences → Avancé → Mises à jour",
           "Rechercher des mises à jour au démarrage", "Nouveautés", "Télécharger", "Plus tard",
           "Ignorer cette version", "48 heures"],
}


@pytest.mark.parametrize("lang", ["en", "fr"])
def test_faq_names_the_real_switches(lang):
    text = FAQ[lang].read_text(encoding="utf-8")
    assert f"{checker.ENV_DISABLE}=1" in text
    assert f"`{checker.MARKER_FILE}`" in text
    assert "latest.json" in text and "User-Agent: PyGameMaker/" in text
    assert version_check.GRACE_PERIOD.total_seconds() == 48 * 3600
    for needle in UI[lang]:
        assert needle in text, (lang, needle)


def test_faq_labels_match_the_french_translations():
    """The French FAQ quotes buttons/menus; they must be what the IDE shows."""
    ts = (ROOT / "translations" / "pygm2_fr.ts").read_text(encoding="utf-8")
    for label in ["Nouveautés", "Télécharger", "Plus tard", "Ignorer cette version",
                  "Rechercher des mises à jour au démarrage", "Mises à jour", "Avancé",
                  "&amp;Préférences...", "&amp;Aide", "&amp;Outils"]:
        assert f"<translation>{label}</translation>" in ts, label


def test_french_faq_keeps_its_accents():
    section = FAQ["fr"].read_text(encoding="utf-8").split("## Mises à jour", 1)[1].split("\n## ", 1)[0]
    for word in ("à", "é", "è"):
        assert word in section
    for unaccented in ("Mises a jour", "desactive", "verifie", "demarrage"):
        assert unaccented not in section


def test_changelog_and_checklist():
    log = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").split("## [", 2)[1]   # Unreleased
    assert "Check for Updates" in log and checker.MARKER_FILE in log and "latest.json" in log
    qa = (ROOT / "docs" / "RELEASE_QA_CHECKLIST.md").read_text(encoding="utf-8")
    assert "### 18a. Update notice" in qa
    for needle in (checker.MARKER_FILE, checker.ENV_DISABLE, checker.ENV_URL, "Skip this version", "48 h"):
        assert needle in qa, needle
