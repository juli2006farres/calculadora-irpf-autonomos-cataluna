// Añadir o quitar el IVA de un precio. Tipos: art. 90 y 91 de la Ley del IVA.
export const TIPOS_IVA_PRECIO = [21, 10, 4];

// Redondeo al céntimo con los medios céntimos lejos del cero, como se redondean los importes fiscales.
// toPrecision(15) quita el ruido de los decimales del ordenador: 14.317,30 × 15 % da 2.147,594999…
// y debe redondear a 2.147,60, no a 2.147,59.
const aCentimos = (valor) => {
  const redondeado = Math.round(Math.abs(Number((valor * 100).toPrecision(15)))) / 100;
  return valor < 0 && redondeado !== 0 ? -redondeado : redondeado;
};

// modo "anadir": el importe es la base (sin IVA). modo "quitar": el importe ya lleva el IVA.
// Al quitar, el IVA se obtiene por diferencia para que base + IVA sume exactamente el precio.
export function calcularIva({ importe, modo, tipo }) {
  if (modo === "quitar") {
    const total = aCentimos(importe);
    const base = aCentimos(total / (1 + tipo / 100));
    return { base, iva: aCentimos(total - base), total };
  }
  const base = aCentimos(importe);
  const iva = aCentimos((base * tipo) / 100);
  return { base, iva, total: aCentimos(base + iva) };
}
