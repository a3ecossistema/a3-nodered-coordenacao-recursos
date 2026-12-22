#!/usr/bin/env python3
"""Gera flows/coordenacao-recursos.json (fluxo Node-RED) de forma reproduzível."""
import json, os

TAB = "a3f0000000000001"

montar = r'''
// Monta ofertas e necessidades de recursos industriais simulados.
// Sem aleatoriedade: rodar de novo produz exatamente o mesmo resultado.
const recursos = [
  { id: "OF-01", tipo: "oferta", recurso: "prensa hidráulica 200 t", horasDisponiveis: 16,
    janela: ["08:00", "16:00"], precoHoraBRL: 180,
    requisitos: ["operador certificado", "energia trifásica"] },
  { id: "OF-02", tipo: "oferta", recurso: "caminhão guincho 12 t", horasDisponiveis: 8,
    janela: ["07:00", "15:00"], precoHoraBRL: 220,
    requisitos: ["motorista categoria C"] },
  { id: "OF-03", tipo: "oferta", recurso: "soldador certificado", horasDisponiveis: 6,
    janela: ["13:00", "19:00"], precoHoraBRL: 95,
    requisitos: ["EPI", "certificação NR-18"] },
  { id: "NE-01", tipo: "necessidade", recurso: "estampagem de 400 peças", horasNecessarias: 10,
    janela: ["09:00", "17:00"], limiteHoraBRL: 200,
    requisitos: ["operador certificado"] },
  { id: "NE-02", tipo: "necessidade", recurso: "remoção de equipamento", horasNecessarias: 4,
    janela: ["08:00", "12:00"], limiteHoraBRL: 250,
    requisitos: ["motorista categoria C"] },
  { id: "NE-03", tipo: "necessidade", recurso: "solda de manutenção", horasNecessarias: 5,
    janela: ["14:00", "18:00"], limiteHoraBRL: 120,
    requisitos: ["EPI"] }
];
msg.recursos = recursos;
msg.payload = {
  etapa: "1 de 3: recursos montados",
  ofertas: recursos.filter(function (r) { return r.tipo === "oferta"; }).length,
  necessidades: recursos.filter(function (r) { return r.tipo === "necessidade"; }).length,
  origem: "dados fictícios, definidos no próprio fluxo"
};
return msg;
'''

avaliar = r'''
// Avalia compatibilidade entre ofertas e necessidades e calcula o resultado econômico.
const paraMinutos = function (h) {
  const p = h.split(":");
  return parseInt(p[0], 10) * 60 + parseInt(p[1], 10);
};
const sobreposicao = function (a, b) {
  const ini = Math.max(paraMinutos(a[0]), paraMinutos(b[0]));
  const fim = Math.min(paraMinutos(a[1]), paraMinutos(b[1]));
  return Math.max(0, fim - ini) / 60;
};
const contem = function (disponiveis, exigidos) {
  return exigidos.every(function (r) { return disponiveis.indexOf(r) >= 0; });
};

const recursos = msg.recursos || [];
const ofertas = recursos.filter(function (r) { return r.tipo === "oferta"; });
const necessidades = recursos.filter(function (r) { return r.tipo === "necessidade"; });
const restante = {};
ofertas.forEach(function (o) { restante[o.id] = o.horasDisponiveis; });

const alocacoes = [];
const naoAtendidas = [];

necessidades.forEach(function (n) {
  const candidatas = ofertas.map(function (o) {
    const horasJanela = sobreposicao(o.janela, n.janela);
    const horasPossiveis = Math.min(horasJanela, restante[o.id], n.horasNecessarias);
    return {
      oferta: o,
      horasPossiveis: horasPossiveis,
      atendeRequisitos: contem(o.requisitos, n.requisitos),
      precoOk: o.precoHoraBRL <= n.limiteHoraBRL
    };
  }).filter(function (c) {
    return c.atendeRequisitos && c.precoOk && c.horasPossiveis > 0;
  }).sort(function (a, b) { return a.oferta.precoHoraBRL - b.oferta.precoHoraBRL; });

  if (candidatas.length === 0) {
    const temPreco = ofertas.some(function (o) { return o.precoHoraBRL <= n.limiteHoraBRL; });
    naoAtendidas.push({
      necessidade: n.id,
      recurso: n.recurso,
      horasNecessarias: n.horasNecessarias,
      motivo: temPreco ? "sem janela, requisito ou disponibilidade compatível" : "nenhuma oferta dentro do limite de preço"
    });
    return;
  }

  const escolhida = candidatas[0];
  const horas = Math.round(escolhida.horasPossiveis * 100) / 100;
  restante[escolhida.oferta.id] = Math.round((restante[escolhida.oferta.id] - horas) * 100) / 100;
  alocacoes.push({
    necessidade: n.id,
    oferta: escolhida.oferta.id,
    recurso: escolhida.oferta.recurso,
    horas: horas,
    horasNecessarias: n.horasNecessarias,
    atendimento: horas >= n.horasNecessarias ? "total" : "parcial",
    valorBRL: Math.round(horas * escolhida.oferta.precoHoraBRL * 100) / 100,
    precoHoraBRL: escolhida.oferta.precoHoraBRL,
    limiteHoraBRL: n.limiteHoraBRL,
    janela: escolhida.oferta.janela,
    requisitosAtendidos: n.requisitos
  });
});

const horasAlocadas = alocacoes.reduce(function (s, a) { return s + a.horas; }, 0);
const valorTotal = alocacoes.reduce(function (s, a) { return s + a.valorBRL; }, 0);
const horasPedidas = necessidades.reduce(function (s, n) { return s + n.horasNecessarias; }, 0);

msg.payload = {
  etapa: "2 de 3: compatibilidade avaliada",
  alocacoes: alocacoes,
  naoAtendidas: naoAtendidas,
  totais: {
    necessidades: necessidades.length,
    comAlocacao: alocacoes.length,
    atendidasPorInteiro: alocacoes.filter(function (a) { return a.atendimento === "total"; }).length,
    horasPedidas: horasPedidas,
    horasAlocadas: Math.round(horasAlocadas * 100) / 100,
    coberturaPct: Math.round((100 * horasAlocadas / horasPedidas) * 10) / 10,
    valorTotalBRL: Math.round(valorTotal * 100) / 100
  },
  observacao: "Dados fictícios. Nenhum valor representa preço, contrato ou operação real."
};
return msg;
'''

formatar = r'''
// Formata o resultado em texto legível.
const p = msg.payload || {};
const t = p.totais || {};
const linhas = [];
linhas.push("RESULTADO DA COORDENAÇÃO (dados fictícios)");
linhas.push("Necessidades: " + t.necessidades + " | com alocação: " + t.comAlocacao + " | atendidas por inteiro: " + t.atendidasPorInteiro);
linhas.push("Horas pedidas: " + t.horasPedidas + " | alocadas: " + t.horasAlocadas + " (" + t.coberturaPct + "%)");
linhas.push("Valor total alocado: R$ " + t.valorTotalBRL.toFixed(2));
(p.alocacoes || []).forEach(function (a) {
  const marca = a.atendimento === "total" ? "" : " [parcial: " + a.horas + " de " + a.horasNecessarias + " h]";
  linhas.push("- " + a.necessidade + " <- " + a.oferta + " (" + a.recurso + "): " + a.horas + " h a R$ " + a.precoHoraBRL + "/h = R$ " + a.valorBRL.toFixed(2) + marca);
});
(p.naoAtendidas || []).forEach(function (n) {
  linhas.push("- " + n.necessidade + " (" + n.recurso + "): não atendida, " + n.motivo);
});
msg.payload = linhas.join("\n");
return msg;
'''


def fn(nid, name, code, x, y, wires, outputs=1):
    return {"id": nid, "type": "function", "z": TAB, "name": name, "func": code.strip("\n"),
            "outputs": outputs, "timeout": 0, "noerr": 0, "initialize": "", "finalize": "",
            "libs": [], "x": x, "y": y, "wires": [wires]}


flow = [
    {"id": TAB, "type": "tab", "label": "A3 coordenação de recursos", "disabled": False, "info": ""},
    {"id": "a3f0000000000010", "type": "comment", "z": TAB, "name": "Coordenação de recursos industriais (dados simulados)",
     "info": "Fluxo demonstrativo: monta ofertas e necessidades fictícias, avalia compatibilidade (janela, requisitos, preço) e calcula o resultado econômico. Usa apenas nós centrais do Node-RED.",
     "x": 250, "y": 60, "wires": []},
    {"id": "a3f0000000000011", "type": "inject", "z": TAB, "name": "Simular ciclo", "props": [{"p": "payload"}],
     "repeat": "", "crontab": "", "once": True, "onceDelay": 0.2, "topic": "", "payload": "",
     "payloadType": "date", "x": 160, "y": 140, "wires": [["a3f0000000000012"]]},
    fn("a3f0000000000012", "1. Montar recursos", montar, 360, 140, ["a3f0000000000013"]),
    fn("a3f0000000000013", "2. Avaliar compatibilidade", avaliar, 580, 140, ["a3f0000000000014", "a3f0000000000015"]),
    {"id": "a3f0000000000014", "type": "debug", "z": TAB, "name": "resultado (objeto)", "active": True,
     "tosidebar": True, "console": False, "tostatus": False, "complete": "payload", "targetType": "msg",
     "statusVal": "", "statusType": "auto", "x": 850, "y": 120, "wires": []},
    fn("a3f0000000000015", "3. Formatar texto", formatar, 850, 180, ["a3f0000000000016"]),
    {"id": "a3f0000000000016", "type": "debug", "z": TAB, "name": "resultado (texto)", "active": True,
     "tosidebar": True, "console": False, "tostatus": False, "complete": "payload", "targetType": "msg",
     "statusVal": "", "statusType": "auto", "x": 1060, "y": 180, "wires": []},
]

raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
destino = os.path.join(raiz, "flows", "coordenacao-recursos.json")
with open(destino, "w", encoding="utf-8") as f:
    json.dump(flow, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("gerado", destino, len(flow), "nós")
