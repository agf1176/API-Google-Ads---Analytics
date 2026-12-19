# -*- coding: utf-8 -*-
"""Credenciais para o Google Analytics (GA4).

Ordem de prioridade:
  1. service_account.json  -> Conta de Servico (PERMANENTE, nao expira)  [recomendado]
  2. client_secret.json + refresh_token.txt  -> login OAuth (expira em ~7 dias no modo teste)

Basta existir o arquivo service_account.json na pasta que todos os
relatorios passam a usar a Conta de Servico automaticamente.
"""
import ssl_fix  # noqa: F401  (precisa vir ANTES das libs Google)
import os
import json
from google.oauth2 import service_account
from google.oauth2.credentials import Credentials

BASE = os.path.dirname(os.path.abspath(__file__))
SCOPES = ["https://www.googleapis.com/auth/analytics.readonly"]
SA_PATH = os.path.join(BASE, "service_account.json")


def get_credentials():
    # 1) Conta de Servico (permanente) -- preferida
    if os.path.exists(SA_PATH):
        return service_account.Credentials.from_service_account_file(
            SA_PATH, scopes=SCOPES
        )

    # 2) Reserva: login OAuth (expira em ~7 dias enquanto o app estiver "Em teste")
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
