# -*- coding: utf-8 -*-
"""Lista as propriedades GA4 que a conta enxerga (igual ao listar_contas.py do Ads)."""
import ssl_fix  # noqa: F401  (precisa vir ANTES das libs Google)
from google.analytics.admin_v1beta import AnalyticsAdminServiceClient
from ga_cliente import get_credentials


def listar_propriedades():
    """Retorna [(property_id, nome), ...] das propriedades GA4 acessiveis.

    property_id vem no formato 'properties/123456789'.
    """
    client = AnalyticsAdminServiceClient(credentials=get_credentials())
    props = []
    for acc in client.list_account_summaries():
        for p in acc.property_summaries:
            props.append((p.property, p.display_name))
    props.sort(key=lambda x: x[1])
    return props


if __name__ == "__main__":
    propriedades = listar_propriedades()
    if not propriedades:
        print("Nenhuma propriedade GA4 acessivel por esta conta.")
    else:
        print(f"{len(propriedades)} propriedades GA4:\n")
        for pid, nome in propriedades:
            print(f"  {pid:28} {nome}")
