# -*- coding: utf-8 -*-
"""Cria o cliente autenticado do Google Ads (com o conserto de certificado)."""
import ssl_fix  # noqa: F401  (precisa vir ANTES do google.ads)
import os
import json
from google.ads.googleads.client import GoogleAdsClient

BASE = os.path.dirname(os.path.abspath(__file__))
MCC_ID = "4365289843"  # conta administradora "Maestro do Adwords"


def get_client():
    with open(os.path.join(BASE, "client_secret.json"), encoding="utf-8") as f:
        secret = json.load(f)
    info = secret.get("installed") or secret.get("web")
    with open(os.path.join(BASE, "refresh_token.txt"), encoding="utf-8") as f:
        refresh_token = f.read().strip()

    config = {
        "client_id": info["client_id"],
        "client_secret": info["client_secret"],
        "refresh_token": refresh_token,
        "login_customer_id": MCC_ID,
        "use_proto_plus": True,
        "developer_token": "",
    }
    return GoogleAdsClient.load_from_dict(config)


def listar_contas_ativas(client):
    """Retorna [(id, nome), ...] das contas de campanha ATIVAS sob a MCC."""
    ga = client.get_service("GoogleAdsService")
    query = (
        "SELECT customer_client.id, customer_client.descriptive_name, "
        "customer_client.manager, customer_client.status FROM customer_client"
    )
    contas = []
    for row in ga.search(customer_id=MCC_ID, query=query):
        c = row.customer_client
        if not c.manager and c.status.name == "ENABLED":
            contas.append((str(c.id), c.descriptive_name))
    contas.sort(key=lambda x: x[1])
    return contas
