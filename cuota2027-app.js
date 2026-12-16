// Calculadora de la cuota de autónomos de 2027. Todo ocurre en el navegador: no se envía nada.
import { calcularCuota2027, TARIFA_PLANA_2027, TIPO_TOTAL_2027 } from "./cuota2027/calculo.js";
import { idioma, euros, numero, importe, elemento, fila, tabla, total, mostrar, error, conectar } from "./comun.js";

const TEXTOS = {
  es: {
    error: "Revisa los importes: deben ser números positivos.",
    cuota: "Cuota mínima al mes en 2027",
    resumen: (tabla, tramo) => `Tabla ${tabla}, tramo ${tramo}`,
    tablas: { reducida: "reducida", general: "general" },
    filas: {
      previo: "Ingresos menos gastos",
      dificil: "Gastos de difícil justificación (5 %, máx. 2.000 €)",
      computable: "Rendimiento que cuenta para la cuota (al año)",
      deduccion: "Deducción por gastos genéricos (7 %)",
      mensual: "Promedio al mes (entre 365 días, por 30)",
      base: "Base de cotización mínima",
      tipo: "Tipo de cotización",
      anual: "Cuota mínima al año",
      antes: "Mismo tramo en 2026",
      sube: "Diferencia al mes",
    },
    maxima: "La base máxima de este tramo depende del tope de cotización de 2027, que aún no se ha publicado.",
    tarifa: `Si te das de alta por primera vez, la cuota reducida de la tarifa plana es de ${euros.format(TARIFA_PLANA_2027)} al mes durante los primeros 12 meses, más la cotización del MEI.`,
  },
  ca: {
    error: "Revisa els imports: han de ser nombres positius.",
    cuota: "Quota mínima al mes el 2027",
    resumen: (tabla, tramo) => `Taula ${tabla}, tram ${tramo}`,
    tablas: { reducida: "reduïda", general: "general" },
    filas: {
      previo: "Ingressos menys despeses",
      dificil: "Despeses de difícil justificació (5 %, màx. 2.000 €)",
      computable: "Rendiment que compta per a la quota (a l'any)",
      deduccion: "Deducció per despeses genèriques (7 %)",
      mensual: "Mitjana al mes (entre 365 dies, per 30)",
      base: "Base de cotització mínima",
      tipo: "Tipus de cotització",
      anual: "Quota mínima a l'any",
      antes: "Mateix tram el 2026",
      sube: "Diferència al mes",
    },
    maxima: "La base màxima d'aquest tram depèn del topall de cotització del 2027, que encara no s'ha publicat.",
    tarifa: `Si et dones d'alta per primera vegada, la quota reduïda de la tarifa plana és de ${euros.format(TARIFA_PLANA_2027)} al mes durant els primers 12 mesos, més la cotització del MEI.`,
  },
};
const t = TEXTOS[idioma];
const resultado = document.getElementById("resultado");

function calcular() {
  const ingresos = importe("ingresos");
  const gastos = importe("gastos");
  if (ingresos === null || gastos === null) return mostrar(resultado, error(t.error));
  const r = calcularCuota2027({
    ingresos,
    gastos,
    modalidad: document.getElementById("modalidad").value,
    cumpleRequisitosArt32: document.getElementById("cliente").checked,
  });
  const f = t.filas;
  const filas = [fila([f.previo, euros.format(ingresos - gastos)])];
  if (r.gastosDificil > 0) filas.push(fila([f.dificil, `− ${euros.format(r.gastosDificil)}`]));
  filas.push(
    fila([f.computable, euros.format(r.rendimientoComputable)]),
    fila([f.deduccion, `− ${euros.format(r.deduccion)}`]),
    fila([f.mensual, euros.format(r.rendimientoMensual)], true),
    fila([f.base, euros.format(r.baseMinima)]),
    fila([f.tipo, `${numero.format(TIPO_TOTAL_2027)} %`]),
    fila([f.anual, euros.format(r.cuotaAnual)], true),
    fila([f.antes, euros.format(r.cuotaMismoTramo2026)]),
    fila([f.sube, `+ ${euros.format(r.cuotaMensual - r.cuotaMismoTramo2026)}`]),
  );
  const notas = [elemento("p", t.tarifa, "nota")];
  if (r.baseMaxima === null) notas.unshift(elemento("p", t.maxima, "nota"));
  mostrar(resultado, total(t.cuota, euros.format(r.cuotaMensual), t.resumen(t.tablas[r.tabla], r.tramo)), tabla(filas), ...notas);
}

conectar(calcular);
