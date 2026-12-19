# -*- coding: utf-8 -*-
"""Lista as propriedades GA4 agrupadas por CONTA (Conta | Propriedade)."""
import ssl_fix  # noqa: F401  (precisa vir ANTES das libs Google)
from google.analytics.admin_v1beta import AnalyticsAdminServiceClient
from ga_cliente import get_credentials


def main():
    client = AnalyticsAdminServiceClient(credentials=get_credentials())
    linhas = []
    for acc in client.list_account_summaries():
        for p in acc.property_summaries:
            linhas.append((acc.display_name, p.display_name, p.property))
    linhas.sort(key=lambda x: (x[0].lower(), x[1].lower()))

    print(f"{'#':>3}  {'CONTA':32} | PROPRIEDADE")
    print("-" * 80)
    for i, (conta, prop, _pid) in enumerate(linhas, 1):
        print(f"{i:>3}  {conta[:31]:32} | {prop}")
    print(f"\nTotal: {len(linhas)} propriedades")


if __name__ == "__main__":
    main()
