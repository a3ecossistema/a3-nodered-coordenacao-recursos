# Limites deste fluxo

## Verificado

- Importado em Node-RED 5.0.12 real, pela API de administração, e deployado sem erro.
- Executado pelo nó de injeção; a saída no console confere com o resultado do README.
- Usa apenas nós centrais, sem dependências externas.
- O JSON é reproduzível: `scripts/gerar_fluxo.py` gera o mesmo arquivo.

## Não verificado

- Uso com dados reais de recursos, preços ou janelas. Todo o conjunto é fictício.
- Publicação na biblioteca pública de fluxos do Node-RED até o momento deste commit. O link entra no README quando a plataforma confirmar.
- Comportamento em versões anteriores do Node-RED.

## Dados

Ofertas, necessidades, preços e janelas foram escritos para o exemplo. Nenhuma empresa, contrato ou operação real.
