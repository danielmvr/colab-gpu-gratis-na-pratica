# Registro de execução

Testes realizados em 13 de dezembro de 2026, horário de Brasília.

| Ambiente | O que rodou | Resultado |
| --- | --- | --- |
| Colab com GPU, aberto por upload no navegador do Windows | Notebook completo, instalação, CSVs, inferência, benchmark em CPU e GPU e criação do ZIP | CUDA disponível, Tesla T4, PyTorch 2.14.1+cu130. 25 acertos em 32 e 9 revisões. |
| Colab em CPU, mesmo notebook e ambiente sem GPU | Notebook completo, instalação, CSVs, inferência, benchmark e criação do ZIP | CUDA indisponível, Xeon 2,20 GHz com 2 threads e PyTorch 2.14.1+cpu. 25 acertos em 32 e 9 revisões. |
| Windows em CPU local, do zero | Ambiente virtual Python 3.13.9, dependências fixadas, dois testes rápidos, modelo completo e benchmark | Core i9-10900F com 4 threads para o PyTorch 2.8.0+cpu. 25 acertos em 32 e 9 revisões. |

| Ambiente | Textos | Lote | Dispositivo | Mediana |
| --- | ---: | ---: | --- | ---: |
| Colab com GPU | 32 | 8 | CPU Xeon 2,00 GHz | 0,34769 s |
| Colab com GPU | 32 | 8 | Tesla T4 | 0,03705 s |
| Colab com GPU | 256 | 32 | CPU Xeon 2,00 GHz | 3,38678 s |
| Colab com GPU | 256 | 32 | Tesla T4 | 0,10926 s |
| Colab em CPU | 32 | 8 | CPU Xeon 2,20 GHz | 0,63075 s |
| Colab em CPU | 256 | 32 | CPU Xeon 2,20 GHz | 4,90160 s |
| Windows local | 32 | 8 | CPU i9-10900F | 0,12058 s |
| Windows local | 256 | 32 | CPU i9-10900F | 0,75823 s |

Compare CPU e GPU nas linhas do mesmo ambiente Colab com GPU. Cada mediana vem de três execuções cronometradas após aquecimento. O cronômetro inclui tokenização, inferência e retorno dos vetores à memória da CPU. Download, carregamento, gravação de arquivos e montagem do ZIP ficam fora desse tempo. No Colab com GPU, download e carregamento somaram 15,28230 s. [Benchmark do Colab](../exemplos/colab-t4/benchmark.csv) · [Métricas](../exemplos/colab-t4/metricas.json) · [Benchmark local](../exemplos/windows-cpu/benchmark.csv)

O Colab exibia saldo zero e alocou a T4 sem compra ou resgate de créditos. O arquivo de resultados apareceu no painel **Arquivos**. O navegador automatizado não expôs o evento de download. Os arquivos da entrega são os bytes do ZIP gerado no runtime, conferidos após a transferência pelo resultado de uma célula de verificação.

O teste no navegador usou a abertura por upload. O selo SVG foi verificado. O link direto do notebook no GitHub aguarda a publicação. A CLI sem saldo e o WSL ficaram sem confirmação prática. [Fontes](FONTES.md)
