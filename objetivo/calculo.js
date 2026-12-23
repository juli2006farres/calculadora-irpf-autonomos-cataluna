// Cuánto facturar para ganar un neto concreto: la calculadora de sueldo neto al revés.
import { calcularSueldoNeto } from "../sueldo/calculo.js";

// Redondeo al céntimo con los medios céntimos lejos del cero, como se redondean los importes fiscales.
// toPrecision(15) quita el ruido de los decimales del ordenador: 14.317,30 × 15 % da 2.147,594999…
// y debe redondear a 2.147,60, no a 2.147,59.
const aCentimos = (valor) => {
  const redondeado = Math.round(Math.abs(Number((valor * 100).toPrecision(15)))) / 100;
  return valor < 0 && redondeado !== 0 ? -redondeado : redondeado;
};
const MAXIMO = 10_000_000;

// Busca la facturación anual mínima (sin IVA) con la que quedan `netoMensual` € en 12 pagas.
// El neto crece con la facturación mientras no cambia la cuota de autónomos, pero baja de golpe al
// pasar a un tramo de cuota más alto: facturar un poco más puede dejar menos neto. Por eso se recorre
// la facturación tramo de cuota a tramo de cuota (de menos a más) y, en el primer tramo en el que se
// alcanza el objetivo, se busca por bisección el mínimo, redondeado al céntimo hacia arriba.
// Devuelve null si el objetivo no se alcanza ni con la facturación máxima admitida.
export function facturacionParaNeto({ netoMensual, gastos, modalidad, cumpleRequisitosArt32, inicioActividad, comunidad = "cataluna" }) {
  const objetivo = aCentimos(netoMensual * 12);
  const calculo = (ingresos) =>
    calcularSueldoNeto({ ingresos, gastos, cuotaMensual: null, modalidad, cumpleRequisitosArt32, inicioActividad, comunidad });
  const neto = (ingresos) => calculo(ingresos).netoAnual;
  const cuota = (ingresos) => calculo(ingresos).cuotaMensual;
  if (neto(MAXIMO) < objetivo) return null;

  let desde = gastos;
  while (desde <= MAXIMO) {
    // Último céntimo con la misma cuota que `desde` (la cuota nunca baja al facturar más).
    const actual = cuota(desde);
    let hasta = MAXIMO;
    if (cuota(MAXIMO) !== actual) {
      let bajo = desde;
      let alto = MAXIMO;
      while (alto - bajo > 0.005) {
        const medio = (bajo + alto) / 2;
        if (cuota(medio) === actual) bajo = medio;
        else alto = medio;
      }
      // El margen evita que 19564.94 * 100 = 1956493.9999… baje un céntimo; nunca por debajo de `desde`,
      // para que la búsqueda siempre avance.
      hasta = Math.max(aCentimos(desde), Math.floor(bajo * 100 + 1e-6) / 100);
      while (hasta > desde && cuota(hasta) !== actual) hasta = aCentimos(hasta - 0.01);
    }
    if (neto(hasta) >= objetivo) {
      // Dentro del tramo el neto solo crece: bisección del primer céntimo que llega al objetivo.
      let bajo = desde;
      let alto = hasta;
      if (neto(bajo) >= objetivo) alto = bajo;
      for (let i = 0; i < 80 && alto - bajo > 0.005; i++) {
        const medio = (bajo + alto) / 2;
        if (neto(medio) >= objetivo) alto = medio;
        else bajo = medio;
      }
      let ingresos = Math.max(Math.ceil(alto * 100) / 100, aCentimos(desde));
      while (ingresos > desde && neto(aCentimos(ingresos - 0.01)) >= objetivo) ingresos = aCentimos(ingresos - 0.01);
      while (neto(ingresos) < objetivo) ingresos = aCentimos(ingresos + 0.01);
      return { ingresos, ...calculo(ingresos) };
    }
    desde = aCentimos(hasta + 0.01);
  }
  return null;
}
