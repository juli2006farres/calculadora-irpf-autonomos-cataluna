// Cuota de autónomos (RETA) de 2027. Módulo solo de la web: el servidor MCP sigue calculando 2026.
// Fuentes:
// - Bases: Real Decreto-ley 46/2026, art. 3.4 (BOE-A-2026-26373). En 2027 se aplican las tablas de la
//   disposición transitoria primera del Real Decreto-ley 13/2022 para 2025, las mismas bases mínimas que en 2026.
//   La base máxima de los tramos 11 y 12 se actualiza con el tope máximo de 2027, que aún no se ha publicado.
// - Tipos: Ley 31/2022, art. 122.Seis y Once (vigente en 2027 por la disposición adicional segunda del
//   Real Decreto-ley 46/2026): 28,30 + 1,30 + 0,90 + 0,10. MEI de 2027: 1 punto (LGSS, disposición transitoria 43.ª).
// - Gastos de difícil justificación de 2027: 5 %, máximo 2.000 € (Reglamento del IRPF, art. 30.2.4.ª). El 10 % con
//   máximo de 3.000 € de la disposición adicional 67.ª de la Ley del IRPF es solo para 2026.
// - Tarifa plana de 2027: 80 € (Real Decreto-ley 46/2026, art. 3.6).
import { TRAMOS_CUOTA_2026, TIPOS_CUOTA_2026 } from "../cuota/tablas.js";

export const TRAMOS_CUOTA_2027 = TRAMOS_CUOTA_2026.map((tramo) => ({
    ...tramo,
    // null: pendiente del tope máximo de cotización de 2027.
    baseMaxima: tramo.tabla === "general" && tramo.numero >= 11 ? null : tramo.baseMaxima,
}));
export const TIPOS_CUOTA_2027 = { ...TIPOS_CUOTA_2026, mecanismo_equidad_intergeneracional: 1 };
export const TARIFA_PLANA_2027 = 80;
export const DIFICIL_2027 = { porcentaje: 5, limite: 2_000 };
export const DIAS_2027 = 365;
const DEDUCCION_GASTOS_GENERICOS = 7;

// Redondeo al céntimo como en cuota/calculo.js (medios céntimos lejos del cero, sin ruido decimal).
const aCentimos = (valor) => {
    const redondeado = Math.round(Math.abs(Number((valor * 100).toPrecision(15)))) / 100;
    return valor < 0 && redondeado !== 0 ? -redondeado : redondeado;
};
const suma = (tipos) => Number(Object.values(tipos).reduce((a, b) => a + b, 0).toFixed(2));
export const TIPO_TOTAL_2026 = suma(TIPOS_CUOTA_2026);
export const TIPO_TOTAL_2027 = suma(TIPOS_CUOTA_2027);
export const cuota2026 = (base) => aCentimos((base * TIPO_TOTAL_2026) / 100);
export const cuota2027 = (base) => aCentimos((base * TIPO_TOTAL_2027) / 100);

export function buscarTramo2027(rendimientoMensual) {
    const centimos = Math.round(aCentimos(rendimientoMensual) * 100);
    for (const tramo of TRAMOS_CUOTA_2027) {
        const limite = Math.round(tramo.hasta * 100);
        if (tramo.incluyeLimite ? centimos <= limite : centimos < limite) return tramo;
    }
    return TRAMOS_CUOTA_2027[TRAMOS_CUOTA_2027.length - 1];
}

// Igual que la de 2026: el rendimiento que cuenta es el neto del IRPF más las cuotas, menos el 7 %, y como en
// estimación directa simplificada los gastos de difícil justificación se calculan después de restar las cuotas,
// se repite el cálculo hasta que la cuota no cambia.
export function calcularCuota2027(entrada) {
    const aplicaDificil = entrada.modalidad === "directa_simplificada" && !entrada.cumpleRequisitosArt32;
    let cuotaAnual = 0;
    let computable = 0;
    let dificil = 0;
    let tramo = TRAMOS_CUOTA_2027[0];
    for (let vuelta = 0; vuelta < 20; vuelta++) {
        const previo = aCentimos(entrada.ingresos - entrada.gastos - cuotaAnual);
        dificil = aplicaDificil && previo > 0 ? aCentimos(Math.min((previo * DIFICIL_2027.porcentaje) / 100, DIFICIL_2027.limite)) : 0;
        computable = aCentimos(entrada.ingresos - entrada.gastos - dificil);
        const deduccion = Math.max(aCentimos((computable * DEDUCCION_GASTOS_GENERICOS) / 100), 0);
        const mensual = Math.max(((computable - deduccion) / DIAS_2027) * 30, 0);
        tramo = buscarTramo2027(mensual);
        const nueva = aCentimos(cuota2027(tramo.baseMinima) * 12);
        if (nueva === cuotaAnual) break;
        cuotaAnual = nueva;
    }
    const deduccion = Math.max(aCentimos((computable * DEDUCCION_GASTOS_GENERICOS) / 100), 0);
    return {
        gastosDificil: dificil,
        rendimientoComputable: aCentimos(computable),
        deduccion,
        rendimientoMensual: aCentimos(Math.max(((computable - deduccion) / DIAS_2027) * 30, 0)),
        tabla: tramo.tabla,
        tramo: tramo.numero,
        baseMinima: tramo.baseMinima,
        baseMaxima: tramo.baseMaxima,
        cuotaMensual: cuota2027(tramo.baseMinima),
        cuotaMensualMaxima: tramo.baseMaxima === null ? null : cuota2027(tramo.baseMaxima),
        cuotaAnual: aCentimos(cuota2027(tramo.baseMinima) * 12),
        cuotaMismoTramo2026: cuota2026(tramo.baseMinima),
    };
}
