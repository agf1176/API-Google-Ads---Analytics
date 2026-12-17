# -*- coding: utf-8 -*-
"""Testa a conexao e lista as contas do Google Ads acessiveis."""
import ssl_fix  # noqa: F401  (precisa vir ANTES do google.ads)
import os
import json
from google.ads.googleads.client import GoogleAdsClient

BASE = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE, "client_secret.json"), encoding="utf-8") as f:
    secret = json.load(f)
info = secret.get("installed") or secret.get("web")

with open(os.path.join(BASE, "refresh_token.txt"), encoding="utf-8") as f:
    refresh_token = f.read().strip()

config = {
    "client_id": info["client_id"],
    "client_secret": info["client_secret"],
    "refresh_token": refresh_token,
    "use_proto_plus": True,
}


def build(cfg):
    return GoogleAdsClient.load_from_dict(cfg)


try:
    client = build(config)
except Exception:
    config["developer_token"] = ""
    client = build(config)

customer_service = client.get_service("CustomerService")
accessible = customer_service.list_accessible_customers()

print("CONTAS_ACESSIVEIS:")
for rn in accessible.resource_names:
    print("  ", rn)
print("FIM")
