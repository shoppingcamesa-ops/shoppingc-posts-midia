"""Regressão do publicador Shopping C. Rodar: python3 -I -m unittest discover -s publicador/testes"""
import datetime as dt, io, json, os, sys, tempfile, unittest, urllib.error
from unittest import mock
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import publicar


def falha(codigo, corpo):
    def _urlopen(req, timeout=None):
        raise urllib.error.HTTPError(req.full_url, codigo, "erro", {}, io.BytesIO(json.dumps(corpo).encode()))
    return _urlopen


class FakeMeta:
    ig, chamadas = "1", []

    def ig_story(self, item):
        self.chamadas.append(("instagram", item["id"])); return "ig1"

    def fb_story(self, item):
        self.chamadas.append(("facebook", item["id"])); return "fb1"


class TestPublicador(unittest.TestCase):
    def test_pino_recusa_outra_pagina(self):
        with self.assertRaises(publicar.TokenErrado):
            publicar.conferir_pino("Quintal de Negócios", "_quintaldenegocios")

    def test_pino_recusa_ig_errado(self):
        with self.assertRaises(publicar.TokenErrado):
            publicar.conferir_pino("Shopping C", "camesaoficial")

    def test_pino_aceita_shopping_c(self):
        publicar.conferir_pino("Shopping C", "shoppingcoficial")

    def test_item_feito_nao_republica(self):
        m = FakeMeta(); m.chamadas = []
        item = {"id": "x", "tipo": "story", "redes": ["instagram", "facebook"], "midia": ["u"], "legenda": "",
                "feito": {"instagram": "ja"}}
        publicar.publicar_item(m, item)
        self.assertEqual(m.chamadas, [("facebook", "x")])
        self.assertEqual(item["feito"]["instagram"], "ja")

    def test_pendente_respeita_tentativas_e_pular(self):
        base = {"redes": ["instagram"], "feito": {}}
        self.assertTrue(publicar.pendente(dict(base)))
        self.assertFalse(publicar.pendente(dict(base, tentativas=publicar.TENTATIVAS)))
        self.assertFalse(publicar.pendente(dict(base, pular="x")))

    def test_token_de_outra_pagina_nao_publica_e_falha(self):
        resposta = {"id": "9", "name": "Quintal de Negócios",
                    "instagram_business_account": {"id": "8", "username": "_quintaldenegocios"}}
        with mock.patch.object(publicar, "chamar", return_value=resposta), \
             mock.patch.dict(os.environ, {"META_TOKEN": "t"}), mock.patch.object(publicar, "publicar_item") as pub:
            self.assertEqual(publicar.main(), 1)
            pub.assert_not_called()

    def test_token_invalido_falha_so_no_teste_manual(self):
        erro = publicar.ErroMeta("HTTP 400: Invalid OAuth access token")
        with mock.patch.object(publicar, "chamar", side_effect=erro), \
             mock.patch.dict(os.environ, {"META_TOKEN": "t"}):
            with mock.patch.object(sys, "argv", ["publicar.py", "--teste"]):
                self.assertEqual(publicar.main(), 1)
            with mock.patch.object(sys, "argv", ["publicar.py"]):
                self.assertEqual(publicar.main(), 0)

    def test_erro_meta_vira_ErroMeta(self):
        corpo = {"error": {"message": "Session has expired", "code": 190, "error_subcode": 463}}
        with mock.patch("urllib.request.urlopen", falha(400, corpo)):
            with self.assertRaises(publicar.ErroMeta) as c:
                publicar.chamar("GET", "https://graph.facebook.com/x")
        self.assertIn("code 190", str(c.exception))

    def test_grava_apos_cada_rede(self):
        m = FakeMeta(); m.chamadas = []; estados = []
        item = {"id": "y", "tipo": "story", "redes": ["instagram", "facebook"], "midia": ["u"], "legenda": ""}
        publicar.publicar_item(m, item, lambda: estados.append(dict(item["feito"])))
        self.assertEqual(estados, [{"instagram": "ig1"}, {"instagram": "ig1", "facebook": "fb1"}])


if __name__ == "__main__":
    unittest.main()
