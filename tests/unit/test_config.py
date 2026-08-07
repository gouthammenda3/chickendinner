"""Tests for configuration management."""

from app.config.settings import Settings


class TestSettings:
    """Tests for application settings."""

    def test_settings_defaults(self, monkeypatch):
        """Test default settings values."""
        # Clear environment to test defaults
        from app.config.settings import get_settings

        get_settings.cache_clear()

        # Remove any env vars that would override defaults
        monkeypatch.delenv("DATABASE_URL", raising=False)
        monkeypatch.delenv("LOG_LEVEL", raising=False)
        monkeypatch.delenv("ENABLE_SEMANTIC_RANKING", raising=False)

        settings = Settings()
        assert settings.database_url == "sqlite:///./job_assistant.db"
        assert settings.log_level == "INFO"
        assert settings.enable_semantic_ranking is False
        assert settings.max_concurrent_source_requests == 5
        assert settings.judge_pass_score == 90

    def test_settings_from_env(self, monkeypatch):
        """Test settings from environment variables."""
        from app.config.settings import get_settings

        get_settings.cache_clear()

        monkeypatch.setenv("DATABASE_URL", "sqlite:///test.db")
        monkeypatch.setenv("LOG_LEVEL", "DEBUG")
        monkeypatch.setenv("ENABLE_SEMANTIC_RANKING", "true")

        settings = Settings()
        assert settings.database_url == "sqlite:///test.db"
        assert settings.log_level == "DEBUG"
        assert settings.enable_semantic_ranking is True

    def test_settings_numeric_values(self, monkeypatch):
        """Test numeric settings from environment."""
        from app.config.settings import get_settings

        get_settings.cache_clear()

        monkeypatch.setenv("MAX_CONCURRENT_SOURCE_REQUESTS", "10")
        monkeypatch.setenv("REQUEST_TIMEOUT_SECONDS", "60")
        monkeypatch.setenv("MAX_REVISION_ITERATIONS", "5")

        settings = Settings()
        assert settings.max_concurrent_source_requests == 10
        assert settings.request_timeout_seconds == 60
        assert settings.max_revision_iterations == 5
