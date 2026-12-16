import { test } from "node:test";
import assert from "node:assert/strict";
import { calcularFactura } from "../factura/calculo.js";
import { calcularModelo130, minoracionPorRendimiento } from "../modelo130/calculo.js";
import { calcularSueldoNeto } from "../sueldo/calculo.js";

test("factura desde la base: 1.000 € con IVA 21 % y retención 15 %", () => {
  assert.deepEqual(calcularFactura({ importe: 1000, modo: "base", tipoIva: 21, tipoRetencion: 15 }), {
    base: 1000, iva: 210, retencion: 150, total: 1060,
  });
});

test("factura a partir de lo que quieres cobrar", () => {
  const r = calcularFactura({ importe: 1060, modo: "cobrar", tipoIva: 21, tipoRetencion: 15 });
  assert.equal(r.base, 1000);
  assert.equal(r.total, 1060);
  const nuevo = calcularFactura({ importe: 500, modo: "cobrar", tipoIva: 21, tipoRetencion: 7 });
  assert.ok(Math.abs(nuevo.total - 500) <= 0.01);
});

test("factura a particular sin retención", () => {
  assert.equal(calcularFactura({ importe: 100, modo: "base", tipoIva: 21, tipoRetencion: 0 }).total, 121);
});

test("minoración del art. 110.3.c en sus límites", () => {
  assert.equal(minoracionPorRendimiento(null), 0);
  assert.equal(minoracionPorRendimiento(-500), 100);
  assert.equal(minoracionPorRendimiento(9000), 100);
  assert.equal(minoracionPorRendimiento(9000.01), 75);
  assert.equal(minoracionPorRendimiento(10000), 75);
  assert.equal(minoracionPorRendimiento(11000), 50);
  assert.equal(minoracionPorRendimiento(12000), 25);
  assert.equal(minoracionPorRendimiento(12000.01), 0);
});

test("modelo 130 acumulado en simplificada sin retenciones", () => {
  const t = { ingresos: 10000, gastos: 2000, retenciones: 0 };
  const r = calcularModelo130({ trimestres: [t, t, t, t], modalidad: "directa_simplificada", minoracion: 0 });
  // T1: 8.000 − 5 % = 7.600 → 1.520. T2: 16.000 − 800 = 15.200 → 3.040 − 1.520.
  assert.equal(r[0].a_ingresar, 1520);
  assert.equal(r[1].pagos_anteriores, 1520);
  assert.equal(r[1].a_ingresar, 1520);
  // T3: 24.000 − 1.200 = 22.800 → 4.560 − 3.040. T4 de 2026 (Real Decreto-ley 43/2026): 10 % de 32.000,
  // con el máximo de 3.000 € → 29.000 → 5.800 − 4.560.
  assert.equal(r[2].a_ingresar, 1520);
  assert.equal(r[3].dificil, 3000);
  assert.equal(r[3].a_ingresar, 1240);
});

test("modelo 130: el límite de difícil justificación es anual (2.000 € hasta el 3T y 3.000 € en el 4T)", () => {
  const t = { ingresos: 20000, gastos: 0, retenciones: 0 };
  const r = calcularModelo130({ trimestres: [t, t, t, t], modalidad: "directa_simplificada", minoracion: 0 });
  assert.equal(r[0].dificil, 1000);
  assert.equal(r[1].dificil, 2000);
  assert.equal(r[2].dificil, 2000);
  assert.equal(r[3].dificil, 3000);
  assert.equal(calcularModelo130({ trimestres: [t], modalidad: "directa_normal", minoracion: 0 })[0].dificil, 0);
});

test("modelo 130 de un profesional con retenciones", () => {
  const t = { ingresos: 10000, gastos: 2000, retenciones: 1500 };
  const r = calcularModelo130({ trimestres: [t, t], modalidad: "directa_simplificada", minoracion: 0 });
  assert.equal(r[0].a_ingresar, 20);
  // T2: 3.040 − 20 − 3.000 = 20.
  assert.equal(r[1].a_ingresar, 20);
});

test("modelo 130: un trimestre con pérdidas no se arrastra dos veces", () => {
  const r = calcularModelo130({
    trimestres: [
      { ingresos: 1000, gastos: 3000, retenciones: 0 },
      { ingresos: 10000, gastos: 0, retenciones: 0 },
    ],
    modalidad: "directa_normal",
    minoracion: 0,
  });
  assert.equal(r[0].casilla_07, 0);
  assert.equal(r[0].a_ingresar, 0);
  // Acumulado: 11.000 − 3.000 = 8.000 → 1.600.
  assert.equal(r[1].a_ingresar, 1600);
});

test("modelo 130: la minoración sobrante pasa al trimestre siguiente, pero no del cuarto", () => {
  const r = calcularModelo130({
    trimestres: [
      { ingresos: 200, gastos: 0, retenciones: 0 },
      { ingresos: 1000, gastos: 0, retenciones: 0 },
      { ingresos: 0, gastos: 0, retenciones: 0 },
      { ingresos: 0, gastos: 0, retenciones: 0 },
    ],
    modalidad: "directa_normal",
    minoracion: 100,
  });
  assert.equal(r[0].resultado, -60); // 40 − 100
  assert.equal(r[1].negativos_anteriores, 60); // 200 − 100 = 100, menos 60 pendientes
  assert.equal(r[1].a_ingresar, 40);
  assert.equal(r[3].resultado, -100);
});

test("sueldo neto con el ejemplo de 40.000 € y 5.000 € de gastos", () => {
  const r = calcularSueldoNeto({
    ingresos: 40000, gastos: 5000, cuotaMensual: null,
    modalidad: "directa_simplificada", cumpleRequisitosArt32: false, inicioActividad: false,
  });
  assert.equal(r.tramo, 7);
  assert.equal(r.cuotaMensual, 427.21);
  assert.equal(r.netoAnual, Math.round((40000 - 5000 - r.cuotaAnual - r.irpf) * 100) / 100);
  assert.ok(r.netoMensual > 1500 && r.netoMensual < 2500);
});

test("sueldo neto con una cuota indicada por el usuario", () => {
  const r = calcularSueldoNeto({
    ingresos: 30000, gastos: 0, cuotaMensual: 100,
    modalidad: "directa_normal", cumpleRequisitosArt32: false, inicioActividad: false,
  });
  assert.equal(r.cuotaAnual, 1200);
});

import { calcularIva } from "../iva/calculo.js";
import { facturacionParaNeto } from "../objetivo/calculo.js";

test("añadir IVA del 21 %", () => {
  assert.deepEqual(calcularIva({ importe: 100, modo: "anadir", tipo: 21 }), { base: 100, iva: 21, total: 121 });
});

test("quitar IVA: base e IVA suman siempre el precio", () => {
  assert.deepEqual(calcularIva({ importe: 121, modo: "quitar", tipo: 21 }), { base: 100, iva: 21, total: 121 });
  for (const importe of [9.99, 1, 0.05, 333.33, 12345.67]) {
    for (const tipo of [21, 10, 4]) {
      const r = calcularIva({ importe, modo: "quitar", tipo });
      assert.equal(Math.round((r.base + r.iva) * 100), Math.round(importe * 100));
    }
  }
});

test("cuánto facturar: es la inversa del sueldo neto", () => {
  const datos = { gastos: 5000, modalidad: "directa_simplificada", cumpleRequisitosArt32: false, inicioActividad: false };
  // Con 40.000 € y 5.000 € de gastos quedan 2.054,63 € al mes en 2026 (calculado aparte, con el 10 % de
  // difícil justificación y su máximo de 3.000 €).
  assert.equal(calcularSueldoNeto({ ingresos: 40000, cuotaMensual: null, ...datos }).netoMensual, 2054.63);
  const r = facturacionParaNeto({ netoMensual: 2054.63, ...datos });
  assert.ok(Math.abs(r.ingresos - 40000) < 5, `facturación ${r.ingresos}`);
  assert.ok(r.netoMensual >= 2054.63);
  // Un euro menos de facturación ya no llega al objetivo (un céntimo puede no notarse al redondear).
  const menos = calcularSueldoNeto({ ingresos: r.ingresos - 1, cuotaMensual: null, ...datos });
  assert.ok(menos.netoAnual < 2054.63 * 12);
});

test("cuánto facturar da el mínimo aunque al subir de tramo de cuota baje el neto", () => {
  // Con 27.400 € ya se paga la cuota del tramo siguiente y queda menos neto que con 26.951,55 €.
  const datos = { gastos: 3000, modalidad: "directa_simplificada", cumpleRequisitosArt32: false, inicioActividad: false };
  const r = facturacionParaNeto({ netoMensual: 1465, ...datos });
  assert.equal(r.ingresos, 26951.55);
  const neto = (ingresos) => calcularSueldoNeto({ ingresos, cuotaMensual: null, ...datos }).netoAnual;
  assert.ok(neto(26951.54) < 1465 * 12);
  assert.ok(neto(27400) < 1465 * 12);
  for (let x = 3000; x < r.ingresos; x += 1) assert.ok(neto(x) < 1465 * 12, `con ${x} € ya llega`);
});

test("cuánto facturar no se atasca cuando el cambio de tramo cae justo en un céntimo", () => {
  // Con estos datos la cuota cambia justo a partir de 19.564,94 €, y 19564.94 * 100 no da un número exacto.
  const r = facturacionParaNeto({ netoMensual: 3340.28, gastos: 3195, modalidad: "directa_simplificada", cumpleRequisitosArt32: false, inicioActividad: false, comunidad: "andalucia" });
  assert.equal(r.ingresos, 63006.85);
});

test("cuánto facturar con objetivo cero o imposible", () => {
  const datos = { gastos: 0, modalidad: "directa_normal", cumpleRequisitosArt32: false, inicioActividad: false };
  assert.ok(facturacionParaNeto({ netoMensual: 0, ...datos }).ingresos > 0);
  assert.equal(facturacionParaNeto({ netoMensual: 9_000_000, ...datos }), null);
});

test("sueldo neto en otra comunidad: Madrid paga menos IRPF que Cataluña", () => {
  const datos = { ingresos: 40000, gastos: 5000, cuotaMensual: null, modalidad: "directa_simplificada", cumpleRequisitosArt32: false, inicioActividad: false };
  const cat = calcularSueldoNeto({ ...datos, comunidad: "cataluna" });
  const mad = calcularSueldoNeto({ ...datos, comunidad: "madrid" });
  assert.equal(cat.irpf, calcularSueldoNeto(datos).irpf);
  assert.ok(mad.irpf < cat.irpf);
  assert.ok(mad.netoMensual > cat.netoMensual);
});

import { calcularTarifaPlana, rendimientoParaSmi, SMI_ANUAL, TARIFA_PLANA_2026 } from "../tarifa/calculo.js";

test("tarifa plana: 88,64 € frente a la cuota normal de 427,21 €", () => {
  const r = calcularTarifaPlana({ ingresos: 40000, gastos: 5000, modalidad: "directa_simplificada", cumpleRequisitosArt32: false });
  assert.equal(TARIFA_PLANA_2026.total, TARIFA_PLANA_2026.cuotaReducida + TARIFA_PLANA_2026.mei);
  assert.equal(r.tarifaMensual, 88.64);
  assert.equal(r.cuotaNormalMensual, 427.21);
  assert.equal(r.ahorroMensual, 338.57);
  assert.equal(r.mesesIniciales, 12);
  assert.equal(r.pagadoPeriodoInicial, 1063.68);
  assert.equal(r.ahorroPeriodoInicial, 4062.84);
  // 2026: el 10 % de 33.936,32 supera el máximo, así que 35.000 - 3.000 = 32.000; menos el 7 % = 29.760, por encima del SMI.
  assert.equal(r.rendimientoParaSmi, 29760);
  assert.equal(r.prorroga[2026].cumple, false);
  assert.equal(r.prorroga[2027].cumple, false);
});

test("tarifa plana: con rendimientos bajos se puede alargar", () => {
  const r = calcularTarifaPlana({ ingresos: 18000, gastos: 3000, modalidad: "directa_simplificada", cumpleRequisitosArt32: false });
  // 15.000 - 10 % de 13.936,32 = 13.606,37; menos el 7 % = 12.653,92.
  assert.equal(r.rendimientoParaSmi, 12653.92);
  assert.equal(r.prorroga[2026].cumple, true);
  assert.equal(r.prorroga[2027].cumple, true);
  assert.equal(r.ahorroProrroga, Math.round(r.ahorroMensual * 12 * 100) / 100);
});

test("tarifa plana: entre los dos SMI solo se puede alargar en 2027", () => {
  // Directa normal, sin difícil justificación: 19.000 x 0,93 = 17.670, entre 17.094 y 18.004.
  const r = calcularTarifaPlana({ ingresos: 19000, gastos: 0, modalidad: "directa_normal", cumpleRequisitosArt32: false });
  assert.equal(r.rendimientoParaSmi, 17670);
  assert.equal(r.prorroga[2026].cumple, false);
  assert.equal(r.prorroga[2027].cumple, true);
  assert.equal(SMI_ANUAL[2026], 1221 * 14);
  assert.equal(SMI_ANUAL[2027], 1286 * 14);
});

test("tarifa plana: casos especiales con 24 meses y sin cifra de prórroga", () => {
  const r = calcularTarifaPlana({ ingresos: 30000, gastos: 4000, modalidad: "directa_simplificada", cumpleRequisitosArt32: false, especial: true });
  assert.equal(r.mesesIniciales, 24);
  assert.equal(r.mesesProrroga, 36);
  assert.equal(r.pagadoPeriodoInicial, 2127.36);
  assert.equal(r.ahorroProrroga, null);
  assert.equal(r.ahorroPeriodoInicial, Math.round(r.ahorroMensual * 24 * 100) / 100);
});

test("tarifa plana: el SMI se compara con un rendimiento que nunca es negativo", () => {
  assert.equal(rendimientoParaSmi({ ingresos: 0, gastos: 5000, modalidad: "directa_simplificada", cumpleRequisitosArt32: false }), 0);
  const r = calcularTarifaPlana({ ingresos: 0, gastos: 0, modalidad: "directa_simplificada", cumpleRequisitosArt32: false });
  assert.ok(r.ahorroMensual > 0);
});

import { calcularRegularizacion, CUOTA_MAXIMA_2026, CUOTA_MINIMA_2026 } from "../regularizacion/calculo.js";

test("regularización: con la cuota mínima del tramo 1 y rendimientos del tramo 5 se paga la diferencia", () => {
  // 30.000 - 3.000 - 3.594,72 de cuotas = 23.405,28; 10 % de difícil justificación = 2.340,53.
  // Computable: 27.000 - 2.340,53 = 24.659,47; menos el 7 % = 22.933,31; entre 365 días y por 30 = 1.884,93
  // → tramo 5 de la general (art. 46.2, regla 2.ª, del RD 2064/1995).
  const r = calcularRegularizacion({ ingresos: 30000, gastos: 3000, cuotaMensual: 299.56, meses: 12, modalidad: "directa_simplificada", cumpleRequisitosArt32: false });
  assert.equal(r.rendimientoMensual, 1884.93);
  assert.equal(r.tabla, "general");
  assert.equal(r.tramo, 5);
  assert.equal(r.cuotaMinima, 380.88);
  assert.equal(r.cuotaMaxima, 639.45);
  assert.equal(r.resultado, "pagar");
  assert.equal(r.diferenciaMensual, 81.32);
  assert.equal(r.importe, 975.84);
});

test("regularización: por encima de la máxima del tramo real se devuelve el exceso", () => {
  // Directa normal: 12.000 × 0,93 = 11.160; entre 365 días y por 30 = 917,26 € → tramo 3 de la reducida.
  const datos = { ingresos: 15000, gastos: 3000, meses: 12, modalidad: "directa_normal", cumpleRequisitosArt32: false };
  const r = calcularRegularizacion({ ...datos, cuotaMensual: 500 });
  assert.equal(r.rendimientoMensual, 917.26);
  assert.equal(r.tabla, "reducida");
  assert.equal(r.tramo, 3);
  assert.equal(r.cuotaMinima, 267.65);
  assert.equal(r.cuotaMaxima, 367.51);
  assert.equal(r.resultado, "devolver");
  assert.equal(r.importe, 1589.88);
  // Entre la mínima y la máxima no cambia nada.
  const n = calcularRegularizacion({ ...datos, cuotaMensual: 300 });
  assert.equal(n.resultado, "nada");
  assert.equal(n.importe, 0);
});

test("regularización: el promedio usa los días de alta, no los meses", () => {
  // 6 meses ≈ 182,5 días: 11.160 / 182,5 × 30 = 1.834,52 € → tramo 4 de la general (mínima 360,29 €).
  // Entre 6 meses habrían salido 1.860 € y el tramo 5: era el error.
  const r = calcularRegularizacion({ ingresos: 15000, gastos: 3000, cuotaMensual: 300, meses: 6, modalidad: "directa_normal", cumpleRequisitosArt32: false });
  assert.equal(r.rendimientoMensual, 1834.52);
  assert.equal(r.tramo, 4);
  assert.equal(r.importe, Math.round((360.29 - 300) * 6 * 100) / 100);
  assert.equal(CUOTA_MINIMA_2026, 205.88);
  assert.equal(CUOTA_MAXIMA_2026, 1606.88);
});

// ---- Novedades de 2027 (Real Decreto-ley 43/2026)
import { calcularModelo130En2027, diasActividad2025 } from "../modelo130-2027/calculo.js";
import { calcularIvaAnual2027, diasActividad2026 } from "../iva-anual/calculo.js";

const base130 = { metodo: "directa", inicio: "antes", cifraNegocios: 30000, cuotaDiferencial: -600, pagosFraccionados: 400, profesionalRetenciones70: false };

test("130 en 2027: dispensa si la cifra es inferior a 85.000 € y lo devuelto cubre los pagos", () => {
  const r = calcularModelo130En2027(base130);
  assert.equal(r.caso, "dispensa");
  assert.equal(r.porcentaje, null);
  // Igual al límite: lo devuelto igual a los pagos también cuenta.
  assert.equal(calcularModelo130En2027({ ...base130, cuotaDiferencial: -400 }).caso, "dispensa");
  // Sin pagos y a devolver: también (la condición es «igual o superior» a 0).
  assert.equal(calcularModelo130En2027({ ...base130, pagosFraccionados: 0, cuotaDiferencial: -1 }).caso, "dispensa");
});

test("130 en 2027: sin dispensa si lo devuelto no cubre los pagos, si sale a pagar o si la cifra llega a 85.000 €", () => {
  const poco = calcularModelo130En2027({ ...base130, cuotaDiferencial: -399.99 });
  assert.equal(poco.caso, "presenta");
  assert.equal(poco.porcentaje, 19);
  assert.equal(poco.puedeDomiciliar, true);
  assert.equal(calcularModelo130En2027({ ...base130, cuotaDiferencial: 100 }).caso, "presenta");
  assert.equal(calcularModelo130En2027({ ...base130, cuotaDiferencial: 0 }).caso, "presenta");
  const justo = calcularModelo130En2027({ ...base130, cifraNegocios: 85000 });
  assert.equal(justo.caso, "presenta");
  assert.equal(justo.puedeDomiciliar, true);
  assert.equal(calcularModelo130En2027({ ...base130, cifraNegocios: 84999.99 }).caso, "dispensa");
});

test("130 en 2027: 19 % por debajo de 250.000 € y 20 % desde 250.000 €", () => {
  const sin = { ...base130, cuotaDiferencial: 500 };
  assert.equal(calcularModelo130En2027({ ...sin, cifraNegocios: 249999.99 }).porcentaje, 19);
  const alto = calcularModelo130En2027({ ...sin, cifraNegocios: 250000 });
  assert.equal(alto.porcentaje, 20);
  assert.equal(alto.puedeDomiciliar, false);
});

test("130 en 2027: pago domiciliado = 25 % del rendimiento de 2025 por la suma de tipos medios", () => {
  const r = calcularModelo130En2027({ ...base130, cifraNegocios: 120000, rendimientoNeto: 40000, tipoMedioEstatal: 9.5, tipoMedioAutonomico: 10.25 });
  assert.equal(r.caso, "presenta");
  assert.equal(r.puedeDomiciliar, true);
  assert.equal(r.tipoMedio, 19.75);
  assert.equal(r.pagoDomiciliado, 1975); // 40.000 × 19,75 % ÷ 4
  // Sin pagos fraccionados en 2025 no se puede domiciliar.
  assert.equal(calcularModelo130En2027({ ...base130, cifraNegocios: 120000, pagosFraccionados: 0 }).puedeDomiciliar, false);
});

test("130 en 2027: si empezó en 2025 la cifra se eleva al año por días", () => {
  assert.equal(diasActividad2025("2025-01-01"), 365);
  assert.equal(diasActividad2025("2025-07-01"), 184);
  assert.equal(diasActividad2025("2025-12-31"), 1);
  assert.equal(diasActividad2025("2025-02-30"), null);
  assert.equal(diasActividad2025("2024-05-01"), null);
  const r = calcularModelo130En2027({ ...base130, inicio: "2025", fechaInicio: "2025-07-01", cifraNegocios: 50000 });
  assert.equal(r.cifraAnual, 99184.78); // 50.000 × 365 ÷ 184
  assert.equal(r.caso, "presenta");
});

test("130 en 2027: casos sin cálculo", () => {
  assert.equal(calcularModelo130En2027({ ...base130, metodo: "objetiva" }).caso, "objetiva");
  assert.equal(calcularModelo130En2027({ ...base130, metodo: "agraria" }).caso, "agraria");
  assert.equal(calcularModelo130En2027({ ...base130, profesionalRetenciones70: true }).caso, "retenciones_70");
  assert.equal(calcularModelo130En2027({ ...base130, inicio: "despues", profesionalRetenciones70: true }).caso, "retenciones_70");
  assert.deepEqual(calcularModelo130En2027({ ...base130, inicio: "despues" }), { caso: "sin_actividad_2025", porcentaje: 19 });
});

const baseIva = { titular: "persona", inicio: "antes", volumen: 40000, regimen: "general", ivaRepercutido: 8400, ivaSoportado: 2400 };

test("IVA anual 2027: pagos a cuenta de la cuarta parte del IVA de 2026 y el resto en enero", () => {
  const r = calcularIvaAnual2027(baseIva);
  assert.equal(r.caso, "puede");
  assert.equal(r.cuotaReferencia, 6000);
  assert.equal(r.pagoACuenta, 1500);
  assert.equal(r.enero, 1500);
  const menos = calcularIvaAnual2027({ ...baseIva, ivaPrevisto2027: 3000 });
  assert.equal(menos.enero, -1500); // a devolver o compensar
  const centimos = calcularIvaAnual2027({ ...baseIva, ivaRepercutido: 1000.01, ivaSoportado: 0 });
  assert.equal(centimos.pagoACuenta, 250);
});

test("IVA anual 2027: límite de 85.000 € (incluido) y elevación al año", () => {
  assert.equal(calcularIvaAnual2027({ ...baseIva, volumen: 85000 }).caso, "puede");
  assert.equal(calcularIvaAnual2027({ ...baseIva, volumen: 85000.01 }).caso, "supera");
  assert.equal(diasActividad2026("2026-10-01"), 92);
  const r = calcularIvaAnual2027({ ...baseIva, inicio: "2026", fechaInicio: "2026-10-01", volumen: 25000 });
  assert.equal(r.caso, "supera");
  assert.equal(r.volumenAnual, 99184.78); // 25.000 × 365 ÷ 92
});

test("IVA anual 2027: pagos cero si el IVA de 2026 no sale a pagar o si se empieza en 2027", () => {
  assert.equal(calcularIvaAnual2027({ ...baseIva, ivaRepercutido: 1000, ivaSoportado: 1500 }).pagoACuenta, 0);
  assert.equal(calcularIvaAnual2027({ ...baseIva, ivaRepercutido: 1000, ivaSoportado: 1000 }).pagoACuenta, 0);
  const nuevo = calcularIvaAnual2027({ ...baseIva, inicio: "2027", ivaPrevisto2027: 2000 });
  assert.equal(nuevo.pagoACuenta, 0);
  assert.equal(nuevo.enero, 2000);
  assert.equal(calcularIvaAnual2027({ ...baseIva, inicio: "2027" }).enero, null);
});

test("IVA anual 2027: sociedades y recargo de equivalencia", () => {
  assert.equal(calcularIvaAnual2027({ ...baseIva, titular: "sociedad" }).caso, "sociedad");
  assert.equal(calcularIvaAnual2027({ ...baseIva, regimen: "recargo" }).caso, "recargo");
  assert.equal(calcularIvaAnual2027({ ...baseIva, titular: "atribucion_fisicas" }).caso, "puede");
});

// ---------------------------------------------------------------- Rendimiento neto y ejemplos de las guías
import { calcularRendimientoNeto } from "../rendimiento/calculo.js";
import { calcularCuota } from "../cuota/calculo.js";
import { calcularModelo303 } from "../modelo303/calculo.js";

const baseRendimiento = { cuotaMensual: null, modalidad: "directa_simplificada", cumpleRequisitosArt32: false, inicioActividad: false };

test("rendimiento neto: ejemplo publicado de 40.000 € con 5.000 € de gastos", () => {
  const r = calcularRendimientoNeto({ ...baseRendimiento, ingresos: 40000, gastos: 5000 });
  assert.equal(r.cuotaMensual, 427.21);
  assert.equal(r.cuotaAnual, 5126.52);
  assert.equal(r.rendimientoPrevio, 29873.48);
  assert.equal(r.dificilJustificacion, 2987.35);
  assert.equal(r.rendimientoNeto, 26886.13);
  assert.equal(r.computableCuota, 32012.65);
  assert.equal(r.deduccionGenericos, 2240.89);
  assert.equal(r.rendimientoParaCuota, 29771.76);
  assert.equal(r.mensualCuota, 2446.99);
  assert.equal(r.tramo, 7);
  assert.equal(r.tabla, "general");
});

test("rendimiento neto: tope de 3.000 € de difícil justificación y modalidad normal", () => {
  assert.equal(calcularRendimientoNeto({ ...baseRendimiento, ingresos: 40000, gastos: 5000, cuotaMensual: 88.64 }).dificilJustificacion, 3000);
  const normal = calcularRendimientoNeto({ ...baseRendimiento, ingresos: 60000, gastos: 8000, modalidad: "directa_normal" });
  assert.equal(normal.dificilJustificacion, 0);
  assert.equal(normal.rendimientoNeto, 45947.08);
});

test("rendimiento neto: reducciones del art. 32", () => {
  const bajos = calcularRendimientoNeto({ ...baseRendimiento, ingresos: 12000, gastos: 2000 });
  assert.equal(bajos.reduccionArt32, 1620);
  assert.equal(bajos.rendimientoReducido, 4934.12);
  const dependiente = calcularRendimientoNeto({ ...baseRendimiento, ingresos: 20000, gastos: 2000, cumpleRequisitosArt32: true });
  assert.equal(dependiente.dificilJustificacion, 0);
  assert.equal(dependiente.reduccionArt32, 8132.4);
  const inicio = calcularRendimientoNeto({ ...baseRendimiento, ingresos: 25000, gastos: 3000, inicioActividad: true });
  assert.equal(inicio.reduccionInicio, 3306.28);
  // Las reducciones no cambian el rendimiento de la Seguridad Social.
  assert.equal(inicio.rendimientoParaCuota, calcularRendimientoNeto({ ...baseRendimiento, ingresos: 25000, gastos: 3000 }).rendimientoParaCuota);
});

test("rendimiento neto: sin beneficio, tramo 1 de la tabla reducida", () => {
  const r = calcularRendimientoNeto({ ...baseRendimiento, ingresos: 1000, gastos: 5000 });
  assert.ok(r.rendimientoNeto < 0);
  assert.equal(r.rendimientoParaCuota, 0);
  assert.equal(r.tramo, 1);
  assert.equal(r.tabla, "reducida");
});

test("rendimiento neto: el tramo coincide con la calculadora de cuota en 369 casos", () => {
  for (let ingresos = 0; ingresos <= 150000; ingresos += 5000) {
    for (const gastos of [0, 2500, 9000, 30000]) {
      for (const [modalidad, cumpleRequisitosArt32] of [["directa_simplificada", false], ["directa_normal", false], ["directa_simplificada", true]]) {
        if (ingresos === 0 && gastos === 0) continue;
        const r = calcularRendimientoNeto({ ingresos, gastos, cuotaMensual: null, modalidad, cumpleRequisitosArt32, inicioActividad: false });
        const c = calcularCuota({ ingresos, gastos, modalidad, cumpleRequisitosArt32 });
        assert.equal(r.tramo, c.tramo, `${ingresos} ${gastos} ${modalidad}`);
        assert.equal(r.tabla, c.tabla);
        assert.equal(r.mensualCuota, c.rendimiento_mensual);
        assert.equal(r.cuotaAnual, c.cuota_anual_minima);
      }
    }
  }
});

test("guía del modelo 130: ejemplo de los cuatro trimestres de 2026", () => {
  const q = { ingresos: 10000, gastos: 2500, retenciones: 450 };
  const r = calcularModelo130({ trimestres: [q, q, q, q], modalidad: "directa_simplificada", minoracion: 0 });
  const publicado = [[7125, 1425, 0, 450, 975], [14250, 2850, 975, 900, 975], [21375, 4275, 1950, 1350, 975], [27000, 5400, 2925, 1800, 675]];
  r.forEach((t, i) => {
    assert.deepEqual([t.rendimiento, t.pago_bruto, t.pagos_anteriores, t.retenciones, t.casilla_07], publicado[i]);
    assert.equal(t.a_ingresar, publicado[i][4]);
  });
  assert.equal(r[3].ingresos, 40000);
  assert.equal(r[3].gastos, 13000);
  assert.equal(r[3].dificil, 3000);
});

test("guía del modelo 303: ejemplo del cuarto trimestre de 2026", () => {
  const r = calcularModelo303({ trimestre: 4, ventas: { 21: 12000, 10: 0, 4: 0 }, gastos: { 21: 2800, 10: 0, 4: 0 }, compensarAnteriores: 150 });
  assert.deepEqual([r.casilla_27, r.casilla_45, r.casilla_46, r.casilla_110, r.casilla_78, r.casilla_87, r.casilla_71], [2520, 588, 1932, 150, 150, 0, 1782]);
  assert.equal(r.situacion, "a_ingresar");
});

// Cuota de 2027: mismas bases mínimas que en 2026 (RDL 46/2026, art. 3.4) y tipo del 31,6 % (MEI de 1 punto).
import { calcularCuota2027, TRAMOS_CUOTA_2027, TIPO_TOTAL_2027, cuota2027 } from "../cuota2027/calculo.js";

test("cuota 2027: tipo total del 31,6 % y cuotas mínimas de los extremos", () => {
  assert.equal(TIPO_TOTAL_2027, 31.6);
  assert.equal(TRAMOS_CUOTA_2027.length, 15);
  assert.equal(cuota2027(653.59), 206.53);
  assert.equal(cuota2027(950.98), 300.51);
  assert.equal(cuota2027(1928.1), 609.28);
  assert.equal(TRAMOS_CUOTA_2027[14].baseMaxima, null);
});

test("cuota 2027 con 40.000 € de ingresos y 5.000 € de gastos", () => {
  const r = calcularCuota2027({ ingresos: 40000, gastos: 5000, modalidad: "directa_simplificada", cumpleRequisitosArt32: false });
  // Difícil justificación de 2027: 5 % con un máximo de 2.000 € (RIRPF, art. 30.2.4.ª).
  assert.equal(r.gastosDificil, 1492.86);
  assert.equal(r.tramo, 7);
  assert.equal(r.cuotaMensual, 428.56);
  assert.equal(r.cuotaMismoTramo2026, 427.21);
});
