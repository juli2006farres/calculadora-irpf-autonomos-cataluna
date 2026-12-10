// Lee un número escrito como se escribe en España: «40.000», «40.000,50», «40000,5» o «40000».
// También acepta el formato con punto decimal («40000.50») y el inglés con comas de miles
// («40,000.50»), porque así llegan a veces los números copiados de otra web o de un enlace antiguo.
// Devuelve NaN si el texto no es un número claro, para no calcular con un dato mal entendido.
export function leerNumero(texto) {
  const t = String(texto).replace(/[\s  €%]/g, "");
  if (!/^-?\d[\d.,]*$/.test(t) || /[.,]$/.test(t)) return NaN;
  const signo = t.startsWith("-") ? -1 : 1;
  const cifras = t.replace(/^-/, "");
  const puntos = (cifras.match(/\./g) || []).length;
  const comas = (cifras.match(/,/g) || []).length;

  // Con los dos signos, el último es el decimal y el otro separa los miles.
  if (puntos && comas) {
    const decimal = cifras.lastIndexOf(",") > cifras.lastIndexOf(".") ? "," : ".";
    const miles = decimal === "," ? "\\." : ",";
    const forma = new RegExp(`^\\d{1,3}(${miles}\\d{3})+\\${decimal}\\d+$`);
    if (!forma.test(cifras)) return NaN;
    return signo * Number(cifras.replace(/[.,]/g, (c) => (c === decimal ? "." : "")));
  }
  const separador = puntos ? "." : comas ? "," : "";
  const veces = puntos || comas;
  if (veces === 0) return signo * Number(cifras);
  // Varias veces el mismo signo: solo pueden ser separadores de miles («1.234.567»).
  if (veces > 1) {
    const forma = separador === "." ? /^\d{1,3}(\.\d{3})+$/ : /^\d{1,3}(,\d{3})+$/;
    return forma.test(cifras) ? signo * Number(cifras.replace(/[.,]/g, "")) : NaN;
  }
  // Un solo punto seguido de tres cifras es de miles («1.500», «40.000»), salvo «0.125».
  if (separador === "." && /^[1-9]\d{0,2}\.\d{3}$/.test(cifras)) return signo * Number(cifras.replace(".", ""));
  // Si no, una coma o un punto sueltos son la coma decimal («40000,5», «12.5»).
  return signo * Number(cifras.replace(",", "."));
}
