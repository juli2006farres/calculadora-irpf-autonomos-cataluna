// Regularización de la cuota de autónomos de 2026 (art. 308.1.c de la Ley General de la Seguridad Social).
// Cuando Hacienda comunica los rendimientos reales del año, la Seguridad Social mira en qué tramo caen:
// si pagaste menos que la cuota mínima de ese tramo, pagas la diferencia; si pagaste más que la máxima,
// te devuelve el exceso; si estás entre las dos, no cambia nada. Calcula el caso de una cuota igual
// todos los meses de alta, sin tarifa plana (que no se regulariza: art. 38 ter.6 de la Ley 20/2007).
import { buscarTramo, deduccionGenericos, DIAS_2026, promedioMensual, TIPO_TOTAL } from "../cuota/calculo.js";
import { TRAMOS_CUOTA_2026 } from "../cuota/tablas.js";
import { TABLAS } from "../irpf/tablas.js";

// Redondeo al céntimo con los medios céntimos lejos del cero, como se redondean los importes fiscales.
// toPrecision(15) quita el ruido de los decimales del ordenador: 14.317,30 × 15 % da 2.147,594999…
// y debe redondear a 2.147,60, no a 2.147,59.
const aCentimos = (valor) => {
  const redondeado = Math.round(Math.abs(Number((valor * 100).toPrecision(15)))) / 100;
  return valor < 0 && redondeado !== 0 ? -redondeado : redondeado;
};
const cuotaDe = (base) => aCentimos((base * TIPO_TOTAL) / 100);

// Cuotas posibles en 2026: la de la base mínima del primer tramo y la de la base máxima del último.
export const CUOTA_MINIMA_2026 = cuotaDe(TRAMOS_CUOTA_2026[0].baseMinima);
export const CUOTA_MAXIMA_2026 = cuotaDe(TRAMOS_CUOTA_2026[TRAMOS_CUOTA_2026.length - 1].baseMaxima);

// Días de alta: con el año entero, 365. Con menos meses, una aproximación (365 / 12 por mes), porque la
// Seguridad Social cuenta los días exactos de alta y la calculadora solo pregunta los meses.
export const diasDeAlta = (meses) => (meses === 12 ? DIAS_2026 : (meses * DIAS_2026) / 12);

// ingresos y gastos: del año, sin IVA y sin las cuotas. cuotaMensual: la que has pagado cada mes.
// meses: meses de alta en 2026 (de 1 a 12).
export function calcularRegularizacion({ ingresos, gastos, cuotaMensual, meses, modalidad, cumpleRequisitosArt32 }) {
  const cuotasPagadas = aCentimos(cuotaMensual * meses);
  // Rendimiento neto del IRPF de 2026: en simplificada se restan los gastos de difícil justificación,
  // que en 2026 son el 10 % con un máximo de 3.000 € (Real Decreto-ley 43/2026).
  const previo = aCentimos(ingresos - gastos - cuotasPagadas);
  const { porcentajeGastosDificilJustificacion: porcentaje, limiteGastosDificilJustificacion: limite } = TABLAS[2026];
  const aplicaDificil = modalidad === "directa_simplificada" && !cumpleRequisitosArt32;
  const dificil = aplicaDificil && previo > 0 ? aCentimos(Math.min((previo * porcentaje) / 100, limite)) : 0;
  const rendimientoNeto = aCentimos(previo - dificil);
  // Rendimiento computable (art. 308.1.c LGSS): el neto más las cuotas pagadas, menos el 7 % de gastos
  // genéricos. Su promedio mensual se calcula dividiendo entre los días de alta y multiplicando por 30
  // (art. 46.2, regla 2.ª, del Reglamento general de cotización, RD 2064/1995).
  const computable = aCentimos(rendimientoNeto + cuotasPagadas);
  const deduccion = deduccionGenericos(computable);
  const dias = diasDeAlta(meses);
  const mensual = Math.max(promedioMensual(computable - deduccion, dias), 0);
  const tramo = buscarTramo(mensual);
  const cuotaMinima = cuotaDe(tramo.baseMinima);
  const cuotaMaxima = cuotaDe(tramo.baseMaxima);
  // Reglas 4.ª y 5.ª: diferencia con la cuota mínima o con la máxima del tramo, en cada mes de alta.
  let resultado = "nada";
  let diferenciaMensual = 0;
  if (cuotaMensual < cuotaMinima) {
    resultado = "pagar";
    diferenciaMensual = aCentimos(cuotaMinima - cuotaMensual);
  } else if (cuotaMensual > cuotaMaxima) {
    resultado = "devolver";
    diferenciaMensual = aCentimos(cuotaMensual - cuotaMaxima);
  }
  return {
    resultado,
    importe: aCentimos(diferenciaMensual * meses),
    diferenciaMensual,
    cuotasPagadas,
    gastosDificil: aCentimos(dificil),
    rendimientoNeto: aCentimos(rendimientoNeto),
    rendimientoComputable: aCentimos(computable),
    deduccion: aCentimos(deduccion),
    rendimientoMensual: aCentimos(mensual),
    dias,
    tabla: tramo.tabla,
    tramo: tramo.numero,
    baseMinima: tramo.baseMinima,
    baseMaxima: tramo.baseMaxima,
    cuotaMinima,
    cuotaMaxima,
  };
}
