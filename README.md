# GPU grátis no Google Colab: o que dá pra fazer na prática?

Pegue um CSV fictício de chamados de uma empresa de ônibus, sugira a fila de cada chamado e separe os casos ambíguos para revisão. A demo funciona em CPU e usa CUDA quando há uma GPU disponível. O modelo roda no ambiente do notebook, sem treinamento e sem API paga de inferência.

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/danielmvr/colab-gpu-gratis-na-pratica/blob/main/colab_gpu_gratis.ipynb)

Se estiver usando o ZIP, extraia [o notebook](colab_gpu_gratis.ipynb) e escolha **Fazer upload de notebook** na [página inicial do Colab](https://colab.research.google.com/?hl=pt-BR). Você também pode usar esse caminho antes da publicação do GitHub.

## Comece aqui, inclusive no Windows

1. Abra o notebook no Chrome, Edge ou outro navegador e entre com sua conta Google. O processamento acontece no ambiente remoto do Colab.
2. Abra **Ambiente de execução → Alterar o tipo de ambiente de execução**. Em **Acelerador de hardware**, escolha uma GPU, se disponível. Se houver um aviso de cota, selecione **CPU** (ou **Nenhum**, conforme a interface) para usar CPU. A demo entrega os mesmos tipos de arquivo.
3. Conecte o ambiente e rode as células na ordem pelo botão ▶ de cada célula. A etapa de hardware mostra o que o PyTorch detectou. Se a opção de GPU estiver selecionada, confira se CUDA aparece na saída.
4. Instale as dependências no notebook, gere os CSVs e execute a classificação. No primeiro uso, espere o download do modelo. Examine a tabela de resultados, os erros e os casos encaminhados para revisão.
5. Rode a medição. Cada linha mostra o hardware, o número de textos, o tamanho do lote e a mediana dos tempos. Em CPU aparece apenas o tempo de CPU.
6. Na última célula, baixe os resultados. Se preferir, use a barra lateral **Arquivos**. Guarde uma cópia antes de encerrar o ambiente.

## O que a demo faz

As quatro filas são manutenção, escala, atendimento e financeiro. O gerador cria textos em português e mantém os exemplos de referência separados dos chamados de avaliação. O modelo multilíngue [paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) transforma cada texto em um vetor. O classificador compara esse vetor com a média normalizada dos vetores de referência de cada fila. Os nomes das filas identificam os grupos e ficam fora do texto enviado ao modelo.

O CSV guarda a melhor sugestão. Quando as duas melhores pontuações ficam próximas, o chamado é enviado para revisão humana. A margem entre as pontuações é um critério de triagem, sem interpretação de probabilidade. Filtre os encaminhamentos para ver os casos ambíguos e compare a sugestão com o rótulo para encontrar os erros.

| Arquivo em `resultados/` | O que contém |
| --- | --- |
| `chamados_classificados.csv` | Textos, rótulos de avaliação, sugestões e indicação de revisão |
| `resumo_por_fila.csv` | Contagens de sugestões e revisões por fila |
| `metricas.json` | Acertos e informações de avaliação |
| `benchmark.csv` | Hardware, volumes, lotes e tempos com a opção de comparação |

O acerto é a fração de sugestões que coincidem com os rótulos do conjunto fictício. Leia esse número junto dos erros e da proporção encaminhada para revisão. Um chamado pode misturar uma cobrança com uma reclamação sobre a viagem. O rótulo da demo representa uma decisão de roteamento para aquele caso.

## Resultado de uma execução

No Colab, o notebook iniciado do zero usou 24 referências e avaliou 32 chamados. O modelo acertou **25 de 32 (78,1%)**. A regra de margem marcou **9 chamados** para revisão, incluindo o CH-011, uma dúvida de embarque enviada para escala. [CSV de entrada](dados/avaliacao.csv) · [Sugestões e erros](exemplos/colab-t4/chamados_classificados.csv) · [Resumo por fila](exemplos/colab-t4/resumo_por_fila.csv)

Na sessão com GPU, o Colab exibia **0 unidades de computação**. A tabela compara a CPU e a GPU dentro desse mesmo ambiente. Cada mediana vem de três medições após aquecimento. Baixar e carregar o modelo levou 15,28 s e ficou fora da medição. [Benchmark da sessão](exemplos/colab-t4/benchmark.csv)

| Textos | Lote | CPU Intel Xeon, 2 threads | GPU Tesla T4 |
| ---: | ---: | ---: | ---: |
| 32 | 8 | 0,348 s | 0,037 s |
| 256 | 32 | 3,387 s | 0,109 s |

A carga de 256 textos repete a amostra para medir tempos. O acerto usa somente os 32 chamados rotulados. A GPU, os tempos e a cota dependem do ambiente alocado. [Registro dos testes](docs/EXECUCOES.md)

## Como ler a comparação

A preparação do modelo fica fora do tempo de inferência. Cada dispositivo aquece o modelo antes da medição, que é repetida. Com CUDA, a comparação usa os mesmos textos, modelo e lote em CPU e GPU e sincroniza a GPU ao medir. Compare as medianas na mesma combinação de volume e lote. Uma carga maior ajuda a observar o efeito do lote. A gravação dos CSVs, das métricas e do ZIP fica fora do cronômetro.

## Execute no seu computador

Use Python 3.10 a 3.13. No PowerShell, entre na pasta do projeto e crie um ambiente virtual. O teste local usou Python 3.13.9.

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python gerar_dados.py
.\.venv\Scripts\python -m unittest discover -s tests
.\.venv\Scripts\python classificar.py --dispositivo cpu --comparar
```

No macOS ou Linux, crie o ambiente com `python3 -m venv .venv` e use `.venv/bin/python` nos demais comandos. O primeiro uso baixa o modelo aberto.

## Testado, documentado e não confirmado

| Fluxo | Status | Evidência |
| --- | --- | --- |
| Notebook no navegador do Windows, com CUDA e saldo zero | Testado no Colab | A sessão alocou uma T4 em 13/12/2026 e concluiu o notebook. |
| Notebook em ambiente Colab sem GPU | Testado no Colab | O ambiente reportou CUDA indisponível e gerou as saídas em CPU. |
| Instalação limpa, testes rápidos e demo em CPU no Windows | Testado localmente | Dois testes passaram e a classificação gerou todos os arquivos. |
| CLI oficial no Linux e macOS | Documentado | Python ≥ 3.12, instalação por `uv` ou `pip` e autenticação com conta Google. |
| Criar e executar com a CLI em CPU ou GPU sem saldo | Não confirmado | O repositório oficial documenta o fluxo via kernel. |
| CLI no Windows nativo e WSL | Documentado no Windows nativo, WSL não testado | A CLI lista Linux e macOS. No Windows, use o navegador. |
| SSH em ambiente gerenciado gratuito sem saldo | Documentado | A FAQ restringe esse fluxo específico. |
| Planos e Compute Units | Documentado | A página brasileira do Colab, com login, apresenta Pro, Pro+ e compra avulsa. O Google One lista as unidades incluídas nos planos de IA. |

## Se algo der errado

| Sintoma | O que fazer |
| --- | --- |
| O botão leva a um repositório indisponível | Envie o `.ipynb` extraído do ZIP pela página inicial do Colab. |
| A GPU sumiu ou a conexão recusou o acelerador | Em **Tipo de ambiente de execução**, selecione **CPU** (ou **Nenhum**, conforme a interface), reconecte e rode as células em CPU. |
| `torch.cuda.is_available()` retornou `False` | Use a opção automática do notebook ou `--dispositivo cpu` no terminal. |
| O ambiente reiniciou ou os arquivos sumiram | Conecte novamente e rode as células desde o começo. Baixe os arquivos antes de desconectar. |
| Falhou ao baixar as dependências ou o modelo | Confira a conexão e rode novamente a célula que falhou. A primeira execução instala dependências e baixa os pesos do Hugging Face. |
| O CSV ficou todo em uma coluna no Excel | Use **Dados → De Texto/CSV**, selecione UTF-8 e informe a vírgula como delimitador. |

## Apêndice sobre CLI e planos

A CLI oficial `google-colab-cli`, executada pelo comando `colab`, cria runtimes e executa código via kernel. O SSH é um fluxo separado. Para detalhes de plataforma, autenticação, comandos e planos no Brasil, consulte [as fontes e o registro de verificação](docs/FONTES.md).

O Google oferece notebooks gratuitos com recursos sujeitos a disponibilidade. Planos e compras de Compute Units apoiam outros perfis de uso, como acesso prioritário a aceleradores e alguns recursos de execução. [FAQ do Colab](https://research.google.com/colaboratory/intl/pt-BR/faq.html) · [CLI oficial](https://github.com/googlecolab/google-colab-cli) · [Planos do Google One no Brasil](https://one.google.com/intl/pt-BR_br/about/google-ai-plans/)

## Créditos

O ponto de partida foi a publicação de Léo Candido sobre Colab pelo terminal. A contribuição deste tutorial é uma triagem reproduzível do CSV de entrada até os arquivos de saída, com caminho em CPU. [Post original de Léo Candido](https://www.linkedin.com/posts/leonardocandidosiqueira_muita-gente-n%C3%A3o-sabe-que-o-google-ai-ultra-share-7536031651202719744-tbiM)

Código sob licença MIT. Veja os [créditos e licenças dos componentes](CREDITOS.md).
