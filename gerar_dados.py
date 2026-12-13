"""Dados fictícios em português com referência e avaliação separadas."""
import argparse
import csv
import random
from pathlib import Path

REFERENCIAS = {
    "manutenção": [
        "O pedal de freio vibra quando o carro para no pátio.",
        "A porta traseira não fecha e a luz vermelha continua acesa.",
        "O motor perdeu potência na subida e soltou fumaça.",
        "O pneu dianteiro apresenta uma bolha perto da lateral.",
        "A catraca travou quando o veículo saiu da garagem.",
        "A temperatura do motor subiu e vazou líquido no chão.",
    ],
    "escala": [
        "O condutor do primeiro horário avisou que faltará amanhã.",
        "Precisamos de alguém para assumir a dupla jornada no sábado.",
        "O motorista reserva pode cobrir a saída das seis.",
        "Dois colegas pediram troca de turno no domingo.",
        "Não há tripulante confirmado para o carro extra da tarde.",
        "Quem assume o volante no plantão do feriado?",
    ],
    "atendimento": [
        "Uma passageira esqueceu uma mochila azul dentro do carro.",
        "O usuário quer saber o ponto mais próximo do terminal.",
        "Houve reclamação porque o motorista não parou no ponto.",
        "Uma pessoa pediu ajuda para viajar com cadeira de rodas.",
        "Um cliente reclamou do comportamento do cobrador.",
        "O passageiro procurou a empresa para agradecer o motorista.",
    ],
    "financeiro": [
        "O fornecedor solicitou a confirmação do pagamento da nota fiscal.",
        "A arrecadação em espécie ficou abaixo do valor no extrato.",
        "A operadora precisa devolver uma tarifa debitada duas vezes.",
        "O valor do boleto veio diferente do que consta no contrato.",
        "Falta conciliar o repasse da bilhetagem com a conta bancária.",
        "A filial pediu o comprovante de transferência para o prestador.",
    ],
}

AVALIACAO = {
    "manutenção": [
        "O carro 29 faz um estalo forte no eixo ao dobrar a esquina.",
        "O limpador de para-brisa parou em meio à chuva.",
        "Notaram óleo embaixo do ônibus antes da vistoria.",
        "O elevador para cadeira de rodas não recolhe ao final do teste.",
        "A luz de bateria acendeu e o painel piscou na garagem.",
        "O ar do salão não esfria e o ventilador dá trancos.",
        "O pneu raspou na lataria; a próxima saída precisa de outro carro.",
        "A porta prensou uma bolsa. O carro deve passar por inspeção.",
    ],
    "escala": [
        "Quem cobre a viagem das 22h se a dupla chegar atrasada?",
        "A pessoa da primeira saída vai ao médico; precisamos de substituto.",
        "Confirmar quem está disponível para dirigir na madrugada de domingo.",
        "Redistribuir os turnos do terminal sul por causa das férias.",
        "O reserva pode antecipar o início do turno em uma hora?",
        "Há dois condutores listados para a mesma viagem e nenhum para a seguinte.",
        "O carro extra está pronto, falta confirmar o nome ao volante.",
        "Um condutor quer trocar de dia e perguntou pelo adicional do feriado.",
    ],
    "atendimento": [
        "Em qual plataforma embarco para a linha que vai ao hospital?",
        "Uma cliente deixou o guarda-chuva no assento do fundo.",
        "O grupo de passageiros pediu uma explicação pela viagem cancelada.",
        "O usuário relatou que o ônibus não parou depois que fez sinal.",
        "Uma pessoa cega pediu informação sobre o ponto de desembarque.",
        "O cliente quer deixar um elogio para quem dirigiu o carro 18.",
        "Uma passageira quer falar sobre o comportamento do condutor e também citou a tarifa.",
        "Um usuário perdeu a conexão quando o carro foi recolhido por falha.",
    ],
    "financeiro": [
        "A empresa de pneus pediu comprovante do depósito da última fatura.",
        "O fechamento da tesouraria indica diferença de 38 reais.",
        "O cartão foi cobrado duas vezes e o passageiro pediu estorno.",
        "O vencimento do boleto dos uniformes precisa ser renegociado.",
        "Conferir o valor devolvido pela operadora de bilhetes neste mês.",
        "A oficina enviou duas notas fiscais para o mesmo serviço.",
        "O condutor não recebeu o valor do plantão de terça.",
        "A catraca travou e gerou uma tarifa extra que precisa ser devolvida.",
    ],
}


def gravar_dados(destino=Path("dados")):
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    for nome, prefixo, grupos in (
        ("referencias.csv", "REF", REFERENCIAS),
        ("avaliacao.csv", "CH", AVALIACAO),
    ):
        linhas = [(fila, texto) for fila, textos in grupos.items() for texto in textos]
        random.Random(42).shuffle(linhas)
        with (destino / nome).open("w", newline="", encoding="utf-8-sig") as arquivo:
            csv_out = csv.writer(arquivo)
            csv_out.writerow(["id", "texto", "fila_rotulada"])
            for indice, (fila, texto) in enumerate(linhas, 1):
                csv_out.writerow([f"{prefixo}-{indice:03}", texto, fila])
    return destino


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", type=Path, default=Path("dados"))
    print(gravar_dados(parser.parse_args().destino))
