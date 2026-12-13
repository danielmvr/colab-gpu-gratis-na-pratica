"""Classificação de chamados por similaridade com exemplos de referência."""
import argparse
import csv
import json
import os
import platform
import statistics
import time
from pathlib import Path

import torch
from torch.nn.functional import normalize
from transformers import AutoModel, AutoTokenizer

MODELO = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
REVISAO = "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"
FILAS = ("manutenção", "escala", "atendimento", "financeiro")
LIMIAR = 0.07


def ler_csv(caminho):
    with Path(caminho).open(encoding="utf-8-sig", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def salvar_csv(caminho, linhas, colunas):
    with Path(caminho).open("w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, colunas)
        escritor.writeheader()
        escritor.writerows(linhas)


def mostrar_hardware():
    cpu = platform.processor()
    if Path("/proc/cpuinfo").exists():
        for linha in Path("/proc/cpuinfo").read_text().splitlines():
            if linha.startswith("model name"):
                cpu = linha.split(":", 1)[1].strip()
                break
    return {
        "cpu": cpu or platform.machine(),
        "threads_torch": torch.get_num_threads(),
        "gpu": torch.cuda.get_device_name() if torch.cuda.is_available() else None,
        "torch": torch.__version__,
    }


def preparar_modelo():
    inicio = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(MODELO, revision=REVISAO)
    modelo = AutoModel.from_pretrained(MODELO, revision=REVISAO, use_safetensors=True)
    modelo.eval()
    return tokenizer, modelo, time.perf_counter() - inicio


@torch.inference_mode()
def vetores(tokenizer, modelo, textos, lote, dispositivo):
    saidas = []
    for inicio in range(0, len(textos), lote):
        tokens = tokenizer(
            textos[inicio:inicio + lote],
            padding=True, truncation=True, max_length=128, return_tensors="pt",
        ).to(dispositivo)
        ocultos = modelo(**tokens).last_hidden_state
        mascara = tokens.attention_mask.unsqueeze(-1)
        media = (ocultos * mascara).sum(dim=1) / mascara.sum(dim=1).clamp(min=1)
        saidas.append(normalize(media).cpu())
    return torch.cat(saidas)


def sugerir(vetores_ref, rotulos_ref, vetores_alvo, limiar=LIMIAR):
    centroides = normalize(torch.stack([
        vetores_ref[[i for i, rotulo in enumerate(rotulos_ref) if rotulo == fila]].mean(dim=0)
        for fila in FILAS
    ]))
    scores, indices = (vetores_alvo @ centroides.T).topk(2, dim=1)
    for pontos, ordem in zip(scores.tolist(), indices.tolist()):
        margem = pontos[0] - pontos[1]
        yield {
            "fila_sugerida": FILAS[ordem[0]],
            "segunda_fila": FILAS[ordem[1]],
            "similaridade": round(pontos[0], 5),
            "margem": round(margem, 5),
            "revisao_humana": "sim" if margem < limiar else "não",
        }


def classificar(referencias, avaliacao, tokenizer, modelo, dispositivo, lote):
    if {x["fila_rotulada"] for x in referencias} != set(FILAS):
        raise ValueError("O CSV de referência precisa cobrir as quatro filas.")
    if not avaliacao or not all(x["fila_rotulada"] in FILAS for x in avaliacao):
        raise ValueError("A avaliação precisa de chamados com rótulos das quatro filas.")
    if {x["texto"] for x in referencias} & {x["texto"] for x in avaliacao}:
        raise ValueError("A avaliação contém texto dos exemplos de referência.")
    ref = vetores(tokenizer, modelo, [x["texto"] for x in referencias], lote, dispositivo)
    alvos = vetores(tokenizer, modelo, [x["texto"] for x in avaliacao], lote, dispositivo)
    rotulos = [x["fila_rotulada"] for x in referencias]
    return [
        {**linha, **palpite, "acertou": "sim" if linha["fila_rotulada"] == palpite["fila_sugerida"] else "não"}
        for linha, palpite in zip(avaliacao, sugerir(ref, rotulos, alvos))
    ]


def estatisticas(linhas):
    n = len(linhas)
    acertos = sum(x["acertou"] == "sim" for x in linhas)
    revisoes = sum(x["revisao_humana"] == "sim" for x in linhas)
    resumo = []
    for fila in FILAS:
        da_fila = [linha for linha in linhas if linha["fila_sugerida"] == fila]
        resumo.append({
            "fila": fila,
            "sugeridos": len(da_fila),
            "revisao_humana": sum(x["revisao_humana"] == "sim" for x in da_fila),
        })
    return resumo, {"exemplos": n, "acertos": acertos, "acerto": acertos / n, "revisoes": revisoes, "limiar_margem": LIMIAR}


def sincronizar(dispositivo):
    if dispositivo == "cuda":
        torch.cuda.synchronize()


def benchmark(tokenizer, modelo, textos, hardware, repeticoes=3, cpu_apenas=False):
    dispositivos = ["cpu"]
    if hardware["gpu"] and not cpu_apenas:
        dispositivos.append("cuda")
    linhas = []
    for dispositivo in dispositivos:
        modelo.to(dispositivo)
        for corpus, lote in ((textos, 8), (textos * 8, 32)):
            vetores(tokenizer, modelo, corpus[:lote], lote, dispositivo)
            amostras = []
            for _ in range(repeticoes):
                sincronizar(dispositivo)
                inicio = time.perf_counter()
                vetores(tokenizer, modelo, corpus, lote, dispositivo)
                sincronizar(dispositivo)
                amostras.append(time.perf_counter() - inicio)
            linhas.append({
                "dispositivo": dispositivo,
                "hardware": hardware["gpu"] if dispositivo == "cuda" else hardware["cpu"],
                "exemplos": len(corpus),
                "lote": lote,
                "repeticoes": repeticoes,
                "mediana_s": round(statistics.median(amostras), 5),
                "amostras_s": " | ".join(f"{s:.5f}" for s in amostras),
            })
    return linhas


def executar(dados, saida, dispositivo="auto", comparar=False):
    saida = Path(saida)
    dados = Path(dados)
    saida.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    hardware = mostrar_hardware()
    if dispositivo == "cuda" and not hardware["gpu"]:
        raise RuntimeError("CUDA não está disponível. Use --dispositivo cpu.")
    escolhido = ("cuda" if hardware["gpu"] else "cpu") if dispositivo == "auto" else dispositivo
    print(json.dumps({**hardware, "dispositivo_escolhido": escolhido}, ensure_ascii=False), flush=True)
    referencias = ler_csv(dados / "referencias.csv")
    avaliacao = ler_csv(dados / "avaliacao.csv")
    tokenizer, modelo, preparo_s = preparar_modelo()
    print(f"Download e carregamento: {preparo_s:.2f} s", flush=True)
    modelo.to(escolhido)
    linhas = classificar(referencias, avaliacao, tokenizer, modelo, escolhido, lote=8)
    resumo, metricas = estatisticas(linhas)
    salvar_csv(saida / "chamados_classificados.csv", linhas, list(linhas[0]))
    salvar_csv(saida / "resumo_por_fila.csv", resumo, list(resumo[0]))
    metricas.update({"hardware": hardware, "dispositivo": escolhido, "preparo_s": round(preparo_s, 5), "modelo": MODELO, "revisao_modelo": REVISAO})
    (saida / "metricas.json").write_text(json.dumps(metricas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{metricas['acertos']}/{metricas['exemplos']} acertos no conjunto fictício. {metricas['revisoes']} chamados para revisão.", flush=True)
    for linha in [x for x in linhas if x["acertou"] == "não"][:3]:
        print(f"Erro {linha['id']}: {linha['fila_rotulada']} → {linha['fila_sugerida']}", flush=True)
    if comparar:
        tabela = benchmark(tokenizer, modelo, [x["texto"] for x in avaliacao], hardware, cpu_apenas=dispositivo == "cpu")
        salvar_csv(saida / "benchmark.csv", tabela, list(tabela[0]))
        for linha in tabela:
            print(f"{linha['dispositivo']}: {linha['exemplos']} textos, lote {linha['lote']}, mediana {linha['mediana_s']:.5f} s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, default=Path("dados"))
    parser.add_argument("--saida", type=Path, default=Path("resultados"))
    parser.add_argument("--dispositivo", choices=("auto", "cpu", "cuda"), default="auto")
    parser.add_argument("--comparar", action="store_true")
    args = parser.parse_args()
    executar(args.dados, args.saida, args.dispositivo, args.comparar)
