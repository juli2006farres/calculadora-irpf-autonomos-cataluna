import { TABLAS } from "../irpf/tablas.js";
import { DEDUCCION_GASTOS_GENERICOS, TIPOS_CUOTA_2026, TRAMOS_CUOTA_2026 } from "./tablas.js";
// Redondeo al céntimo con los medios céntimos lejos del cero, como se redondean los importes fiscales.
// toPrecision(15) quita el ruido de los decimales del ordenador: 14.317,30 × 15 % da 2.147,594999…
// y debe redondear a 2.147,60, no a 2.147,59.
const aCentimos = (valor) => {
    const redondeado = Math.round(Math.abs(Number((valor * 100).toPrecision(15)))) / 100;
    return valor < 0 && redondeado !== 0 ? -redondeado : redondeado;
};
export const TIPO_TOTAL = Object.values(TIPOS_CUOTA_2026).reduce((suma, tipo) => suma + tipo, 0);
// Busca el tramo por el rendimiento mensual. Se compara en céntimos para que
// 1.166,70 caiga en el tramo correcto sin errores de redondeo.
export function buscarTramo(rendimientoMensual) {
    const centimos = Math.round(aCentimos(rendimientoMensual) * 100);
    for (const tramo of TRAMOS_CUOTA_2026) {
        const limite = Math.round(tramo.hasta * 100);
        if (tramo.incluyeLimite ? centimos <= limite : centimos < limite)
            return tramo;
    }
    return TRAMOS_CUOTA_2026[TRAMOS_CUOTA_2026.length - 1];
}
const cuotaDe = (base) => aCentimos((base * TIPO_TOTAL) / 100);
// Promedio mensual de los rendimientos (arts. 44.2.a y 46.2, regla 2.ª, del Reglamento general de
// cotización, RD 2064/1995): el rendimiento anual, ya restada la deducción por gastos genéricos, se
// divide entre los días naturales de alta y se multiplica por 30. Con el año 2026 entero, 365 días.
export const DIAS_2026 = 365;
// Deducción del 7 % por gastos genéricos (art. 308.1.c LGSS), al céntimo. Con rendimiento negativo es cero.
export const deduccionGenericos = (computable) => Math.max(aCentimos((computable * DEDUCCION_GASTOS_GENERICOS) / 100), 0);
export const promedioMensual = (rendimientoAnual, dias = DIAS_2026) => (rendimientoAnual / dias) * 30;
// Las cuotas son de 2026: los rendimientos se calculan con las reglas del IRPF de 2026.
const DIFICIL = TABLAS[2026];
// El rendimiento que cuenta para la cuota es el rendimiento neto fiscal más las propias
// cuotas (art. 308 LGSS), así que no depende de ellas, salvo por un detalle: en estimación
// directa simplificada, los gastos de difícil justificación (en 2026, 10 % con un máximo de 3.000 €,
// los mismos del IRPF de ese año) se calculan después de restar las cuotas. Por eso se repite el
// cálculo hasta que la cuota no cambia.
export function calcularCuota(entrada) {
    const aplicaDificil = entrada.modalidad === "directa_simplificada" && !entrada.cumpleRequisitosArt32;
    let cuotaAnual = 0;
    let computable = 0;
    let tramo = TRAMOS_CUOTA_2026[0];
    for (let vuelta = 0; vuelta < 20; vuelta++) {
        const previo = aCentimos(entrada.ingresos - entrada.gastos - cuotaAnual);
        const dificil = aplicaDificil && previo > 0 ? aCentimos(Math.min((previo * DIFICIL.porcentajeGastosDificilJustificacion) / 100, DIFICIL.limiteGastosDificilJustificacion)) : 0;
        computable = aCentimos(entrada.ingresos - entrada.gastos - dificil);
        const mensual = Math.max(promedioMensual(computable - deduccionGenericos(computable)), 0);
        tramo = buscarTramo(mensual);
        const nueva = cuotaDe(tramo.baseMinima) * 12;
        if (nueva === cuotaAnual)
            break;
        cuotaAnual = nueva;
    }
    const deduccion = deduccionGenericos(computable);
    return {
        rendimiento_computable_anual: aCentimos(computable),
        deduccion_gastos_genericos: aCentimos(deduccion),
        rendimiento_mensual: aCentimos(Math.max(promedioMensual(computable - deduccion), 0)),
        tabla: tramo.tabla,
        tramo: tramo.numero,
        base_minima: tramo.baseMinima,
        base_maxima: tramo.baseMaxima,
        tipo_total_porcentaje: aCentimos(TIPO_TOTAL),
        cuota_mensual_minima: cuotaDe(tramo.baseMinima),
        cuota_mensual_maxima: cuotaDe(tramo.baseMaxima),
        cuota_anual_minima: aCentimos(cuotaDe(tramo.baseMinima) * 12),
    };
}
//# sourceMappingURL=calculo.js.map