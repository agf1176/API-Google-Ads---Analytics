# -*- coding: utf-8 -*-
"""Libera o acesso (Leitor) da Conta de Servico no nivel da PROPRIEDADE.

Para contas onde voce NAO e administrador da CONTA, mas E administrador
das PROPRIEDADES. Complementa o grant_acesso_ga.py (que atua no nivel da conta).

Edite CONTAS_ALVO com os IDs das contas cujas propriedades voce quer liberar.
"""
import ssl_fix  # noqa: F401
import os
import json
from google.oauth2.credentials import Credentials
from google.analytics.admin_v1alpha import AnalyticsAdminServiceClient
from google.analytics.admin_v1alpha.types import AccessBinding

BASE = os.path.dirname(os.path.abspath(__file__))
SA_EMAIL = "relatorios-analytics@festive-canto-517823-t9.iam.gserviceaccount.com"
PAPEL = "predefinedRoles/viewer"

# Contas onde voce e admin das PROPRIEDADES (nao da conta):
CONTAS_ALVO = {
    "36211160",   # DM Quimica
    "170783562",  # Larissa Santos de Almeida
}

SCOPES = [
    "https://www.googleapis.com/auth/analytics.readonly",
    "https://www.googleapis.com/auth/analytics.manage.users",
]


def oauth_creds():
    with open(os.path.join(BASE, "client_secret.json"), encoding="utf-8") as f:
        info = json.load(f).get("installed")
    with open(os.path.join(BASE, "refresh_token.txt"), encoding="utf-8") as f:
        rt = f.read().strip()
    return Credentials(
        token=None, refresh_token=rt,
        client_id=info["client_id"], client_secret=info["client_secret"],
        token_uri="https://oauth2.googleapis.com/token", scopes=SCOPES,
    )


def main():
    client = AnalyticsAdminServiceClient(credentials=oauth_creds())

    alvos = []  # (property_resource, nome_prop, nome_conta)
    for s in client.list_account_summaries():
        conta_id = s.account.split("/")[-1]
        if conta_id in CONTAS_ALVO:
            for p in s.property_summaries:
                alvos.append((p.property, p.display_name, s.display_name))

    print(f"{len(alvos)} propriedades-alvo. Liberando para {SA_EMAIL} (Leitor)\n")

    ok = ja = erro = 0
    for prop, nome, conta in sorted(alvos, key=lambda x: x[1].lower()):
        try:
            client.create_access_binding(
                parent=prop,
                access_binding=AccessBinding(user=SA_EMAIL, roles=[PAPEL]),
            )
            print(f"  [OK]    {conta} / {nome}")
            ok += 1
        except Exception as e:
            msg = str(e)
            if "ALREADY_EXISTS" in msg or "already exists" in msg.lower():
                print(f"  [JA]    {conta} / {nome}")
                ja += 1
            else:
                print(f"  [ERRO]  {conta} / {nome}: {msg.splitlines()[0][:100]}")
                erro += 1

    print(f"\nResumo: {ok} liberadas, {ja} ja tinham, {erro} com erro.")


if __name__ == "__main__":
    main()
