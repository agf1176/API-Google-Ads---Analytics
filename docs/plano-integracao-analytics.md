# Plano de Implementação — Integração Google Analytics (GA4)

> **Para quem vai executar:** implementar tarefa por tarefa, na ordem. Cada
> tarefa termina com algo que dá pra rodar e conferir. Marque os passos com
> `- [ ]`.

**Objetivo:** Ler dados do Google Analytics (GA4) das contas da agência, no
mesmo projeto e no mesmo estilo da integração já existente do Google Ads.

**Arquitetura:** Scripts Python simples (sem framework de testes, como o resto
do projeto). Autenticação por OAuth reaproveitando a MESMA conta Google do Ads
(`maestrodoadword@gmail.com`), com a permissão de Analytics adicionada, gerando
um único refresh token que serve para Ads **e** Analytics. Leitura via GA4 Data
API; descoberta de propriedades via GA4 Admin API.

**Stack:** Python 3.12; `google-analytics-data`, `google-analytics-admin`,
`google-auth-oauthlib` (já presente); reutiliza `ssl_fix.py`, `client_secret.json`,
`refresh_token.txt`.

**Spec/Desenho:** este documento (seção "Contexto" abaixo) — desenho aprovado
pelo André na conversa de 2026-12-17.

## Contexto (desenho aprovado)

- O mesmo login do Ads tem acesso ao Analytics → sem conta de serviço; reusa OAuth.
- O token atual só tem escopo de Ads (`adwords`); será regenerado com
  `adwords` **+** `analytics.readonly`.
- Resolver a expiração de 7 dias: deixar a tela de consentimento do app do
  Google Cloud em **"Em produção"** (vale para Ads e Analytics).
- Relatório padrão por cliente (propriedade), últimos 30 dias:
  Usuários · Sessões · Conversões · Principal fonte de tráfego.

## Restrições globais

- Nomes de arquivos: minúsculo, com hífen, sem acento.
- NUNCA versionar segredos: `client_secret.json`, `refresh_token.txt`, `*.pem`
  já estão no `.gitignore`. Conferir antes de qualquer commit.
- Reusar o padrão dos scripts atuais (ex.: `panorama.py`): `import ssl_fix`
  ANTES das libs Google; caminhos relativos à pasta do script (`BASE`).
- Não imprimir valores de segredo em tela nem em log.

## Pontos de atenção (o que mais pode dar problema)

- **Reautorização OAuth no navegador** pode esbarrar na passkey (já aconteceu no
  desktop). Pode ser feita no notebook, onde já funcionou; o token sincroniza
  pela pasta do OneDrive. → Tarefa 2.
- **Propriedade GA4 sem dados / sem permissão de leitura** para essa conta →
  o relatório deve pular a propriedade com aviso, não quebrar. → Tarefa 4.
- **Conta sem nenhuma propriedade GA4 acessível** → mensagem clara, sem erro
  feio. → Tarefa 3.
- **Nome de métrica de "conversão" no GA4** varia (`conversions` x `keyEvents`
  nas versões novas) → a Tarefa 4 confirma qual responde e usa esse.

---

## Tarefa 1: Bibliotecas do GA4

**Arquivos:**
- Modificar: `requirements.txt`

**Produz:** ambiente com `google-analytics-data` e `google-analytics-admin`
instalados (as classes `BetaAnalyticsDataClient` e `AnalyticsAdminServiceClient`
passam a importar).

- [ ] **Passo 1:** Acrescentar ao `requirements.txt`:
  `google-analytics-data` e `google-analytics-admin`.
- [ ] **Passo 2:** Instalar: `py -m pip install -r requirements.txt`.
- [ ] **Passo 3 (verificar):** `py -c "import google.analytics.data_v1beta, google.analytics.admin_v1beta; print('OK')"` → imprime `OK`.
- [ ] **Passo 4:** Commit (`requirements.txt`).

## Tarefa 2: Nova autorização (Ads + Analytics) e fim da expiração

**Arquivos:**
- Modificar: `generate_refresh_token.py` (incluir o escopo de Analytics)

**Produz:** `refresh_token.txt` novo, válido para Ads e Analytics; app do Cloud
em "Em produção".

- [ ] **Passo 1:** Em `generate_refresh_token.py`, trocar `SCOPES` para incluir
  os dois: `https://www.googleapis.com/auth/adwords` e
  `https://www.googleapis.com/auth/analytics.readonly`.
- [ ] **Passo 2 (Cloud Console — André, com orientação):** no projeto
  `festive-canto-517823-t9`, em "APIs e serviços": habilitar **Google Analytics
  Data API** e **Google Analytics Admin API**; adicionar os dois escopos na tela
  de consentimento; mudar o status da tela de **"Teste"** para **"Em produção"**.
- [ ] **Passo 3 (André, com orientação):** rodar `py generate_refresh_token.py`
  e autorizar no navegador com `maestrodoadword@gmail.com`.
- [ ] **Passo 4 (verificar):** `py panorama.py` ainda lista as 12 contas do Ads
  (prova que o token novo não quebrou o Ads).
- [ ] **Passo 5:** Confirmar que `git check-ignore refresh_token.txt` segue
  ignorando; commit só de `generate_refresh_token.py`.

## Tarefa 3: Listar as propriedades GA4

**Arquivos:**
- Criar: `listar_propriedades.py`

**Consome:** `client_secret.json` + `refresh_token.txt` (OAuth).
**Produz:** função `listar_propriedades() -> list[(property_id, nome)]`, e, ao
rodar o script, imprime a lista.

- [ ] **Passo 1:** `import ssl_fix` antes das libs Google.
- [ ] **Passo 2:** Montar credenciais OAuth a partir de `client_secret.json` +
  `refresh_token.txt` (mesmo padrão de leitura do `cliente.py`), com o escopo
  `analytics.readonly`.
- [ ] **Passo 3:** Usar `AnalyticsAdminServiceClient`:
  `list_account_summaries()` → percorrer `property_summaries` de cada conta,
  coletando `property` (ex.: `properties/123456789`) e `display_name`.
- [ ] **Passo 4 (verificar):** `py listar_propriedades.py` imprime as
  propriedades (ID + nome). Se vier vazio, imprime aviso claro ("nenhuma
  propriedade GA4 acessível por esta conta").

## Tarefa 4: Relatório panorama do Analytics

**Arquivos:**
- Criar: `relatorio_analytics.py`

**Consome:** `listar_propriedades()` da Tarefa 3; credenciais OAuth.
**Produz:** ao rodar, uma tabela por propriedade (30 dias):
nome · usuários · sessões · conversões · principal fonte.

- [ ] **Passo 1:** `import ssl_fix` antes das libs; reusar o mesmo monte de
  credenciais da Tarefa 3.
- [ ] **Passo 2:** Para cada propriedade de `listar_propriedades()`, chamar
  `BetaAnalyticsDataClient.run_report` com `date_ranges` = últimos 30 dias,
  `metrics` = `totalUsers`, `sessions`, `conversions`; uma segunda chamada com
  `dimensions=[sessionDefaultChannelGroup]` (ou `sessionSource`) ordenada por
  sessões para pegar a **principal fonte**.
- [ ] **Passo 3:** Se `conversions` não existir na propriedade, cair para
  `keyEvents`; se a propriedade recusar leitura, pular com aviso e seguir.
- [ ] **Passo 4:** Imprimir tabela alinhada + linha de TOTAL, no estilo do
  `panorama.py`.
- [ ] **Passo 5 (verificar):** `py relatorio_analytics.py` imprime os números
  reais das propriedades.
- [ ] **Passo 6:** Commit (`listar_propriedades.py`, `relatorio_analytics.py`).

## Tarefa 5: Documentar e subir

**Arquivos:**
- Modificar: `LEIA-ME_DESKTOP.txt`

- [ ] **Passo 1:** No `LEIA-ME`, acrescentar como rodar
  `listar_propriedades.py` e `relatorio_analytics.py`, e anotar que o token
  agora cobre Ads + Analytics (e que, em "produção", não expira mais).
- [ ] **Passo 2 (verificar segredos):** `git status` + conferir que nenhum
  segredo entra no commit.
- [ ] **Passo 3:** Commit e `git push`.
