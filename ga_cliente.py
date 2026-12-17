# -*- coding: utf-8 -*-
"""Credenciais OAuth para o Google Analytics (GA4).

Reaproveita o MESMO login do Google Ads (client_secret.json + refresh_token.txt).
O refresh token precisa ter sido gerado com o escopo de Analytics
(ver generate_refresh_token.py).
"""
import ssl_fix  # noqa: F401  (precisa vir ANTES das libs Google)
import os
import json
from google.oauth2.credentials import Credentials

BASE = os.path.dirname(os.path.abspath(__file__))
SCOPES = ["https://www.googleapis.com/auth/analytics.readonly"]


def get_credentials():
    with open(os.path.join(BASE, "client_secret.json"), encoding="utf-8") as f:
        secret = json.load(f)
    info = secret.get("installed") or secret.get("web")
    with open(os.path.join(BASE, "refresh_token.txt"), encoding="utf-8") as f:
        refresh_token = f.read().strip()

    return Credentials(
        token=None,
        refresh_token=refresh_token,
        client_id=info["client_id"],
        client_secret=info["client_secret"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=SCOPES,
    )
