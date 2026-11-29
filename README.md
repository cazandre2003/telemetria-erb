# telemetria-erb

Cópia automática da **base pública de ERBs** (licenciamento da Anatel, via Voxter) usada pela
**Cobertura móvel do TelemetrIA** · uma ferramenta Telecall.

- `versao.json`: data da publicação Anatel, total de sites e quando foi conferida.
- `base.json`: a base no formato que o TelemetrIA lê.
- A rotina `.github/workflows/atualiza.yml` confere o Voxter duas vezes por dia e só grava quando há publicação nova.

Os usuários do TelemetrIA não precisam fazer nada: ao abrir a Cobertura móvel, a ferramenta compara a base em uso com `versao.json` e se atualiza sozinha.
Para forçar agora: aba **Actions › Atualiza base de ERBs › Run workflow**.


## Base de TACs (modelo do aparelho pelo IMEI)

`scripts/atualiza_tac.py` baixa `tac_full.csv` de [MoazEb/tac-database](https://github.com/MoazEb/tac-database) (licença MIT) toda segunda-feira e publica:

- `tac.gz`: base compacta lida pelo TelemetrIA (modelos, linha em branco, depois `deltaTAC,índice` em hexadecimal);
- `tac-versao.json`: versão, contagens e data.

Só gera um arquivo novo quando o CSV de origem muda. A ferramenta baixa a base na primeira vez que precisa identificar um aparelho e guarda uma cópia local.
