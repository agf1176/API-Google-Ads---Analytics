# -*- coding: utf-8 -*-
"""Faz o Python E o gRPC confiarem nos certificados do Windows (antivirus/proxy).

Importe este modulo ANTES de qualquer import do google.ads / grpc.
"""
import os
import ssl

try:
    import certifi
    _CERTIFI = certifi.where()
except Exception:
    _CERTIFI = None

BASE = os.path.dirname(os.path.abspath(__file__))
BUNDLE = os.path.join(BASE, "cacert_windows.pem")


def _build_bundle():
    blocks = []
    if _CERTIFI and os.path.exists(_CERTIFI):
        with open(_CERTIFI, "r", encoding="utf-8") as f:
            blocks.append(f.read())
    for store in ("ROOT", "CA"):
        try:
            for cert, encoding, _trust in ssl.enum_certificates(store):
                if encoding == "x509_asn":
                    blocks.append(ssl.DER_cert_to_PEM_cert(cert))
        except Exception:
            pass
    with open(BUNDLE, "w", encoding="utf-8") as f:
        f.write("\n".join(blocks))


# (Re)cria o cofre sempre, para pegar qualquer certificado novo do sistema.
_build_bundle()

# gRPC (usado pela API do Google Ads) le esta variavel de ambiente:
os.environ["GRPC_DEFAULT_SSL_ROOTS_FILE_PATH"] = BUNDLE
# requests / urllib tambem passam a usar o mesmo cofre:
os.environ.setdefault("REQUESTS_CA_BUNDLE", BUNDLE)
os.environ.setdefault("SSL_CERT_FILE", BUNDLE)
