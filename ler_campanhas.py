# -*- coding: utf-8 -*-
"""Resumo de campanhas (ultimos 30 dias).

Uso:
  python ler_campanhas.py            -> TODAS as contas ativas sob a MCC
  python ler_campanhas.py 8975752842 -> apenas uma conta (pelo ID)
"""
import sys
from cliente import get_client, listar_contas_ativas

QUERY = """
SELECT
  campaign.name,
  campaign.status,
  metrics.impressions,
  metrics.clicks,
  metrics.cost_micros,
  metrics.conversions
FROM campaign
WHERE segments.date DURING LAST_30_DAYS
ORDER BY metrics.cost_micros DESC
"""


def ler(client, cid, nome):
    ga = client.get_service("GoogleAdsService")
    print(f"\n===== {nome} ({cid}) - ultimos 30 dias =====")
    t_cost = t_clicks = t_impr = t_conv = 0.0
    tem = False
    for row in ga.search(customer_id=cid, query=QUERY):
        tem = True
        c, m = row.campaign, row.metrics
        custo = m.cost_micros / 1_000_000
        t_cost += custo
        t_clicks += m.clicks
        t_impr += m.impressions
        t_conv += m.conversions
        print(
            f"- {c.name} [{c.status.name}] | impr {m.impressions} | "
            f"cliques {m.clicks} | custo R$ {custo:,.2f} | conv {m.conversions:.1f}"
        )
    if not tem:
        print("  (sem campanhas com dados nos ultimos 30 dias)")
    else:
        print(
            f"  >> TOTAL: impr {int(t_impr)} | cliques {int(t_clicks)} | "
            f"custo R$ {t_cost:,.2f} | conv {t_conv:.1f}"
        )


def main():
    client = get_client()
    args = sys.argv[1:]
    if args:
        contas = [(cid, cid) for cid in args]
    else:
        contas = listar_contas_ativas(client)
        print(f"(Lendo {len(contas)} contas ativas)")
    for cid, nome in contas:
        ler(client, cid, nome)


if __name__ == "__main__":
    main()
