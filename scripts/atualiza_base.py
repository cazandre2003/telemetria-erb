#!/usr/bin/env python3
"""Copia a base pública de ERBs (Anatel via Voxter) para este repositório, no formato que o
TelemetrIA lê direto (base.json + versao.json). Roda sozinho pelo GitHub Actions."""
import json, os, sys, time, urllib.request
from datetime import datetime, timezone

ORIGEM = "https://voxter.com.br/ferramentas/antenas/dados/"
UFS = "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split()
SH = {"VIVO": 0, "CLARO": 4, "TIM": 8}
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"


def mk(s):
    return (1 if "2G" in s else 0) | (2 if "3G" in s else 0) | (4 if "4G" in s else 0) | (8 if "5G" in s else 0)


def get(p, tent=4):
    err = None
    for n in range(tent):
        try:
            req = urllib.request.Request(ORIGEM + p, headers={"User-Agent": UA, "Accept": "application/json", "Referer": "https://voxter.com.br/ferramentas/antenas/", "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            err = e
            print(f"  tentativa {n+1} falhou em {p}: {e}", flush=True)
            time.sleep(5 * (n + 1))
    raise SystemExit(f"ERRO ao baixar {p}: {err}")


def main():
    forcar = "--forcar" in sys.argv
    meta = get("metadados.json")
    pub = meta.get("publicadoEmAnatel")
    if not pub:
        raise SystemExit("ERRO: metadados sem publicadoEmAnatel")
    atual = None
    if os.path.exists("versao.json"):
        atual = json.load(open("versao.json", encoding="utf-8")).get("publicadoAnatel")
    print(f"Publicação no Voxter: {pub} · cópia no repositório: {atual}")
    agora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if atual and atual >= pub and not forcar:
        v = json.load(open("versao.json", encoding="utf-8")); v["verificadoEm"] = agora
        json.dump(v, open("versao.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Base já é a mais atual.")
        return
    sites, cidades, n = {}, {}, 0
    for i, uf in enumerate(UFS, 1):
        j = get(f"uf/{uf}.json")
        a = []
        for p in j.get("pontos", []):
            pk = 0
            for o, t in (p.get("op") or {}).items():
                if o in SH:
                    m = mk(t)
                    if m:
                        pk |= m << SH[o]
            if pk:
                a += [round(p["la"] * 1e5), round(p["lo"] * 1e5), pk]
                n += 1
        sites[uf] = a
        c = get(f"cidades/{uf}.json")
        cidades[uf] = [[x["c"], x["n"], round(x["lat"] * 1e4) / 1e4, round(x["lng"] * 1e4) / 1e4] for x in c]
        print(f"  {i:2d}/27 {uf}: {len(a)//3} sites", flush=True)
    if n < 50000:
        raise SystemExit(f"ERRO: base incompleta ({n} sites); nada foi alterado")
    D = {"fonte": "Anatel via Voxter", "publicadoAnatel": pub, "extraidoEm": agora[:10], "sites": sites, "cidades": cidades}
    json.dump(D, open("base.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump({"publicadoAnatel": pub, "sites": n, "municipios": sum(len(v) for v in cidades.values()), "extraidoEm": agora, "verificadoEm": agora},
              open("versao.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Base atualizada: publicação {pub}, {n} sites.")


if __name__ == "__main__":
    main()
