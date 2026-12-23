// Portada: cuota de 2026 y 2027, IRPF y lo que queda al mes. Todo ocurre en el navegador: no se envía nada.
import { calcularSueldoNeto } from "./sueldo/calculo.js";
import { calcularCuota2027 } from "./cuota2027/calculo.js";
import { idioma, euros, numero, importe, elemento, fila, tabla, total, barra, mostrar, error, conectar } from "./comun.js";

// Hasta diciembre de 2026 la portada era la calculadora de IRPF de Cataluña: los enlaces compartidos de entonces
// llevan sus datos («#v=1&…&cuotas=…») y se abren en la página que tiene ahora esa calculadora.
const antiguo = new URLSearchParams(location.hash.slice(1));
if (antiguo.get("v") === "1" && antiguo.has("cuotas")) {
  const pagina = idioma === "ca" ? "calculadora-irpf-autonoms/catalunya/" : "calculadora-irpf-autonomos/cataluna/";
  location.replace(pagina + location.hash);
}

const TEXTOS = {
  es: {
    error: "Revisa los importes: deben ser números positivos.",
    total: "Te quedan al mes en 2026 (12 pagas)",
    nota: (anual, cada100) => `${anual} al año · de cada 100 € que facturas te quedan ${cada100} €`,
    cuota2026: "Cuota mínima al mes en 2026",
    cuota2027: "Cuota mínima al mes en 2027",
    irpf: (tipo) => `IRPF de 2026 (tipo medio ${tipo} %)`,
    partes: ["Para ti", "Gastos", "Cuota", "IRPF"],
    filas: ["Ingresos sin IVA", "Gastos de la actividad", "Cuota de autónomos del año", "IRPF del año", "Neto al año"],
    tramo: (tramo, tipo) => `Tu tramo de la cuota en 2026 es el ${tramo} de la tabla ${tipo}.`,
    tablas: { reducida: "reducida", general: "general" },
    negativo: "Con estos datos no queda beneficio: los gastos, la cuota y el IRPF superan los ingresos.",
  },
  ca: {
    error: "Revisa els imports: han de ser nombres positius.",
    total: "Et queden al mes el 2026 (12 pagues)",
    nota: (anual, cada100) => `${anual} a l'any · de cada 100 € que factures et queden ${cada100} €`,
    cuota2026: "Quota mínima al mes el 2026",
    cuota2027: "Quota mínima al mes el 2027",
    irpf: (tipo) => `IRPF del 2026 (tipus mitjà ${tipo} %)`,
    partes: ["Per a tu", "Despeses", "Quota", "IRPF"],
    filas: ["Ingressos sense IVA", "Despeses de l'activitat", "Quota d'autònoms de l'any", "IRPF de l'any", "Net a l'any"],
    tramo: (tramo, tipo) => `El teu tram de la quota el 2026 és el ${tramo} de la taula ${tipo}.`,
    tablas: { reducida: "reduïda", general: "general" },
    negativo: "Amb aquestes dades no queda benefici: les despeses, la quota i l'IRPF superen els ingressos.",
  },
};
const t = TEXTOS[idioma];
const resultado = document.getElementById("resultado");

function cifras(items) {
  const lista = elemento("ul", undefined, "cifras");
  for (const [valor, texto] of items) {
    const li = elemento("li");
    li.append(elemento("strong", valor), elemento("span", texto));
    lista.append(li);
  }
  return lista;
}

function calcular() {
  const ingresos = importe("ingresos");
  const gastos = importe("gastos");
  if (ingresos === null || gastos === null) return mostrar(resultado, error(t.error));
  const datos = {
    ingresos,
    gastos,
    modalidad: document.getElementById("modalidad").value,
    cumpleRequisitosArt32: document.getElementById("cliente").checked,
  };
  const r = calcularSueldoNeto({
    ...datos,
    cuotaMensual: null,
    inicioActividad: document.getElementById("inicio").checked,
    comunidad: document.getElementById("comunidad").value,
  });
  const cuota2027 = calcularCuota2027(datos).cuotaMensual;
  const [paraTi, cGastos, cCuota, cIrpf] = t.partes;
  const [fIngresos, fGastos, fCuota, fIrpf, fNeto] = t.filas;
  mostrar(
    resultado,
    r.netoAnual < 0
      ? error(t.negativo)
      : total(t.total, euros.format(r.netoMensual), t.nota(euros.format(r.netoAnual), numero.format(r.porCada100))),
    cifras([
      [euros.format(r.cuotaMensual), t.cuota2026],
      [euros.format(cuota2027), t.cuota2027],
      [euros.format(r.irpf), t.irpf(numero.format(r.tipoMedioIrpf))],
    ]),
    barra([
      { texto: paraTi, valor: r.netoAnual, color: "#2f8f6a" },
      { texto: cGastos, valor: gastos, color: "#8a96a3" },
      { texto: cCuota, valor: r.cuotaAnual, color: "#d08a2e" },
      { texto: cIrpf, valor: r.irpf, color: "#1d5f8f" },
    ]),
    tabla([
      fila([fIngresos, euros.format(ingresos)]),
      fila([fGastos, `−\u00a0${euros.format(gastos)}`]),
      fila([fCuota, `−\u00a0${euros.format(r.cuotaAnual)}`]),
      fila([fIrpf, `−\u00a0${euros.format(r.irpf)}`]),
      fila([fNeto, euros.format(r.netoAnual)], true),
    ]),
    elemento("p", t.tramo(r.tramo, t.tablas[r.tabla]), "nota"),
  );
}

conectar(calcular);
