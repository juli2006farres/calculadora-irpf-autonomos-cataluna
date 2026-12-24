"""Cuota de autónomos de 2027 (Real Decreto-ley 46/2026) y el resumen «Lo esencial» de las páginas de 2027."""
from decimal import ROUND_HALF_UP, Decimal

from contenido import MODALIDAD, campo, casilla, seleccion
from contenido_extra import CLIENTE
from contenido_guias import PAGINAS as PAGINAS_ANTERIORES
from contenido_tarifa import BOE_LETA

BOE_RDL_46 = "https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-26373"
BOE_LGSS_DT43 = "https://www.boe.es/buscar/act.php?id=BOE-A-2015-11724#dt-14"
BOE_LGSS_308 = "https://www.boe.es/buscar/act.php?id=BOE-A-2015-11724#a308"
BOE_RDL_13_DT1 = "https://www.boe.es/buscar/act.php?id=BOE-A-2022-12482#dt"
BOE_LPGE_2023 = "https://www.boe.es/buscar/act.php?id=BOE-A-2022-22128"
BOE_RIRPF_30 = "https://www.boe.es/buscar/act.php?id=BOE-A-2007-6820#a30"
BOE_ORDEN_2026 = "https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-7296"

# Tramos: (tabla, número, desde, hasta, base mínima). Disposición transitoria primera del RDL 13/2022, año 2025,
# que el art. 3.4 del RDL 46/2026 aplica en 2027 (las mismas bases mínimas que la Orden PJC/297/2026 en 2026).
TRAMOS = [
    ("reducida", 1, None, "670", "653.59"), ("reducida", 2, "670", "900", "718.95"), ("reducida", 3, "900", "1166.70", "849.67"),
    ("general", 1, "1166.70", "1300", "950.98"), ("general", 2, "1300", "1500", "960.78"), ("general", 3, "1500", "1700", "960.78"),
    ("general", 4, "1700", "1850", "1143.79"), ("general", 5, "1850", "2030", "1209.15"), ("general", 6, "2030", "2330", "1274.51"),
    ("general", 7, "2330", "2760", "1356.21"), ("general", 8, "2760", "3190", "1437.91"), ("general", 9, "3190", "3620", "1519.61"),
    ("general", 10, "3620", "4050", "1601.31"), ("general", 11, "4050", "6000", "1732.03"), ("general", 12, "6000", None, "1928.10"),
]
TIPO_2026, TIPO_2027 = Decimal("31.5"), Decimal("31.6")


def _cuota(base, tipo):
    return (Decimal(base) * tipo / 100).quantize(Decimal("0.01"), ROUND_HALF_UP)


def _euros(valor):
    entero, dec = f"{Decimal(valor):.2f}".split(".")
    grupos = []
    while len(entero) > 3:
        grupos.insert(0, entero[-3:])
        entero = entero[:-3]
    return ".".join([entero, *grupos]) + "," + dec + " €"


MINIMA = _euros(_cuota(TRAMOS[0][4], TIPO_2027))       # 206,53 €
MAXIMA = _euros(_cuota(TRAMOS[-1][4], TIPO_2027))      # 609,28 €
SUBE_MIN = _euros(_cuota(TRAMOS[0][4], TIPO_2027) - _cuota(TRAMOS[0][4], TIPO_2026))
SUBE_MAX = _euros(_cuota(TRAMOS[-1][4], TIPO_2027) - _cuota(TRAMOS[-1][4], TIPO_2026))
GENERAL1_2027 = _euros(_cuota("950.98", TIPO_2027))   # 300,51 €


def tabla_tramos(lang):
    nombre = {"es": {"reducida": "Reducida", "general": "General"}, "ca": {"reducida": "Reduïda", "general": "General"}}[lang]
    hasta, de, mas = {"es": ("hasta", "de {} a {}", "más de"), "ca": ("fins a", "de {} a {}", "més de")}[lang]
    cab = {"es": ("Tramo", "Rendimiento al mes", "Base mínima", "Cuota 2026", "Cuota 2027"),
           "ca": ("Tram", "Rendiment al mes", "Base mínima", "Quota 2026", "Quota 2027")}[lang]
    filas = []
    for tabla, n, desde, tope, base in TRAMOS:
        corto = lambda v: _euros(v).replace(",00 €", " €")
        if desde is None:
            rango = f"{hasta} {corto(tope)}"
        elif tope is None:
            rango = f"{mas} {corto(desde)}"
        else:
            rango = de.format(corto(desde).replace(" €", ""), corto(tope))
        filas.append(f"<tr><td>{nombre[tabla]} {n}</td><td>{rango}</td><td>{_euros(base)}</td>"
                     f"<td>{_euros(_cuota(base, TIPO_2026))}</td><td>{_euros(_cuota(base, TIPO_2027))}</td></tr>")
    cabecera = "".join(f"<th>{c}</th>" for c in cab)
    return f'<div class="tabla-ancha"><table><thead><tr>{cabecera}</tr></thead><tbody>{"".join(filas)}</tbody></table></div>'


def formulario(lang):
    t = {
        "es": ("Tus previsiones para 2027", "Ingresos anuales (€)", "Lo que prevés facturar en 2027, sin IVA.",
               "Gastos deducibles (€)", "Sin contar las cuotas de autónomo.",
               "Estimación en el IRPF", "La que usas en el IRPF. La simplificada se aplica si el año anterior facturaste como máximo 600.000 € y no has renunciado a ella (art. 28 del Reglamento del IRPF)."),
        "ca": ("Les teves previsions per al 2027", "Ingressos anuals (€)", "El que preveus facturar el 2027, sense IVA.",
               "Despeses deduïbles (€)", "Sense comptar les quotes d'autònom.",
               "Estimació a l'IRPF", "La que fas servir a l'IRPF. La simplificada s'aplica si l'any anterior vas facturar com a màxim 600.000 € i no hi has renunciat (art. 28 del Reglament de l'IRPF)."),
    }[lang]
    cab, ing, ing_a, gas, gas_a, mod, mod_a = t
    return f"""    <h2>{cab}</h2>
    <div class="rejilla">
{campo("ingresos", ing, ing_a, "40000")}
{campo("gastos", gas, gas_a, "5000")}
{seleccion("modalidad", mod, MODALIDAD[lang], mod_a)}
    </div>
{casilla("cliente", *CLIENTE[lang])}"""


def esencial(lang, puntos):
    titulo = {"es": "Lo esencial", "ca": "El més important"}[lang]
    items = "".join(f"<li>{p}</li>" for p in puntos)
    return f"""<section class="tarjeta esencial">
    <h2>{titulo}</h2>
    <ul class="lista">{items}</ul>
  </section>
  """


ESENCIAL_CUOTA = {
    "es": [
        f'Las bases mínimas de los 15 tramos son <strong>las mismas que en 2026</strong>: no hay Presupuestos de 2027 y el <a href="{BOE_RDL_46}">Real Decreto-ley 46/2026</a> (artículo 3.4) mantiene las tablas.',
        f'El tipo pasa del <strong>31,5 % al 31,6 %</strong>, porque el Mecanismo de Equidad Intergeneracional sube de 0,9 a 1 punto (<a href="{BOE_LGSS_DT43}">disposición transitoria 43.ª de la Ley General de la Seguridad Social</a>).',
        f'La cuota mínima va de <strong>{MINIMA} a {MAXIMA} al mes</strong>, entre {SUBE_MIN} y {SUBE_MAX} más que en 2026 según el tramo.',
        f'La cuota reducida de la <strong>tarifa plana</strong> sigue en <strong>80 € al mes</strong> (artículo 3.6 del Real Decreto-ley 46/2026), más la cotización del MEI.',
        'Estado: el decreto está en vigor desde el 16 de diciembre de 2026, con efectos desde el 1 de enero de 2027, y el Congreso lo convalidó el 22 de diciembre de 2026 (<a href="https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-27038">acuerdo en el BOE</a>).',
    ],
    "ca": [
        f'Les bases mínimes dels 15 trams són <strong>les mateixes que el 2026</strong>: no hi ha Pressupostos del 2027 i el <a href="{BOE_RDL_46}">Reial decret llei 46/2026</a> (article 3.4) manté les taules.',
        f'El tipus passa del <strong>31,5 % al 31,6 %</strong>, perquè el Mecanisme d\'Equitat Intergeneracional puja de 0,9 a 1 punt (<a href="{BOE_LGSS_DT43}">disposició transitòria 43a de la Llei general de la Seguretat Social</a>).',
        f'La quota mínima va de <strong>{MINIMA} a {MAXIMA} al mes</strong>, entre {SUBE_MIN} i {SUBE_MAX} més que el 2026 segons el tram.',
        f'La quota reduïda de la <strong>tarifa plana</strong> continua en <strong>80 € al mes</strong> (article 3.6 del Reial decret llei 46/2026), més la cotització del MEI.',
        "Estat: el decret és vigent des del 16 de desembre de 2026, amb efectes des de l'1 de gener de 2027, i el Congrés el va convalidar el 22 de desembre de 2026 (<a href=\"https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-27038\">acord al BOE</a>).",
    ],
}


def despues(lang):
    t = {
        "es": ("Tramos de la cuota de autónomos 2027",
               f'Cuota mínima al mes de cada tramo con el 31,6 % de 2027, al lado de la de 2026 con el 31,5 %. Las bases son las de la <a href="{BOE_RDL_13_DT1}">disposición transitoria primera del Real Decreto-ley 13/2022</a> para 2025, que se aplican en 2027 por el <a href="{BOE_RDL_46}">artículo 3.4 del Real Decreto-ley 46/2026</a>.',
               "La base máxima de los tramos 11 y 12 se actualizará con el tope máximo de cotización de 2027, que aún no se ha publicado."),
        "ca": ("Trams de la quota d'autònoms 2027",
               f'Quota mínima al mes de cada tram amb el 31,6 % del 2027, al costat de la del 2026 amb el 31,5 %. Les bases són les de la <a href="{BOE_RDL_13_DT1}">disposició transitòria primera del Reial decret llei 13/2022</a> per al 2025, que s\'apliquen el 2027 per l\'<a href="{BOE_RDL_46}">article 3.4 del Reial decret llei 46/2026</a>.',
               "La base màxima dels trams 11 i 12 s'actualitzarà amb el topall màxim de cotització del 2027, que encara no s'ha publicat."),
    }[lang]
    return f"""<section class="tarjeta">
    <h2>{t[0]}</h2>
    <p>{t[1]}</p>
    {tabla_tramos(lang)}
    <p class="nota">{t[2]}</p>
  </section>

  """


FUENTES = [
    ("Real Decreto-ley 46/2026, artículo 3: bases, tipos y tarifa plana de 2027 (BOE)", BOE_RDL_46),
    ("Real Decreto-ley 13/2022, disposición transitoria primera: tablas de tramos (BOE)", BOE_RDL_13_DT1),
    ("Ley 31/2022 de Presupuestos para 2023, artículo 122: tipos de cotización del RETA (BOE)", BOE_LPGE_2023),
    ("Ley General de la Seguridad Social, disposición transitoria 43.ª: Mecanismo de Equidad Intergeneracional (BOE)", BOE_LGSS_DT43),
    ("Ley General de la Seguridad Social, artículo 308: rendimientos que cuentan (BOE)", BOE_LGSS_308),
    ("Reglamento del IRPF, artículo 30: gastos de difícil justificación (BOE)", BOE_RIRPF_30),
    ("Bases y tipos de 2026: Orden PJC/297/2026 (BOE)", BOE_ORDEN_2026),
]

CUOTA_2027_ES = {
    "lang": "es",
    "clave": "cuota2027",
    "script": "cuota2027-app.js",
    "formulario": formulario("es"),
    "titulo": "Cuota autónomos 2027: tabla de tramos y calculadora",
    "descripcion": "Calcula tu cuota de autónomos de 2027: tabla de los 15 tramos del Real Decreto-ley 46/2026, cuánto sube frente a 2026 y la tarifa plana de 80 €.",
    "og_titulo": "Calculadora de la cuota de autónomos 2027",
    "og_descripcion": "Tu tramo y tu cuota mínima de 2027, con la tabla oficial y la comparación con 2026.",
    "h1": "Cuota de autónomos 2027: tabla de tramos y calculadora",
    "entradilla": "En 2027 se mantienen las bases de cotización de 2026 y el tipo sube del 31,5 % al 31,6 %. Calcula tu tramo y tu cuota mínima con lo que prevés ganar.",
    "esencial": esencial("es", ESENCIAL_CUOTA["es"]),
    "despues": despues("es"),
    "faq": [
        ("¿Cuánto sube la cuota de autónomos en 2027?",
         f'Poco: las bases mínimas de los tramos no cambian y el tipo pasa del 31,5 % al 31,6 %. La cuota mínima sube entre {SUBE_MIN} al mes en el tramo más bajo y {SUBE_MAX} en el más alto. Por ejemplo, el tramo 1 de la tabla general pasa de 299,56 € a {GENERAL1_2027}.'),
        ("¿Por qué no cambian las bases?",
         f'Porque no hay Ley de Presupuestos para 2027. El <a href="{BOE_RDL_46}">Real Decreto-ley 46/2026</a> dice en su artículo 3.4 que, hasta que se apruebe, en 2027 se aplican las tablas previstas para 2025 en el Real Decreto-ley 13/2022, que son las mismas bases mínimas que en 2026.'),
        ("¿Por qué sube el tipo?",
         f'Por el Mecanismo de Equidad Intergeneracional, que según la <a href="{BOE_LGSS_DT43}">disposición transitoria 43.ª de la Ley General de la Seguridad Social</a> es de 0,9 puntos en 2026 y de 1 punto en 2027. Los demás tipos se mantienen: 28,3 % por contingencias comunes, 1,3 % por profesionales, 0,9 % por cese de actividad y 0,1 % por formación profesional, del <a href="{BOE_LPGE_2023}">artículo 122 de la Ley 31/2022</a>, que sigue vigente en 2027.'),
        ("¿Cuánto es la tarifa plana en 2027?",
         f'La cuota reducida es de 80 € al mes, según el artículo 3.6 del <a href="{BOE_RDL_46}">Real Decreto-ley 46/2026</a>. A esa cantidad se suma la cotización del MEI: en 2026 el total es de 88,64 € al mes, y el total de 2027 aún no lo ha publicado la Seguridad Social. Los requisitos y la prórroga son los del <a href="{BOE_LETA}">artículo 38 ter de la Ley 20/2007</a>: los tienes en la <a href="../tarifa-plana-autonomos-2026/">calculadora de la tarifa plana</a>.'),
        ("¿Qué rendimiento cuenta para mi tramo en 2027?",
         f'El rendimiento neto de tu actividad en el IRPF, más tus cuotas de autónomo, menos un 7 % por gastos genéricos (<a href="{BOE_LGSS_308}">artículo 308 de la Ley General de la Seguridad Social</a>), dividido entre los días del año y multiplicado por 30. En estimación directa simplificada, en 2027 el rendimiento neto resta un 5 % de gastos de difícil justificación con un máximo de 2.000 € (<a href="{BOE_RIRPF_30}">artículo 30 del Reglamento del IRPF</a>): el 10 % con un máximo de 3.000 € era solo para 2026.'),
        ("¿Es definitivo?",
         "El Real Decreto-ley 46/2026 está en vigor desde el 16 de diciembre de 2026, con efectos desde el 1 de enero de 2027, y el Congreso lo convalidó el 22 de diciembre de 2026 (<a href=\"https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-27038\">acuerdo en el BOE</a>). En cambio, la orden de cotización de 2027 todavía no se ha publicado: cuando salga, revisaremos esta página. Si cambia algo, lo verás en la fecha de revisión de arriba."),
    ],
    "aviso": "es una estimación orientativa y no sustituye el consejo de un asesor laboral o fiscal. Supone un año entero de alta y solo rendimientos de tu actividad como autónomo persona física: no vale para autónomos societarios ni familiares colaboradores, que tienen otras reglas. Fuentes:",
    "fuentes": FUENTES,
}

CUOTA_2027_CA = {
    "lang": "ca",
    "clave": "cuota2027",
    "script": "cuota2027-app.js",
    "formulario": formulario("ca"),
    "titulo": "Quota autònoms 2027: taula de trams i calculadora",
    "descripcion": "Calcula la teva quota d'autònoms del 2027: taula dels 15 trams del Reial decret llei 46/2026, quant puja respecte al 2026 i la tarifa plana de 80 €.",
    "og_titulo": "Calculadora de la quota d'autònoms 2027",
    "og_descripcion": "El teu tram i la teva quota mínima del 2027, amb la taula oficial i la comparació amb el 2026.",
    "h1": "Quota d'autònoms 2027: taula de trams i calculadora",
    "entradilla": "El 2027 es mantenen les bases de cotització del 2026 i el tipus puja del 31,5 % al 31,6 %. Calcula el teu tram i la teva quota mínima amb el que preveus guanyar.",
    "esencial": esencial("ca", ESENCIAL_CUOTA["ca"]),
    "despues": despues("ca"),
    "faq": [
        ("Quant puja la quota d'autònoms el 2027?",
         f'Poc: les bases mínimes dels trams no canvien i el tipus passa del 31,5 % al 31,6 %. La quota mínima puja entre {SUBE_MIN} al mes al tram més baix i {SUBE_MAX} al més alt. Per exemple, el tram 1 de la taula general passa de 299,56 € a {GENERAL1_2027}.'),
        ("Per què no canvien les bases?",
         f'Perquè no hi ha Llei de pressupostos per al 2027. El <a href="{BOE_RDL_46}">Reial decret llei 46/2026</a> diu a l\'article 3.4 que, fins que s\'aprovi, el 2027 s\'apliquen les taules previstes per al 2025 al Reial decret llei 13/2022, que són les mateixes bases mínimes que el 2026.'),
        ("Per què puja el tipus?",
         f'Pel Mecanisme d\'Equitat Intergeneracional, que segons la <a href="{BOE_LGSS_DT43}">disposició transitòria 43a de la Llei general de la Seguretat Social</a> és de 0,9 punts el 2026 i d\'1 punt el 2027. La resta de tipus es mantenen: 28,3 % per contingències comunes, 1,3 % per professionals, 0,9 % per cessament d\'activitat i 0,1 % per formació professional, de l\'<a href="{BOE_LPGE_2023}">article 122 de la Llei 31/2022</a>, que continua vigent el 2027.'),
        ("Quant és la tarifa plana el 2027?",
         f'La quota reduïda és de 80 € al mes, segons l\'article 3.6 del <a href="{BOE_RDL_46}">Reial decret llei 46/2026</a>. A aquesta quantitat s\'hi suma la cotització del MEI: el 2026 el total és de 88,64 € al mes, i el total del 2027 encara no l\'ha publicat la Seguretat Social. Els requisits i la pròrroga són els de l\'<a href="{BOE_LETA}">article 38 ter de la Llei 20/2007</a>: els tens a la <a href="../tarifa-plana-autonoms-2026/">calculadora de la tarifa plana</a>.'),
        ("Quin rendiment compta per al meu tram el 2027?",
         f'El rendiment net de la teva activitat a l\'IRPF, més les teves quotes d\'autònom, menys un 7 % per despeses genèriques (<a href="{BOE_LGSS_308}">article 308 de la Llei general de la Seguretat Social</a>), dividit entre els dies de l\'any i multiplicat per 30. En estimació directa simplificada, el 2027 el rendiment net resta un 5 % de despeses de difícil justificació amb un màxim de 2.000 € (<a href="{BOE_RIRPF_30}">article 30 del Reglament de l\'IRPF</a>): el 10 % amb un màxim de 3.000 € era només per al 2026.'),
        ("És definitiu?",
         "El Reial decret llei 46/2026 és vigent des del 16 de desembre de 2026, amb efectes des de l'1 de gener de 2027, i el Congrés el va convalidar el 22 de desembre de 2026 (<a href=\"https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-27038\">acord al BOE</a>). En canvi, l'ordre de cotització del 2027 encara no s'ha publicat: quan surti, revisarem aquesta pàgina. Si canvia res, ho veuràs a la data de revisió de dalt."),
    ],
    "aviso": "és una estimació orientativa i no substitueix el consell d'un assessor laboral o fiscal. Suposa un any sencer d'alta i només rendiments de la teva activitat com a autònom persona física: no serveix per a autònoms societaris ni familiars col·laboradors, que tenen altres regles. Fonts, en castellà:",
    "fuentes": FUENTES,
}

# «Lo esencial» de las otras dos páginas de 2027: el resumen de lo que ya explican, antes de la calculadora.
from contenido import BOE_RDL_43_2026  # noqa: E402
from contenido_novedades_2027 import IVA_ANUAL_CA, IVA_ANUAL_ES, M130_2027_CA, M130_2027_ES  # noqa: E402

_ESTADO_43 = {
    "es": f'Estado: <a href="{BOE_RDL_43_2026}">Real Decreto-ley 43/2026</a>, en vigor desde el 26 de noviembre de 2026; el Congreso lo convalidó el 22 de diciembre de 2026 (<a href="https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-27040">acuerdo en el BOE</a>).',
    "ca": f'Estat: <a href="{BOE_RDL_43_2026}">Reial decret llei 43/2026</a>, vigent des del 26 de novembre de 2026; el Congrés el va convalidar el 22 de desembre de 2026 (<a href="https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-27040">acord al BOE</a>).',
}
M130_2027_ES["esencial"] = esencial("es", [
    "Desde 2027, el pago fraccionado de la estimación directa es del <strong>19 %</strong>, en vez del 20 %, si tu cifra de negocios de 2025 fue inferior a 250.000 €.",
    "<strong>No presentas el modelo 130</strong> si tu cifra de negocios de 2025 fue inferior a 85.000 € y tu renta de 2025 salió a devolver al menos lo que pagaste con el 130 ese año.",
    "Si cumples los requisitos, puedes pedir el nuevo <strong>pago domiciliado</strong>: Hacienda te carga cada trimestre una cantidad fija calculada con tu renta de 2025. Para 2027 se pide en marzo de 2027.",
    _ESTADO_43["es"],
])
M130_2027_CA["esencial"] = esencial("ca", [
    "Des del 2027, el pagament fraccionat de l'estimació directa és del <strong>19 %</strong>, en lloc del 20 %, si la teva xifra de negocis del 2025 va ser inferior a 250.000 €.",
    "<strong>No presentes el model 130</strong> si la teva xifra de negocis del 2025 va ser inferior a 85.000 € i la teva renda del 2025 va sortir a retornar almenys el que vas pagar amb el 130 aquell any.",
    "Si compleixes els requisits, pots demanar el nou <strong>pagament domiciliat</strong>: Hisenda et carrega cada trimestre una quantitat fixa calculada amb la teva renda del 2025. Per al 2027 es demana el març del 2027.",
    _ESTADO_43["ca"],
])
IVA_ANUAL_ES["esencial"] = esencial("es", [
    "Pueden acogerse los autónomos con un volumen de operaciones de hasta <strong>85.000 €</strong> el año anterior.",
    "Presentas <strong>una declaración al año</strong>, del 1 al 30 de enero, en vez de cuatro modelos 303, y pagas <strong>tres cantidades fijas</strong> el 20 de abril, el 20 de julio y el 20 de octubre.",
    "Cada pago es la cuarta parte del IVA a pagar del año anterior: si fueron 4.000 €, pagas 1.000 € tres veces y en enero pagas lo que falte o te devuelven lo que sobre.",
    "Para 2027 se pide en <strong>marzo de 2027</strong>. Si renuncias, la renuncia dura al menos tres años.",
    _ESTADO_43["es"],
])
IVA_ANUAL_CA["esencial"] = esencial("ca", [
    "S'hi poden acollir els autònoms amb un volum d'operacions de fins a <strong>85.000 €</strong> l'any anterior.",
    "Presentes <strong>una declaració a l'any</strong>, de l'1 al 30 de gener, en lloc de quatre models 303, i pagues <strong>tres quantitats fixes</strong> el 20 d'abril, el 20 de juliol i el 20 d'octubre.",
    "Cada pagament és la quarta part de l'IVA a pagar de l'any anterior: si van ser 4.000 €, pagues 1.000 € tres vegades i al gener pagues el que falti o et retornen el que sobri.",
    "Per al 2027 es demana el <strong>març del 2027</strong>. Si hi renuncies, la renúncia dura almenys tres anys.",
    _ESTADO_43["ca"],
])

PAGINAS = [*PAGINAS_ANTERIORES, CUOTA_2027_ES, CUOTA_2027_CA]
