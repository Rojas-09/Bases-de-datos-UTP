from django.test import SimpleTestCase

from .settings_utils import env_to_bool, env_to_list


class SettingsUtilsTests(SimpleTestCase):
    def test_env_to_bool_interpreta_valores_verdaderos_y_falsos(self):
        self.assertTrue(env_to_bool("true"))
        self.assertTrue(env_to_bool(" 1 "))
        self.assertFalse(env_to_bool("false"))
        self.assertFalse(env_to_bool("0"))

    def test_env_to_bool_usa_default_cuando_no_hay_valor(self):
        self.assertTrue(env_to_bool(None, default=True))
        self.assertFalse(env_to_bool(None, default=False))

    def test_env_to_list_separa_y_limpia_hosts(self):
        self.assertEqual(
            env_to_list("example.com, api.example.com , ,localhost"),
            ["example.com", "api.example.com", "localhost"],
        )

    def test_env_to_list_retorna_default_si_no_hay_valor(self):
        self.assertEqual(env_to_list(None, default=["localhost"]), ["localhost"])
