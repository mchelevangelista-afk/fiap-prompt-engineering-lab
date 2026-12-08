"""Avalia a busca da base de conhecimento (Lab 2 · Parte 1).

Roda kb.buscar() em cada pergunta de perguntas_teste.json e mostra:
  - por pergunta: a posição do doc esperado no top-k e o score;
  - no fim: Hit@k, MRR e a distribuição dos scores, para ajudar a escolher o KB_LIMIAR.

Uso:
    python avaliar_busca.py
    python avaliar_busca.py -k 5 --arquivo perguntas_teste.json
"""

import argparse
import json
import statistics
import sys
from pathlib import Path

import config
import kb

BASE_DIR = Path(__file__).resolve().parent


def carregar_perguntas(caminho: Path) -> list[dict]:
    with open(caminho, encoding="utf-8") as f:
        todas = json.load(f)
    validas = [p for p in todas if p.get("pergunta", "").strip() and p.get("doc_esperado", "").strip()]
    if len(validas) < len(todas):
        print(f"Aviso: {len(todas) - len(validas)} pergunta(s) sem preencher em {caminho.name} foram ignoradas.\n")
    return validas


def resumo(nome: str, valores: list[float]) -> str:
    if not valores:
        return f"  {nome:<28} (nenhum)"
    return (
        f"  {nome:<28} n={len(valores):<3} min={min(valores):.3f}  "
        f"mediana={statistics.median(valores):.3f}  max={max(valores):.3f}"
    )


def histograma(valores: list[float], passo: float = 0.025) -> None:
    if not valores:
        return
    inicio = int(min(valores) / passo) * passo
    faixa = inicio
    while faixa <= max(valores):
        qtd = sum(1 for v in valores if faixa <= v < faixa + passo)
        print(f"  {faixa:.3f}-{faixa + passo:.3f} | {'#' * qtd}")
        faixa += passo


def main() -> int:
    parser = argparse.ArgumentParser(description="Hit@k e MRR da busca na base de conhecimento")
    parser.add_argument("-k", type=int, default=3)
    parser.add_argument("--arquivo", type=Path, default=BASE_DIR / "perguntas_teste.json")
    args = parser.parse_args()

    perguntas = carregar_perguntas(args.arquivo)
    if not perguntas:
        print("Nenhuma pergunta preenchida. Complete perguntas_teste.json antes de avaliar.")
        return 1

    acertos = 0
    soma_rr = 0.0
    scores_certos: list[float] = []  # score do doc esperado quando ele aparece no top-k
    scores_errados: list[float] = []  # score do top-1 quando ele NÃO é o doc esperado
    scores_top1: list[float] = []

    print(f"Modelo: {config.EMBEDDING_MODEL}  ·  k={args.k}  ·  limiar atual={config.KB_LIMIAR:.2f}\n")
    for i, p in enumerate(perguntas, start=1):
        try:
            resultados = kb.buscar(p["pergunta"], k=args.k)
        except NotImplementedError as erro:
            print(f"Ainda não implementado. {erro}")
            return 1
        except FileNotFoundError as erro:
            print(f"Índice não encontrado ({erro}). Rode antes: python kb.py indexar")
            return 1

        posicao = next((n for n, r in enumerate(resultados, start=1) if r["doc"] == p["doc_esperado"]), None)
        if resultados:
            scores_top1.append(resultados[0]["score"])
            if resultados[0]["doc"] != p["doc_esperado"]:
                scores_errados.append(resultados[0]["score"])

        print(f"{i:>2}. {p['pergunta']}")
        print(f"    esperado: {p['doc_esperado']} · {p.get('secao_esperada') or '?'}")
        if posicao:
            r = resultados[posicao - 1]
            secao_ok = "seção ok" if r["secao"] == p.get("secao_esperada") else f"seção encontrada: {r['secao']}"
            print(f"    posição {posicao}  ·  score {r['score']:.3f}  ·  {secao_ok}")
            acertos += 1
            soma_rr += 1 / posicao
            scores_certos.append(r["score"])
        else:
            obtidos = ", ".join(f"{r['doc']} · {r['secao']} ({r['score']:.3f})" for r in resultados)
            print(f"    NÃO está no top-{args.k}. Veio: {obtidos or 'nada'}")
        print()

    n = len(perguntas)
    print("=" * 64)
    print(f"Hit@{args.k}: {acertos}/{n} = {acertos / n:.2f}")
    print(f"MRR:    {soma_rr / n:.3f}")
    print("\nDistribuição dos scores:")
    print(resumo("doc esperado (acertos)", scores_certos))
    print(resumo("top-1 errado", scores_errados))
    print(resumo("top-1 (todas)", scores_top1))
    print("\nHistograma do top-1:")
    histograma(scores_top1)
    print(
        "\nPara escolher o KB_LIMIAR: procure um valor abaixo da maioria dos acertos e acima dos erros."
        "\nPerguntas fora do escopo (ex.: criptomoeda) devem ficar abaixo do limiar."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
