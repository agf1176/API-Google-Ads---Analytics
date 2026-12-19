# -*- coding: utf-8 -*-
"""Painel limpo do Google Analytics (GA4) - ultimos 30 dias.

So com as propriedades escolhidas em painel_config.py:
cliente | usuarios | sessoes | conversoes | principal fonte de trafego.
"""
import ssl_fix  # noqa: F401  (precisa vir ANTES das libs Google)
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from ga_cliente import get_credentials
from relatorio_analytics import _totais, _principal_fonte, _int
from painel_config import PROPRIEDADES


def main():
    client = BetaAnalyticsDataClient(credentials=get_credentials())

    print(f"PAINEL ANALYTICS - ultimos 30 dias - {len(PROPRIEDADES)} clientes\n")
    print(f"{'CLIENTE':28} {'USUARIOS':>9} {'SESSOES':>9} {'CONV':>6}  PRINCIPAL FONTE")
    print("-" * 80)

    tu = ts = tc = 0
    for label, prop in PROPRIEDADES:
        try:
            try:
                vals = _totais(client, prop, ["totalUsers", "sessions", "conversions"])
                conv = vals["conversions"]
            except Exception:
                vals = _totais(client, prop, ["totalUsers", "sessions", "keyEvents"])
                conv = vals["keyEvents"]
            fonte = _principal_fonte(client, prop)
        except Exception as e:
            print(f"{label[:28]:28} (sem dados: {type(e).__name__})")
            continue

        u, s, c = _int(vals["totalUsers"]), _int(vals["sessions"]), _int(conv)
        tu += u
        ts += s
        tc += c
        print(f"{label[:28]:28} {u:9d} {s:9d} {c:6d}  {fonte}")

    print("-" * 80)
    print(f"{'TOTAL':28} {tu:9d} {ts:9d} {tc:6d}")


if __name__ == "__main__":
    main()
