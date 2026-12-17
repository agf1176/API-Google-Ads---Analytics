# -*- coding: utf-8 -*-
"""Panorama da agencia: uma linha por conta ativa (ultimos 30 dias)."""
from cliente import get_client, listar_contas_ativas

QUERY = (
    "SELECT metrics.impressions, metrics.clicks, metrics.cost_micros, "
    "metrics.conversions FROM customer WHERE segments.date DURING LAST_30_DAYS"
)


def main():
    client = get_client()
    ga = client.get_service("GoogleAdsService")
    contas = listar_contas_ativas(client)

    linhas = []
    g_cost = g_clk = g_impr = g_conv = 0.0
    for cid, nome in contas:
        impr = clk = cost = conv = 0.0
        for row in ga.search(customer_id=cid, query=QUERY):
            m = row.metrics
            impr += m.impressions
            clk += m.clicks
            cost += m.cost_micros / 1_000_000
            conv += m.conversions
        g_impr += impr
        g_clk += clk
        g_cost += cost
        g_conv += conv
        linhas.append((cost, nome, impr, clk, conv))

    linhas.sort(reverse=True)
    print(f"\nPANORAMA 30 DIAS - {len(contas)} contas ativas\n")
    print(f"{'CONTA':<30}{'CUSTO R$':>13}{'CLIQUES':>9}{'IMPR':>9}{'CONV':>7}")
    print("-" * 68)
    for cost, nome, impr, clk, conv in linhas:
        print(f"{nome[:29]:<30}{cost:>13,.2f}{int(clk):>9}{int(impr):>9}{conv:>7.1f}")
    print("-" * 68)
    print(f"{'TOTAL':<30}{g_cost:>13,.2f}{int(g_clk):>9}{int(g_impr):>9}{g_conv:>7.1f}")


if __name__ == "__main__":
    main()
