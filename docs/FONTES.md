# Fontes e verificação

Verificação em 12 e 13 de dezembro de 2026, no horário de Brasília.

## Notebook gratuito no navegador

A FAQ confirma que o Colab disponibiliza notebooks gratuitamente e pode alocar aceleradores conforme disponibilidade. Os limites de uso, o hardware oferecido e a duração dos ambientes mudam. O seletor permite usar CPU quando a GPU não estiver disponível. A opção aparecia como **CPU** na interface observada, e outras versões podem exibir **Nenhum**. [FAQ oficial em inglês](https://research.google.com/colaboratory/faq.html) · [FAQ em PT-BR](https://research.google.com/colaboratory/intl/pt-BR/faq.html)

Em 13/12, a página do Colab mostrou saldo zero de unidades. O notebook de teste foi aberto no navegador no Windows, recebeu uma Tesla T4 e concluiu a triagem. As medições registram a máquina alocada naquele dia. [Página do Colab](https://colab.research.google.com/?hl=pt-BR) · [Saídas do teste](../exemplos/colab-t4/metricas.json)

## CLI oficial

A CLI `google-colab-cli` documenta suporte a Linux e macOS, Python 3.12 ou superior, instalação por `uv` ou `pip`, conta Google e autenticação OAuth. Versão consultada no PyPI em 12/12, 0.8.1. O Windows nativo fica fora das plataformas listadas. WSL não foi testado nesta sessão. [Repositório oficial](https://github.com/googlecolab/google-colab-cli) · [Publicação no PyPI](https://pypi.org/project/google-colab-cli/)

| Fluxo | O que a documentação permite identificar | Verificação sem saldo |
| --- | --- | --- |
| Criar ambiente e executar via kernel em CPU | O início rápido usa `colab new`, `colab exec` e `colab stop`. | Ainda não confirmada |
| Solicitar GPU via kernel | A opção `--gpu` solicita um acelerador no fluxo documentado, sujeito à disponibilidade e às regras da conta. | Ainda não confirmada |
| Acessar o ambiente gerenciado via SSH | É um fluxo separado. A FAQ restringe controle remoto via SSH em ambiente gratuito sem saldo positivo. | Regra documentada |

O passo a passo reproduzido nesta sessão começa no navegador. [Repositório oficial da CLI](https://github.com/googlecolab/google-colab-cli) · [FAQ sobre restrições](https://research.google.com/colaboratory/faq.html)

## Planos e Compute Units no Brasil

| Oferta | Unidades informadas na consulta |
| --- | --- |
| Colab gratuito | Uso regido pelas políticas e cotas gratuitas. A disponibilidade de GPU varia. |
| Colab Pay As You Go | Pacotes avulsos de 100 ou 500 unidades, sem assinatura. |
| Colab Pro | 100 unidades mensais. |
| Colab Pro+ | 600 unidades mensais. |
| Google AI Plus | 50 CCUs. |
| Google AI Pro | 200 CCUs. |
| Google AI Ultra | 1.000 ou 2.000 CCUs, conforme plano. |

A página brasileira do Colab exibiu as opções em reais na sessão autenticada em 13/12. Quando aberta sem sessão, pode solicitar login. Os benefícios de acesso prioritário, aceleradores premium, memória e execução em segundo plano dependem da oferta, do saldo e da disponibilidade. A FAQ explica que, quando as unidades acabam, aplicam-se as políticas gratuitas. [Ofertas do Colab no Brasil](https://colab.research.google.com/signup?hl=pt-BR) · [Políticas do Colab](https://research.google.com/colaboratory/intl/pt-BR/faq.html)

A documentação brasileira do Google One lista o Brasil entre os países atendidos e informa as unidades de Colab de cada plano. As CCUs são o saldo de computação do Colab. O Google One apresenta separadamente os créditos de IA usados em outros produtos. [Comparação de planos no Brasil](https://one.google.com/intl/pt-BR_br/about/google-ai-plans/) · [AI Plus](https://support.google.com/googleone/answer/16882689?hl=pt-BR) · [AI Pro](https://support.google.com/googleone/answer/14534406?hl=pt-BR) · [AI Ultra](https://support.google.com/googleone/answer/16286513?hl=pt-BR) · [Créditos de IA](https://support.google.com/googleone/answer/16287445?hl=pt-BR)

## Modelo e inspiração

O cartão do modelo confirma a licença Apache-2.0. O código fixa a revisão `e8f8c211226b894fcb81acc59f3b34ba3efd5f42` e baixa os pesos para inferência no ambiente onde o notebook roda. [Cartão do modelo](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) · [Revisão usada](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2/tree/e8f8c211226b894fcb81acc59f3b34ba3efd5f42)

A publicação de Léo Candido sobre o Colab pelo terminal motivou a pergunta do tutorial. [Post original](https://www.linkedin.com/posts/leonardocandidosiqueira_muita-gente-n%C3%A3o-sabe-que-o-google-ai-ultra-share-7536031651202719744-tbiM)
