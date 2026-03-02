import configparser
import os
from pathlib import Path


class Config:
    """Configuration loader for different environments"""

    def __init__(self):
        self.config = configparser.ConfigParser()
        self._load_config()

    def _load_config(self):
        """Load configuration based on environment"""
        # Get environment from ENV variable, default to 'local'
        env = os.getenv("ENV", "local").lower()

        # Map environment to config file
        config_file = f"server{env}.cfg"
        config_path = Path(__file__).parent.parent / "config" / config_file

        if not config_path.exists():
            raise FileNotFoundError(
                f"Configuration file not found: {config_path}\n"
                f"Available environments: local, dev, qa, stg, prod"
            )

        self.config.read(config_path)
        print(f"✓ Loaded configuration from: {config_file}")

    # Database Configuration
    @property
    def database_url(self) -> str:
        """Get database connection URL"""
        host = self.config.get("database", "host")
        port = self.config.get("database", "port")
        username = self.config.get("database", "username")
        password = self.config.get("database", "password")
        database = self.config.get("database", "database")

        return f"postgresql://{username}:{password}@{host}:{port}/{database}"

    @property
    def db_host(self) -> str:
        return self.config.get("database", "host")

    @property
    def db_port(self) -> int:
        return self.config.getint("database", "port")

    @property
    def db_username(self) -> str:
        return self.config.get("database", "username")

    @property
    def db_password(self) -> str:
        return self.config.get("database", "password")

    @property
    def db_database(self) -> str:
        return self.config.get("database", "database")

    # App Configuration
    @property
    def app_host(self) -> str:
        return self.config.get("app", "host")

    @property
    def app_port(self) -> int:
        return self.config.getint("app", "port")

    @property
    def debug(self) -> bool:
        return self.config.getboolean("app", "debug")

    @property
    def reload(self) -> bool:
        return self.config.getboolean("app", "reload")

    # Logging Configuration
    @property
    def log_level(self) -> str:
        return self.config.get("logging", "level")

    @property
    def log_format(self) -> str:
        return self.config.get("logging", "format")

    # Email Configuration
    @property
    def smtp_host(self) -> str:
        return self.config.get("email", "smtp_host", fallback="smtp.gmail.com")

    @property
    def smtp_port(self) -> int:
        return self.config.getint("email", "smtp_port", fallback=587)

    @property
    def smtp_user(self) -> str:
        return self.config.get("email", "smtp_user", fallback="")

    @property
    def smtp_password(self) -> str:
        return self.config.get("email", "smtp_password", fallback="")

    @property
    def from_email(self) -> str:
        return self.config.get("email", "from_email", fallback=self.smtp_user)


# Global config instance
config = Config()
