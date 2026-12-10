// Pruebas del lector de importes de los formularios (numeros.js).
import { test } from "node:test";
import assert from "node:assert/strict";
import { leerNumero } from "../numeros.js";

test("lee los importes como se escriben en España", () => {
  const casos = {
    "40000": 40000,
    "40.000": 40000,
    "40.000,50": 40000.5,
    "40000,5": 40000.5,
    "1.500": 1500,
    "1.234.567": 1234567,
    "1.234.567,89": 1234567.89,
    "88,64": 88.64,
    "0,5": 0.5,
    "7": 7,
    "0": 0,
    " 40.000 € ": 40000,
    "40 000": 40000,
    "40 000,25": 40000.25,
  };
  for (const [texto, valor] of Object.entries(casos)) assert.equal(leerNumero(texto), valor, texto);
});

test("acepta el punto decimal y el formato inglés", () => {
  const casos = { "40000.50": 40000.5, "12.5": 12.5, "0.125": 0.125, "40,000.50": 40000.5, "1,234,567": 1234567, "15.25": 15.25 };
  for (const [texto, valor] of Object.entries(casos)) assert.equal(leerNumero(texto), valor, texto);
});

test("rechaza lo que no es un número claro", () => {
  for (const texto of ["", "abc", "40.00.0", "4.0000.000", "1.000,000.5", "40,", "40.", ".5", "1e5", "40k", "--4", "12,34,5", "1.000.000,5,5"]) {
    assert.ok(Number.isNaN(leerNumero(texto)), texto);
  }
});

test("los negativos se leen como negativos para que el formulario los rechace", () => {
  assert.equal(leerNumero("-100"), -100);
  assert.equal(leerNumero("-1.500,5"), -1500.5);
});
