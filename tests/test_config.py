from app.core.config import Settings


def test_settings_default():

    settings = Settings(
        _env_file=None,
    )

    assert (
        settings.APP_NAME
        == "Enterprise Research Agent"
    )

    assert settings.APP_ENV == "development"


def test_settings_custom():

    settings = Settings(
        _env_file=None,
        APP_ENV="testing",
        DEBUG=True,
    )

    assert settings.APP_ENV == "testing"

    assert settings.DEBUG is True


def test_production_property():

    settings = Settings(
        _env_file=None,
        APP_ENV="production",
    )

    assert settings.is_production is True