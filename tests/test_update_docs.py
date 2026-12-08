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
    # Everything newer than 1.6.3 (the updater shipped in 1.7.0; Unreleased alone is empty
    # right after a release).
    log = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").split("## [1.6.3]", 1)[0]
    assert "Check for Updates" in log and checker.MARKER_FILE in log and "latest.json" in log
    qa = (ROOT / "docs" / "RELEASE_QA_CHECKLIST.md").read_text(encoding="utf-8")
    assert "### 18a. Update notice" in qa
    for needle in (checker.MARKER_FILE, checker.ENV_DISABLE, checker.ENV_URL, "Skip this version", "48 h"):
        assert needle in qa, needle


# --- U10: Install in place -----------------------------------------------------

INSTALL_UI = {
    "en": ["### How does Install work?", "**Install**", "**Restart Now**", "**Later**", "**Cancel**"],
    "fr": ["### Comment fonctionne Installer ?", "**Installer**", "**Redémarrer maintenant**",
           "**Plus tard**", "**Annuler**"],
}


@pytest.mark.parametrize("lang", ["en", "fr"])
def test_faq_describes_install_and_the_kept_old_file(lang):
    from core.updates import swap
    text = FAQ[lang].read_text(encoding="utf-8")
    for needle in INSTALL_UI[lang]:
        assert needle in text, (lang, needle)
    for windows, current in ((True, "PyGameMaker.exe"), (False, "PyGameMaker")):
        assert f"`{swap.old_path(current, windows=windows).name}`" in text, (lang, windows)


def test_french_install_labels_are_the_ide_ones():
    ts = (ROOT / "translations" / "pygm2_fr.ts").read_text(encoding="utf-8")
    for label in ["Installer", "Redémarrer maintenant", "Plus tard", "Annuler"]:
        assert f"<translation>{label}</translation>" in ts, label


def test_changelog_and_checklist_cover_install():
    # Everything newer than 1.6.3 (the updater shipped in 1.7.0; Unreleased alone is empty
    # right after a release).
    log = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").split("## [1.6.3]", 1)[0]
    assert "Install updates in place" in log and "Restart Now" in log
    qa = (ROOT / "docs" / "RELEASE_QA_CHECKLIST.md").read_text(encoding="utf-8")
    assert "### 18b. Install in place" in qa and "PyGameMaker.old.exe" in qa
