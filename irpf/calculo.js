import { MINIMOS_AUTONOMICOS, TABLAS } from "./tablas.js";
// Redondeo al céntimo con los medios céntimos lejos del cero, como se redondean los importes fiscales.
// toPrecision(15) quita el ruido de los decimales del ordenador: 14.317,30 × 15 % da 2.147,594999…
// y debe redondear a 2.147,60, no a 2.147,59.
const aCentimos = (valor) => {
    const redondeado = Math.round(Math.abs(Number((valor * 100).toPrecision(15)))) / 100;
    return valor < 0 && redondeado !== 0 ? -redondeado : redondeado;
};
// Aplica una escala progresiva: cada tipo grava solo la parte de base de su tramo,
// no toda la base. Por eso "subir de tramo" no encarece lo ya ganado por debajo.
// Las escalas de la ley dan, para el inicio de cada tramo, la cuota acumulada redondeada al céntimo
// (por ejemplo, 1.751,36 € en Asturias, no 1.751,364 €), y a esa cifra se suma el resto de la base por
// su tipo. Se calcula igual para dar la misma cuota que la tabla.
export function aplicarEscala(base, tramos) {
    let acumulada = 0;
    let limiteAnterior = 0;
    for (const { hasta, tipo } of tramos) {
        if (base < hasta)
            return aCentimos(acumulada) + ((base - limiteAnterior) * tipo) / 100;
        acumulada += ((hasta - limiteAnterior) * tipo) / 100;
        limiteAnterior = hasta;
    }
    return aCentimos(acumulada);
}
// Gastos de difícil justificación: un porcentaje del rendimiento positivo con un máximo anual,
// según el año (5 % y 2.000 € en 2025; 10 % y 3.000 € en 2026). Solo en simplificada y nunca
// junto a la reducción del art. 32.2.1.º.
function calcularGastosDificilJustificacion(entrada, previo, tabla) {
    if (entrada.modalidad !== "directa_simplificada" || entrada.cumpleRequisitosArt32 || previo <= 0) {
        return 0;
    }
    return aCentimos(Math.min((previo * tabla.porcentajeGastosDificilJustificacion) / 100, tabla.limiteGastosDificilJustificacion));
}
// Reducción del art. 32.2 de la Ley del IRPF. Se calcula suponiendo que el usuario
// no tiene otras rentas, ya que esta herramienta solo trabaja con su actividad.
function calcularReduccionArt32(rendimientoNeto, cumpleRequisitos) {
    if (rendimientoNeto <= 0)
        return 0;
    if (cumpleRequisitos) {
        // Art. 32.2.1.º: 2.000 € y un extra para rendimientos bajos.
        let reduccion = 2_000;
        if (rendimientoNeto <= 14_047.5) {
            reduccion += 6_498;
        }
        else if (rendimientoNeto < 19_747.5) {
            reduccion += 6_498 - 1.14 * (rendimientoNeto - 14_047.5);
        }
        return reduccion;
    }
    // Art. 32.2.3.º: para quien no cumple lo anterior y tiene rentas menores de 12.000 €.
    if (rendimientoNeto <= 8_000)
        return 1_620;
    if (rendimientoNeto < 12_000)
        return 1_620 - 0.405 * (rendimientoNeto - 8_000);
    return 0;
}
// Reducción por inicio de actividad (art. 32.3): 20 % del rendimiento positivo que queda
// tras las reducciones anteriores, y como máximo sobre 100.000 € al año.
function calcularReduccionInicio(rendimientoReducido, inicioActividad) {
    if (!inicioActividad || rendimientoReducido <= 0)
        return 0;
    return aCentimos(Math.min(rendimientoReducido, 100_000) * 0.2);
}
// Mínimo por descendientes (art. 58): cada hijo suma una cantidad según su orden,
// y los menores de 3 años añaden un incremento.
function calcularMinimoDescendientes(entrada, minimos) {
    let total = entrada.descendientesMenores3 * minimos.menor3;
    for (let orden = 0; orden < entrada.descendientesMenores25; orden++) {
        total += minimos.descendientes[Math.min(orden, 3)] ?? 0;
    }
    // Si ambos progenitores tienen derecho al mínimo, se reparte a partes iguales.
    return entrada.minimoDescendientesCompartido ? total / 2 : total;
}
// Cálculo completo. Es una función pura: no usa red ni guarda nada, y con las
// mismas entradas siempre da el mismo resultado, lo que facilita probarla.
export function calcularIrpf(entrada) {
    const tabla = TABLAS[entrada.ejercicio];
    // Fase 1: de los ingresos al rendimiento de la actividad.
    // Cada importe se redondea al céntimo, como las casillas de la declaración.
    const previo = aCentimos(entrada.ingresos - entrada.gastos - entrada.cuotasAutonomo);
    const dificilJustificacion = calcularGastosDificilJustificacion(entrada, previo, tabla);
    const rendimientoNeto = aCentimos(previo - dificilJustificacion);
    // La reducción no puede dejar el rendimiento en negativo (art. 32.2.4.º).
    const reduccion = aCentimos(Math.min(calcularReduccionArt32(rendimientoNeto, entrada.cumpleRequisitosArt32), Math.max(rendimientoNeto, 0)));
    const rendimientoReducido = aCentimos(Math.max(rendimientoNeto - reduccion, 0));
    const reduccionInicio = calcularReduccionInicio(rendimientoReducido, entrada.inicioActividad);
    const base = aCentimos(rendimientoReducido - reduccionInicio);
    // Fase 2: la escala se aplica a la base y también al mínimo, y se restan ambas
    // cuotas. Así funciona el mínimo personal: no reduce la base, sino la cuota.
    // La parte estatal usa los mínimos del Estado y la autonómica los de la comunidad.
    const minimosAutonomicos = MINIMOS_AUTONOMICOS[entrada.comunidad];
    const minimo = tabla.minimosEstatales.contribuyente + calcularMinimoDescendientes(entrada, tabla.minimosEstatales);
    const minimoAutonomico = minimosAutonomicos.contribuyente + calcularMinimoDescendientes(entrada, minimosAutonomicos);
    const escalaAutonomica = tabla.escalasAutonomicas[entrada.comunidad];
    // Cada cuota se redondea al céntimo, como en la declaración, y la total es la suma de las dos:
    // así la cuota estatal más la autonómica que se muestran suman exactamente la total.
    const cuotaConMinimo = (escala, minimoAplicable) => aCentimos(aCentimos(aplicarEscala(base, escala)) - aCentimos(aplicarEscala(Math.min(minimoAplicable, base), escala)));
    const cuotaEstatal = cuotaConMinimo(tabla.escalaEstatal, minimo);
    const cuotaAutonomica = cuotaConMinimo(escalaAutonomica, minimoAutonomico);
    const cuotaIntegra = aCentimos(cuotaEstatal + cuotaAutonomica);
    return {
        rendimiento_previo: aCentimos(previo),
        gastos_dificil_justificacion: aCentimos(dificilJustificacion),
        rendimiento_neto: aCentimos(rendimientoNeto),
        reduccion_art_32: aCentimos(reduccion),
        reduccion_inicio_actividad: aCentimos(reduccionInicio),
        base_liquidable_general: aCentimos(base),
        minimo_personal_y_familiar: aCentimos(minimo),
        minimo_autonomico: aCentimos(minimoAutonomico),
        cuota_estatal: aCentimos(cuotaEstatal),
        cuota_autonomica: aCentimos(cuotaAutonomica),
        cuota_integra: aCentimos(cuotaIntegra),
        tipo_medio_porcentaje: base > 0 ? aCentimos((cuotaIntegra / base) * 100) : 0,
        pagos_a_cuenta: aCentimos(entrada.pagosACuenta),
        resultado_estimado: aCentimos(cuotaIntegra - entrada.pagosACuenta),
    };
}
//# sourceMappingURL=calculo.js.map