"""Baixa a base de conhecimento da Quantum Commerce API para a pasta dataset/.

A API serve as políticas da Quantum em /api/v1/kb. Este script grava cada documento
como quantum_*.md em config.DATASET_DIR, no formato que o kb.py lê.

Uso:
    python baixar_kb.py
"""

import sys

import httpx

import config


def main() -> int:
    headers = {"X-Lab-Group": config.QUANTUM_LAB_GROUP}
    base = f"{config.QUANTUM_API_URL}/kb"
    try:
        with httpx.Client(headers=headers, timeout=15.0) as cliente:
            info = cliente.get(base)
            info.raise_for_status()
            documentos = cliente.get(f"{base}/documents")
            documentos.raise_for_status()

            config.DATASET_DIR.mkdir(parents=True, exist_ok=True)
            for d in documentos.json():
                resp = cliente.get(f"{base}/documents/{d['doc']}/markdown")
                resp.raise_for_status()
                (config.DATASET_DIR / d["doc"]).write_text(resp.text, encoding="utf-8")
                print(f"  {d['doc']:<22} versão {d['versao']:<4} {d['secoes']} seções")
    except httpx.HTTPError as erro:
        print(f"Não foi possível baixar a base de {base}: {erro}")
        return 1

    dados = info.json()
    print(f"\nBase {dados['versao']}: {dados['documentos']} documentos e {dados['chunks']} chunks em {config.DATASET_DIR}")
    print("Próximo passo: python kb.py indexar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
