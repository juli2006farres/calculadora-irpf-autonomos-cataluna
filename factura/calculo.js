// Cálculo de una factura de autónomo: base imponible, IVA y retención de IRPF.
// Tipos de IVA: art. 90 y 91 de la Ley del IVA. Retención de profesionales:
// art. 95.1 del Reglamento del IRPF (15 % general y 7 % en el año de inicio y los dos siguientes).
// La web de calculadoras usa una copia de la compilación de este archivo.
export const TIPOS_IVA = [21, 10, 4, 0];
export const TIPOS_RETENCION = [15, 7, 0];
// Redondeo al céntimo con los medios céntimos lejos del cero, como se redondean los importes fiscales.
// toPrecision(15) quita el ruido de los decimales del ordenador: 14.317,30 × 15 % da 2.147,594999…
// y debe redondear a 2.147,60, no a 2.147,59.
const aCentimos = (valor) => {
    const redondeado = Math.round(Math.abs(Number((valor * 100).toPrecision(15)))) / 100;
    return valor < 0 && redondeado !== 0 ? -redondeado : redondeado;
};
// modo "base": el importe es la base imponible (el precio sin IVA).
// modo "cobrar": el importe es lo que se quiere recibir, y se calcula la base.
// En "cobrar", el IVA y la retención se redondean por separado, así que la base redondeada puede dar un
// total un céntimo distinto del pedido (3,45 € con el 21 % y el 15 % daría 3,44 €). Si una base de los
// céntimos de al lado da el total exacto, se usa esa; si ninguna lo da, se queda la más próxima.
export function calcularFactura({ importe, modo, tipoIva, tipoRetencion }) {
    const desglose = (base) => {
        const iva = aCentimos((base * tipoIva) / 100);
        const retencion = aCentimos((base * tipoRetencion) / 100);
        return { base, iva, retencion, total: aCentimos(base + iva - retencion) };
    };
    if (modo !== "cobrar")
        return desglose(aCentimos(importe));
    const objetivo = aCentimos(importe);
    const aproximada = aCentimos(importe / (1 + (tipoIva - tipoRetencion) / 100));
    for (const paso of [0, -1, 1, -2, 2]) {
        const candidata = desglose(Math.max(aCentimos(aproximada + paso / 100), 0));
        if (candidata.total === objetivo)
            return candidata;
    }
    return desglose(aproximada);
}
//# sourceMappingURL=calculo.js.map