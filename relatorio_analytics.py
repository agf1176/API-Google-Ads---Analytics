# -*- coding: utf-8 -*-
"""Panorama do Google Analytics (GA4) por propriedade - ultimos 30 dias.

No mesmo estilo do panorama.py do Google Ads:
propriedade | usuarios | sessoes | conversoes | principal fonte de trafego.
"""
import ssl_fix  # noqa: F401  (precisa vir ANTES das libs Google)
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    DateRange,
    Dimension,
    Metric,
    OrderBy,
    RunReportRequest,
)
from ga_cliente import get_credentials
from listar_propriedades import listar_propriedades

PERIODO = DateRange(start_date="30daysAgo", end_date="today")


def _totais(client, prop, metric_names):
    """Roda run_report com as metricas dadas e devolve dict nome->valor (str)."""
    req = RunReportRequest(
        property=prop,
        date_ranges=[PERIODO],
        metrics=[Metric(name=m) for m in metric_names],
    )
    resp = client.run_report(req)
    vals = {m: "0" for m in metric_names}
    if resp.rows:
        for i, m in enumerate(metric_names):
            vals[m] = resp.rows[0].metric_values[i].value
    return vals


def _principal_fonte(client, prop):
    """Grupo de canais com mais sessoes nos ultimos 30 dias (ex.: Organic Search)."""
    req = RunReportRequest(
        property=prop,
        date_ranges=[PERIODO],
        dimensions=[Dimension(name="sessionDefaultChannelGroup")],
        metrics=[Metric(name="sessions")],
        order_bys=[
            OrderBy(
                desc=True,
                metric=OrderBy.MetricOrderBy(metric_name="sessions"),
            )
        ],
        limit=1,
    )
    resp = client.run_report(req)
    if resp.rows:
        return resp.rows[0].dimension_values[0].value
    return "-"


def _int(valor):
    try:
        return int(float(valor))
    except (TypeError, ValueError):
        return 0


def main():
    client = BetaAnalyticsDataClient(credentials=get_credentials())
    props = listar_propriedades()
    if not props:
        print("Nenhuma propriedade GA4 acessivel por esta conta.")
        return

    print(f"PANORAMA ANALYTICS 30 DIAS - {len(props)} propriedades\n")
    print(f"{'PROPRIEDADE':30} {'USUARIOS':>9} {'SESSOES':>9} {'CONV':>7}  FONTE")
    print("-" * 78)

    tot_u = tot_s = tot_c = 0
    for prop, nome in props:
        try:
            try:
                vals = _totais(client, prop, ["totalUsers", "sessions", "conversions"])
                conv = vals["conversions"]
            except Exception:
                # GA4 novo renomeou "conversions" para "keyEvents"
                vals = _totais(client, prop, ["totalUsers", "sessions", "keyEvents"])
                conv = vals["keyEvents"]
            fonte = _principal_fonte(client, prop)
        except Exception as e:
            print(f"{nome[:30]:30} (sem acesso/sem dados: {type(e).__name__})")
            continue

        u, s, c = _int(vals["totalUsers"]), _int(vals["sessions"]), _int(conv)
        tot_u += u
        tot_s += s
        tot_c += c
        print(f"{nome[:30]:30} {u:9d} {s:9d} {c:7d}  {fonte}")

    print("-" * 78)
    print(f"{'TOTAL':30} {tot_u:9d} {tot_s:9d} {tot_c:7d}")


if __name__ == "__main__":
    main()
