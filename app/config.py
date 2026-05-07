from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    use_mock: bool = True
    port: int = 8000
    network_interface: str = "eth0"
    log_level: str = "INFO"

    class Config:
        env_file = ".env"


settings = Settings()
