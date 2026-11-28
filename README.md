# telemetria-erb

Cópia automática da **base pública de ERBs** (licenciamento da Anatel, via Voxter) usada pela
**Cobertura móvel do TelemetrIA** · uma ferramenta Telecall.

- `versao.json`: data da publicação Anatel, total de sites e quando foi conferida.
- `base.json`: a base no formato que o TelemetrIA lê.
- A rotina `.github/workflows/atualiza.yml` confere o Voxter duas vezes por dia e só grava quando há publicação nova.

Os usuários do TelemetrIA não precisam fazer nada: ao abrir a Cobertura móvel, a ferramenta compara a base em uso com `versao.json` e se atualiza sozinha.
Para forçar agora: aba **Actions › Atualiza base de ERBs › Run workflow**.
