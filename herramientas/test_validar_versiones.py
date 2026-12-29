import unittest

from validar_versiones import problemas

APP = {"appId": "a.b", "nombre": "A", "versionName": "1", "versionCode": 2, "minSdk": 26,
       "sha256": "0" * 64, "apkUrl": "https://github.com/el-ermitanho/x/a.apk"}


def con(**cambios):
    return {"schemaVersion": 1, "apps": {"a.b": {**APP, **cambios}}}


class Pruebas(unittest.TestCase):
    def test_bien(self):
        self.assertEqual(problemas(con()), [])

    def test_cada_error_se_detecta(self):
        for cambio in ({"appId": "otra"}, {"nombre": ""}, {"versionName": None}, {"versionCode": "2"},
                       {"versionCode": True}, {"minSdk": 0}, {"sha256": "F" * 64}, {"sha256": None},
                       {"apkUrl": "https://github.com/el-ermitanho.otro/a.apk"}, {"apkUrl": None}):
            with self.subTest(cambio):
                self.assertEqual(len(problemas(con(**cambio))), 1)

    def test_estructura(self):
        for malo in ([], {}, {"schemaVersion": 1}, {"schemaVersion": 1, "apps": {}}, {"schemaVersion": 1, "apps": {"a": 1}}):
            with self.subTest(malo):
                self.assertTrue(problemas(malo))


if __name__ == "__main__":
    unittest.main()
