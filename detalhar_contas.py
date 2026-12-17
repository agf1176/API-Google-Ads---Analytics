# -*- coding: utf-8 -*-
"""Mostra nome, tipo e moeda de cada conta acessivel."""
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
    "developer_token": "",
}
client = GoogleAdsClient.load_from_dict(config)
ga = client.get_service("GoogleAdsService")

IDS = ["2160309906", "4365289843", "8975752842", "9595521947"]
QUERY = (
    "SELECT customer.id, customer.descriptive_name, customer.manager, "
    "customer.currency_code, customer.time_zone, customer.status FROM customer LIMIT 1"
)

for cid in IDS:
    try:
        resp = ga.search(customer_id=cid, query=QUERY)
        for row in resp:
            c = row.customer
            tipo = "ADMINISTRADORA (MCC)" if c.manager else "conta de campanhas"
            print(f"{c.id} | '{c.descriptive_name}' | {tipo} | {c.currency_code}")
    except Exception as e:
        print(f"{cid} | ERRO: {type(e).__name__}: {str(e)[:160]}")
print("FIM")
