from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ENSO Monitor API"
    app_version: str = "0.1.0"
    app_description: str = (
        "API de visualisation des données climatiques ENSO "
        "(indice ONI - NOAA)"
    )
    debug: bool = False
    database_url: str = "postgresql://user:password@localhost:5432/enso_monitor"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


settings = Settings()
