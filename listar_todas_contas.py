# -*- coding: utf-8 -*-
"""Lista TODAS as contas sob a administradora (MCC), incluindo aninhadas."""
from cliente import get_client, MCC_ID

QUERY = """
SELECT
  customer_client.id,
  customer_client.descriptive_name,
  customer_client.manager,
  customer_client.level,
  customer_client.currency_code,
  customer_client.status
FROM customer_client
ORDER BY customer_client.level, customer_client.descriptive_name
"""


def main():
    client = get_client()
    ga = client.get_service("GoogleAdsService")
    n = 0
    print("TODAS AS CONTAS SOB A MCC:")
    for row in ga.search(customer_id=MCC_ID, query=QUERY):
        c = row.customer_client
        tipo = "MCC" if c.manager else "campanhas"
        indent = "  " * int(c.level)
        print(
            f"{indent}- {c.id} | '{c.descriptive_name}' | {tipo} | "
            f"{c.currency_code} | {c.status.name} | nivel {c.level}"
        )
        if not c.manager:
            n += 1
    print(f"FIM (contas de campanha: {n})")


if __name__ == "__main__":
    main()
