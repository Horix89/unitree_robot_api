from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    use_mock: bool = True
    port: int = 8000
    network_interface: str = "eth0"
    log_level: str = "INFO"
    auth_username: str = "admin"
    auth_email: str = "admin@example.com"
    auth_password: str = "changeme"
    jwt_secret_key: str = "changeme-secret"
    jwt_expire_minutes: int = 60
    users_file: str = "users.json"

    class Config:
        env_file = ".env"


settings = Settings()
