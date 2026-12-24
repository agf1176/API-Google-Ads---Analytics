# -*- coding: utf-8 -*-
"""Gera o Refresh Token do Google Ads abrindo o navegador para autorizacao."""
import ssl_fix  # faz o Python confiar nos certificados do Windows (antivirus/proxy)
import os
from google_auth_oauthlib.flow import InstalledAppFlow

BASE = os.path.dirname(os.path.abspath(__file__))
CLIENT_SECRET = os.path.join(BASE, "client_secret.json")
SCOPES = [
    "https://www.googleapis.com/auth/adwords",
    "https://www.googleapis.com/auth/analytics.readonly",
    # Necessario SO para liberar o acesso da Conta de Servico nas contas do GA4.
    "https://www.googleapis.com/auth/analytics.manage.users",
]


def main():
    flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET, SCOPES)
    creds = flow.run_local_server(
        port=0,
        access_type="offline",
        prompt="consent",
        authorization_prompt_message=(
            "Abrindo o navegador para autorizar o acesso ao Google Ads..."
        ),
        success_message=(
            "Autorizacao concluida! Pode fechar esta aba e voltar ao Claude."
        ),
        open_browser=True,
    )
    out = os.path.join(BASE, "refresh_token.txt")
    with open(out, "w", encoding="utf-8") as f:
        f.write(creds.refresh_token or "")
    print("OK_REFRESH_TOKEN_SALVO")
    print("Arquivo:", out)


if __name__ == "__main__":
    main()
