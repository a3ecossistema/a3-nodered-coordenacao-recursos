# Coordenação de recursos industriais: fluxo Node-RED demonstrativo

Fluxo público e independente para Node-RED que coordena ofertas e necessidades de recursos industriais com dados fictícios: monta os recursos, avalia compatibilidade (janela de tempo, requisitos e preço) e calcula o resultado econômico.

Todos os dados são inventados. Nenhum preço, contrato, empresa ou operação real aparece aqui.

## Aviso de vínculo

Este fluxo não é um projeto do Node-RED, não é mantido pela OpenJS Foundation nem pela comunidade Node-RED, e não representa parceria, endosso ou vínculo. O nome Node-RED aparece apenas para indicar o software em que o fluxo roda.

Publicado pela A3 Ecossistema como exemplo técnico público.

## O que o fluxo faz

Três recursos ofertados (prensa hidráulica, caminhão guincho, soldador certificado) e três necessidades (estampagem, remoção de equipamento, solda de manutenção). O fluxo:

1. monta a lista de ofertas e necessidades, sem aleatoriedade;
2. para cada necessidade, filtra ofertas por sobreposição de janela, requisitos atendidos e preço dentro do limite, escolhe a mais barata e aloca horas;
3. devolve o resultado em objeto e em texto, com horas pedidas, horas alocadas, cobertura e valor total.

Usa apenas nós centrais do Node-RED: um `inject`, três `function` e dois `debug`. Não precisa instalar nada além do Node-RED.

## Como importar

1. Abra o Node-RED.
2. Menu, Import, cole o conteúdo de `flows/coordenacao-recursos.json` ou selecione o arquivo.
3. Confirme e clique em Deploy.
4. Clique em "Simular ciclo" na entrada do fluxo.

Também dá para regerar o arquivo a partir da fonte:

```bash
python3 scripts/gerar_fluxo.py
```

## Resultado esperado

```
RESULTADO DA COORDENAÇÃO (dados fictícios)
Necessidades: 3 | com alocação: 3 | atendidas por inteiro: 1
Horas pedidas: 19 | alocadas: 15 (78.9%)
Valor total alocado: R$ 2520.00
- NE-01 <- OF-01 (prensa hidráulica 200 t): 7 h a R$ 180/h = R$ 1260.00 [parcial: 7 de 10 h]
- NE-02 <- OF-02 (caminhão guincho 12 t): 4 h a R$ 220/h = R$ 880.00
- NE-03 <- OF-03 (soldador certificado): 4 h a R$ 95/h = R$ 380.00 [parcial: 4 de 5 h]
```

## Estrutura

- `flows/coordenacao-recursos.json`: o fluxo, pronto para importar.
- `scripts/gerar_fluxo.py`: gera o JSON do fluxo de forma reproduzível.
- `docs/nos.md`: o que cada nó faz e como a compatibilidade é calculada.
- `docs/limites.md`: o que foi verificado e o que não foi.

## O que foi verificado

- O fluxo foi importado em uma instância real de Node-RED 5.0.12 pela API de administração, deployado sem erro e executado pelo nó de injeção.
- A saída registrada no console do Node-RED é exatamente a mostrada acima.
- O JSON do fluxo é válido e usa somente nós centrais.

## Publicado na biblioteca pública do Node-RED

Fluxo publicado e confirmado pela plataforma: https://flows.nodered.org/flow/dd772922b5fc9159f420d96ddc4bb8b8

A página abre sem login e mostra o JSON completo do fluxo, os tipos de nó usados e o proprietário `a3ecossistema`.

## Próximo passo

1. Se o exemplo for útil a alguém, aceitar contribuições pelo repositório antes de propor qualquer coisa ao projeto Node-RED. Nada foi proposto ao projeto.
2. Revisar o fluxo com uma segunda pessoa da A3 antes de citá-lo em qualquer material comercial.
