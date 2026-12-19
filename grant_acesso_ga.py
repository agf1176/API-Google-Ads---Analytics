# -*- coding: utf-8 -*-
"""Libera o acesso (Leitor) da Conta de Servico em TODAS as contas do GA4.

Usa o SEU login (client_secret.json + refresh_token.txt) com a permissao
'analytics.manage.users'. Rode UMA vez; depois os relatorios usam a
Conta de Servico (service_account.json), que nunca expira.

Pre-requisito: rodar generate_refresh_token.py DEPOIS de adicionar o
escopo analytics.manage.users (ja adicionado).
"""
import ssl_fix  # noqa: F401  (precisa vir ANTES das libs Google)
import os
import json
from google.oauth2.credentials import Credentials
from google.analytics.admin_v1alpha import AnalyticsAdminServiceClient
from google.analytics.admin_v1alpha.types import AccessBinding

BASE = os.path.dirname(os.path.abspath(__file__))
SA_EMAIL = "relatorios-analytics@festive-canto-517823-t9.iam.gserviceaccount.com"
PAPEL = "predefinedRoles/viewer"  # Leitor (so leitura)
SCOPES = [
    "https://www.googleapis.com/auth/analytics.readonly",
    "https://www.googleapis.com/auth/analytics.manage.users",
]


def oauth_creds():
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


def main():
    client = AnalyticsAdminServiceClient(credentials=oauth_creds())

    contas = {}
    for s in client.list_account_summaries():
        contas[s.account] = s.display_name  # s.account = "accounts/123"

    print(f"{len(contas)} contas encontradas. Liberando acesso para:")
    print(f"  {SA_EMAIL}  (papel: Leitor)\n")

    ok = ja = erro = 0
    for acc, nome in sorted(contas.items(), key=lambda x: x[1].lower()):
        try:
            client.create_access_binding(
                parent=acc,
                access_binding=AccessBinding(user=SA_EMAIL, roles=[PAPEL]),
            )
            print(f"  [OK]    {nome}")
            ok += 1
        except Exception as e:
            msg = str(e)
            if "ALREADY_EXISTS" in msg or "already exists" in msg.lower():
                print(f"  [JA]    {nome} (ja tinha acesso)")
                ja += 1
            else:
                primeira = msg.splitlines()[0][:110]
                print(f"  [ERRO]  {nome}: {primeira}")
                erro += 1

    print(f"\nResumo: {ok} liberadas, {ja} ja existiam, {erro} com erro.")


if __name__ == "__main__":
    main()
