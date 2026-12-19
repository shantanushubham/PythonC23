import os
from unittest.mock import patch

from django.test import SimpleTestCase

from config.environments.env import (
    BaseEnvironment,
    LocalEnvironment,
    ProductionEnvironment,
    get_environment,
)


class EnvironmentTests(SimpleTestCase):
    def test_getters_return_constructor_values(self):
        env = BaseEnvironment(
            env_name="local",
            db_name="ledger",
            db_user="ledger",
            db_password="secret",
            db_host="localhost",
            db_port=5432,
            redis_host="localhost",
            redis_port=6379,
            redis_password="redis-secret",
        )
        self.assertEqual(env.get_env_name(), "local")
        self.assertEqual(env.get_db_name(), "ledger")
        self.assertEqual(env.get_db_user(), "ledger")
        self.assertEqual(env.get_db_password(), "secret")
        self.assertEqual(env.get_db_host(), "localhost")
        self.assertEqual(env.get_db_port(), 5432)
        self.assertEqual(env.get_redis_host(), "localhost")
        self.assertEqual(env.get_redis_port(), 6379)
        self.assertEqual(env.get_redis_password(), "redis-secret")

    def test_stored_fields_are_private(self):
        env = BaseEnvironment(env_name="local", db_name="ledger")
        for name in (
            "env_name",
            "db_name",
            "db_user",
            "db_password",
            "db_host",
            "db_port",
            "redis_host",
            "redis_port",
            "redis_password",
        ):
            self.assertFalse(hasattr(env, name))

    def test_local_and_production_names(self):
        self.assertEqual(LocalEnvironment().get_env_name(), "local")
        self.assertEqual(ProductionEnvironment().get_env_name(), "production")

    def test_get_environment_defaults_to_local(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("ENV", None)
            self.assertEqual(get_environment().get_env_name(), "local")

    def test_get_environment_reads_production(self):
        with patch.dict(os.environ, {"ENV": "production"}):
            self.assertEqual(get_environment().get_env_name(), "production")

    def test_unknown_environment_is_rejected(self):
        with patch.dict(os.environ, {"ENV": "staging"}):
            with self.assertRaisesMessage(ValueError, "Invalid environment name: staging"):
                get_environment()
