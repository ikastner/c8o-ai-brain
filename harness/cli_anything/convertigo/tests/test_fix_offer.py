"""Tests correctifs scriptables (parse correctif)."""

from cli_anything.convertigo.core import fix_offer as fix_mod


def test_parse_gradle_from_backticks():
    c = "Lancer `./gradlew :gradle-plugin:publishToMavenLocal` puis relancer load."
    argv = fix_mod.parse_gradle_command_from_correctif(c)
    assert argv is not None
    assert "gradlew" in argv[0]
    assert "publishToMavenLocal" in " ".join(argv)


def test_parse_gradle_embedded_in_sentence():
    c = "Depuis le clone : `./gradlew :gradle-plugin:publishToMavenLocal`"
    argv = fix_mod.parse_gradle_command_from_correctif(c)
    assert argv is not None
    assert any("publishToMavenLocal" in x for x in argv)
