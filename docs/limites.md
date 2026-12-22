# Limites deste fluxo

## Verificado

- Importado em Node-RED 5.0.12 real, pela API de administração, e deployado sem erro.
- Executado pelo nó de injeção; a saída no console confere com o resultado do README.
- Usa apenas nós centrais, sem dependências externas.
- O JSON é reproduzível: `scripts/gerar_fluxo.py` gera o mesmo arquivo.

## Não verificado

- Uso com dados reais de recursos, preços ou janelas. Todo o conjunto é fictício.
- Publicação na biblioteca pública de fluxos do Node-RED: confirmada pela plataforma em 21/12/2026, no endereço https://flows.nodered.org/flow/dd772922b5fc9159f420d96ddc4bb8b8. A página abre sem login e o conteúdo publicado confere com o JSON do repositório.
- Indexação pelo Google: não verificada como presente; busca no mesmo dia não retornou a página.
- Comportamento em versões anteriores do Node-RED.

## Dados

Ofertas, necessidades, preços e janelas foram escritos para o exemplo. Nenhuma empresa, contrato ou operação real.
