// Calculadora del rendimiento neto de un autónomo en 2026. Todo ocurre en el navegador: no se envía nada.
import { calcularRendimientoNeto } from "./rendimiento/calculo.js";
import { idioma, euros, importe, elemento, fila, tabla, total, mostrar, error, conectar } from "./comun.js";

const menos = (valor) => `− ${euros.format(valor)}`;

const TEXTOS = {
  es: {
    error: "Revisa los importes: deben ser números positivos.",
    total: "Tu rendimiento neto de 2026, el que declaras en la renta",
    nota: (mes) => `${mes} al mes`,
    hacienda: "Para Hacienda (IRPF)",
    ingresos: "Ingresos sin IVA",
    gastos: "Gastos de la actividad",
    cuota: (tramo, tipo, mes) => `Cuota de autónomos (mínima del tramo ${tramo} de la tabla ${tipo}, ${mes} al mes)`,
    cuotaPropia: (mes) => `Cuota de autónomos (${mes} al mes)`,
    tablas: { reducida: "reducida", general: "general" },
    previo: "Rendimiento antes de los gastos de difícil justificación",
    dificil: "Gastos de difícil justificación (10 %, como máximo 3.000 €)",
    neto: "Rendimiento neto",
    dependiente: "Reducción para autónomos dependientes",
    bajos: "Reducción por rendimientos bajos",
    inicio: "Reducción por inicio de actividad (20 %)",
    reducido: "Rendimiento neto reducido",
    reducidoNota: "Es el que tributa en el IRPF si no tienes otras rentas, como un sueldo o un alquiler.",
    seguridad: "Para la Seguridad Social (tramo de la cuota)",
    computable: "Rendimiento neto más las cuotas de autónomo",
    genericos: "Deducción por gastos genéricos (7 %)",
    paraCuota: "Rendimiento para la cuota",
    mensual: "Promedio al mes (entre 365 días, por 30)",
    tramo: (tramo, tipo) => `Con este promedio te corresponde el tramo ${tramo} de la tabla ${tipo} de la cuota de 2026.`,
    negativo: "Con estos datos no hay beneficio: los gastos y la cuota superan los ingresos. Con un rendimiento negativo no pagas IRPF por la actividad, y para la cuota te corresponde el primer tramo.",
  },
  ca: {
    error: "Revisa els imports: han de ser nombres positius.",
    total: "El teu rendiment net del 2026, el que declares a la renda",
    nota: (mes) => `${mes} al mes`,
    hacienda: "Per a Hisenda (IRPF)",
    ingresos: "Ingressos sense IVA",
    gastos: "Despeses de l'activitat",
    cuota: (tramo, tipo, mes) => `Quota d'autònoms (mínima del tram ${tramo} de la taula ${tipo}, ${mes} al mes)`,
    cuotaPropia: (mes) => `Quota d'autònoms (${mes} al mes)`,
    tablas: { reducida: "reduïda", general: "general" },
    previo: "Rendiment abans de les despeses de difícil justificació",
    dificil: "Despeses de difícil justificació (10 %, com a màxim 3.000 €)",
    neto: "Rendiment net",
    dependiente: "Reducció per a autònoms dependents",
    bajos: "Reducció per rendiments baixos",
    inicio: "Reducció per inici d'activitat (20 %)",
    reducido: "Rendiment net reduït",
    reducidoNota: "És el que tributa a l'IRPF si no tens altres rendes, com un sou o un lloguer.",
    seguridad: "Per a la Seguretat Social (tram de la quota)",
    computable: "Rendiment net més les quotes d'autònom",
    genericos: "Deducció per despeses genèriques (7 %)",
    paraCuota: "Rendiment per a la quota",
    mensual: "Mitjana al mes (entre 365 dies, per 30)",
    tramo: (tramo, tipo) => `Amb aquesta mitjana et correspon el tram ${tramo} de la taula ${tipo} de la quota del 2026.`,
    negativo: "Amb aquestes dades no hi ha benefici: les despeses i la quota superen els ingressos. Amb un rendiment negatiu no pagues IRPF per l'activitat, i per a la quota et correspon el primer tram.",
  },
};
const t = TEXTOS[idioma];
const resultado = document.getElementById("resultado");

function calcular() {
  const ingresos = importe("ingresos");
  const gastos = importe("gastos");
  const cuotaMensual = importe("cuota", "vacia");
  if (ingresos === null || gastos === null || cuotaMensual === null) return mostrar(resultado, error(t.error));
  const propia = cuotaMensual !== "vacia";
  const cumpleRequisitosArt32 = document.getElementById("cliente").checked;
  const r = calcularRendimientoNeto({
    ingresos,
    gastos,
    cuotaMensual: propia ? cuotaMensual : null,
    modalidad: document.getElementById("modalidad").value,
    cumpleRequisitosArt32,
    inicioActividad: document.getElementById("inicio").checked,
  });

  const concepto = propia ? t.cuotaPropia(euros.format(r.cuotaMensual)) : t.cuota(r.tramo, t.tablas[r.tabla], euros.format(r.cuotaMensual));
  const filas = [
    fila([t.ingresos, euros.format(ingresos)]),
    fila([t.gastos, menos(gastos)]),
    fila([concepto, menos(r.cuotaAnual)]),
  ];
  if (r.dificilJustificacion > 0) {
    filas.push(fila([t.previo, euros.format(r.rendimientoPrevio)]), fila([t.dificil, menos(r.dificilJustificacion)]));
  }
  filas.push(fila([t.neto, euros.format(r.rendimientoNeto)], true));
  const reducciones = r.reduccionArt32 > 0 || r.reduccionInicio > 0;
  if (r.reduccionArt32 > 0) filas.push(fila([cumpleRequisitosArt32 ? t.dependiente : t.bajos, menos(r.reduccionArt32)]));
  if (r.reduccionInicio > 0) filas.push(fila([t.inicio, menos(r.reduccionInicio)]));
  if (reducciones) filas.push(fila([t.reducido, euros.format(r.rendimientoReducido)], true));

  const ss = tabla([
    fila([t.computable, euros.format(r.computableCuota)]),
    fila([t.genericos, menos(r.deduccionGenericos)]),
    fila([t.paraCuota, euros.format(r.rendimientoParaCuota)], true),
    fila([t.mensual, euros.format(r.mensualCuota)]),
  ]);

  const cabeza =
    r.rendimientoNeto < 0
      ? error(t.negativo)
      : total(t.total, euros.format(r.rendimientoNeto), t.nota(euros.format(r.rendimientoNetoMensual)));
  const partes = [cabeza, elemento("h3", t.hacienda), tabla(filas)];
  if (reducciones) partes.push(elemento("p", t.reducidoNota, "nota"));
  partes.push(elemento("h3", t.seguridad), ss, elemento("p", t.tramo(r.tramo, t.tablas[r.tabla]), "nota"));
  mostrar(resultado, ...partes);
}

conectar(calcular);
