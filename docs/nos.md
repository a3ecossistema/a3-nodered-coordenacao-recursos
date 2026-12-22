# Nós do fluxo e regra de compatibilidade

## Nós

| Nó | Tipo | O que faz |
| --- | --- | --- |
| Simular ciclo | inject | Dispara o fluxo uma vez ao iniciar e a cada clique |
| 1. Montar recursos | function | Define três ofertas e três necessidades fictícias e guarda em `msg.recursos` |
| 2. Avaliar compatibilidade | function | Filtra, escolhe e aloca; grava o resultado em `msg.payload` |
| resultado (objeto) | debug | Mostra o objeto completo, com alocações, não atendidas e totais |
| 3. Formatar texto | function | Transforma o resultado em texto legível |
| resultado (texto) | debug | Mostra o texto |

## Como a compatibilidade é calculada

1. Sobreposição de janela: converte horários em minutos e calcula quantas horas as duas janelas têm em comum.
2. Horas possíveis: o menor valor entre sobreposição de janela, horas ainda disponíveis da oferta e horas necessárias.
3. Requisitos: todos os requisitos da necessidade precisam estar na oferta.
4. Preço: o preço por hora da oferta precisa ser menor ou igual ao limite da necessidade.
5. Escolha: entre as ofertas compatíveis, a de menor preço por hora.
6. Alocação: desconta as horas do saldo da oferta, então uma oferta pode atender mais de uma necessidade até esgotar.
7. Classificação: `total` quando as horas alocadas cobrem o pedido, `parcial` quando cobrem parte.

## Por que isso importa para o lado econômico

A compatibilidade não é só "existe recurso". Ela junta janela, requisito e preço, que são as três coisas que fazem uma conexão virar operação. Um recurso que existe, mas não cabe na janela ou no preço, não é conexão: é possibilidade. O fluxo marca a diferença entre atendimento total, parcial e não atendido, e é isso que permite falar de resultado em vez de potencial.
