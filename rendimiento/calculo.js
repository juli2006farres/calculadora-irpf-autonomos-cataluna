// Rendimiento neto de un autónomo en estimación directa en 2026: el del IRPF (art. 28 y 30 de la Ley
// del IRPF y art. 30 del Reglamento) y el que usa la Seguridad Social para el tramo de la cuota
// (art. 308.1.c de la Ley General de la Seguridad Social). Reutiliza los cálculos de la cuota y del
// IRPF, que son copias de los del servidor MCP.
import { buscarTramo, calcularCuota, deduccionGenericos, promedioMensual } from "../cuota/calculo.js";
import { calcularIrpf } from "../irpf/calculo.js";

// Redondeo al céntimo con los medios céntimos lejos del cero, como se redondean los importes fiscales.
// toPrecision(15) quita el ruido de los decimales del ordenador: 14.317,30 × 15 % da 2.147,594999…
// y debe redondear a 2.147,60, no a 2.147,59.
const aCentimos = (valor) => {
  const redondeado = Math.round(Math.abs(Number((valor * 100).toPrecision(15)))) / 100;
  return valor < 0 && redondeado !== 0 ? -redondeado : redondeado;
};

// cuotaMensual: null para usar la cuota mínima del tramo que corresponde.
export function calcularRendimientoNeto({ ingresos, gastos, cuotaMensual, modalidad, cumpleRequisitosArt32, inicioActividad }) {
  const cuotaAnual =
    cuotaMensual === null
      ? calcularCuota({ ingresos, gastos, modalidad, cumpleRequisitosArt32 }).cuota_anual_minima
      : aCentimos(cuotaMensual * 12);
  // La comunidad no cambia el rendimiento ni las reducciones: solo la escala, que aquí no se usa.
  const irpf = calcularIrpf({
    ejercicio: 2026,
    comunidad: "cataluna",
    ingresos,
    gastos,
    cuotasAutonomo: cuotaAnual,
    pagosACuenta: 0,
    modalidad,
    cumpleRequisitosArt32,
    inicioActividad,
    descendientesMenores25: 0,
    descendientesMenores3: 0,
    minimoDescendientesCompartido: false,
  });
  // Seguridad Social: el rendimiento neto del IRPF más las propias cuotas, menos el 7 % de gastos
  // genéricos, y el promedio mensual entre los 365 días del año por 30.
  const computable = aCentimos(irpf.rendimiento_neto + cuotaAnual);
  const deduccion = deduccionGenericos(computable);
  const paraCuota = aCentimos(Math.max(computable - deduccion, 0));
  const mensualCuota = aCentimos(promedioMensual(paraCuota));
  const tramo = buscarTramo(mensualCuota);
  return {
    cuotaAnual,
    cuotaMensual: aCentimos(cuotaAnual / 12),
    rendimientoPrevio: irpf.rendimiento_previo,
    dificilJustificacion: irpf.gastos_dificil_justificacion,
    rendimientoNeto: irpf.rendimiento_neto,
    rendimientoNetoMensual: aCentimos(irpf.rendimiento_neto / 12),
    reduccionArt32: irpf.reduccion_art_32,
    reduccionInicio: irpf.reduccion_inicio_actividad,
    rendimientoReducido: irpf.base_liquidable_general,
    computableCuota: computable,
    deduccionGenericos: deduccion,
    rendimientoParaCuota: paraCuota,
    mensualCuota,
    tramo: tramo.numero,
    tabla: tramo.tabla,
  };
}
