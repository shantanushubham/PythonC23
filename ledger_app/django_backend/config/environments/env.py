from dotenv import load_dotenv
import logging
import os

load_dotenv()

logger = logging.getLogger(__name__)


class BaseEnvironment:

    def __init__(
        self,
        env_name: str,
        db_name: str = os.environ.get("DB_NAME"),
        db_user: str = os.environ.get("DB_USER"),
        db_password: str = os.environ.get("DB_PASSWORD"),
        db_host: str = os.environ.get("DB_HOST"),
        db_port: int = os.environ.get("DB_PORT"),
        redis_host: str = os.environ.get("REDIS_HOST"),
        redis_port: int = os.environ.get("REDIS_PORT"),
        redis_password: str = os.environ.get("REDIS_PASSWORD"),
    ):
        self.__env_name = env_name
        self.__db_name = db_name
        self.__db_user = db_user
        self.__db_host = db_host
        self.__db_port = db_port
        self.__redis_host = redis_host
        self.__redis_port = redis_port
        # Talk to secret manager to get the password
        self.__db_password = db_password
        self.__redis_password = redis_password

    def get_env_name(self) -> str:
        return self.__env_name

    def get_db_name(self) -> str:
        return self.__db_name

    def get_db_user(self) -> str:
        return self.__db_user

    def get_db_password(self) -> str:
        return self.__db_password

    def get_db_host(self) -> str:
        return self.__db_host

    def get_db_port(self) -> int:
        return self.__db_port

    def get_redis_host(self) -> str:
        return self.__redis_host

    def get_redis_port(self) -> int:
        return self.__redis_port

    def get_redis_password(self) -> str:
        return self.__redis_password


class LocalEnvironment(BaseEnvironment):
    def __init__(self):
        super().__init__(env_name="local")


class ProductionEnvironment(BaseEnvironment):
    def __init__(self):
        super().__init__(env_name="production")


def get_environment() -> BaseEnvironment:
    env_name = os.environ.get("ENV", "local")
    if env_name == "local":
        environment = LocalEnvironment()
    elif env_name == "production":
        environment = ProductionEnvironment()
    else:
        logger.error(f"action=get_environment, env_name={env_name}, status=error")
        raise ValueError(f"Invalid environment name: {env_name}")
    logger.info(f"action=get_environment, env_name={env_name}, status=success")
    return environment

        
