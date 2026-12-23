"""La portada: calculadora de autónomos para toda España (cuota, IRPF y lo que queda al mes).

Los ejemplos salen de datos_comunidades.json, calculado con los mismos módulos que usa la calculadora.
"""
from contenido import BOE_LIRPF, BOE_RIRPF, MODALIDAD, campo, casilla, seleccion
from contenido_comunidades import (DATOS, EJEMPLO_REF, NOMBRES, cifras, eur, euros_enteros, lista_comunidades, ref)
from contenido_cuota_2027 import (BOE_LGSS_308, BOE_RDL_46, MAXIMA, MINIMA, PAGINAS as PAGINAS_ANTERIORES, TIPO_2026, TRAMOS, _cuota, _euros)
from contenido_espana import FUENTES_SUELDO, LEYES, selector_comunidad
from contenido_extra import CLIENTE, INICIO
from contenido_tarifa import SS_GUIA

MINIMA_2026 = _euros(_cuota(TRAMOS[0][4], TIPO_2026))    # 205,88 €
MAXIMA_2026 = _euros(_cuota(TRAMOS[-1][4], TIPO_2026))   # 607,35 €

# Verificación de Google Search Console y de Bing: no se pueden borrar. Solo van en la portada en castellano.
VERIFICACION = ('<meta name="google-site-verification" content="uwfNUSgiLRhFTXonsMi6xHc82Zo8_YEeweaOEPwwkuY">\n'
                '  <meta name="msvalidate.01" content="223BC9FF43AE31626BE177E4ECFDCDA6">\n  ')


def formulario(lang):
    t = {
        "es": ("Tus datos", "Ingresos anuales (€)", "Lo que facturas en el año, sin IVA.", "Gastos deducibles (€)", "Sin contar las cuotas de autónomo.",
               "Más opciones", "Estimación en el IRPF", "La simplificada se aplica si el año anterior facturaste como máximo 600.000 € y no has renunciado a ella (art. 28 del Reglamento del IRPF)."),
        "ca": ("Les teves dades", "Ingressos anuals (€)", "El que factures durant l'any, sense IVA.", "Despeses deduïbles (€)", "Sense comptar les quotes d'autònom.",
               "Més opcions", "Estimació a l'IRPF", "La simplificada s'aplica si l'any anterior vas facturar com a màxim 600.000 € i no hi has renunciat (art. 28 del Reglament de l'IRPF)."),
    }[lang]
    cab, ing, ing_a, gas, gas_a, mas, mod, mod_a = t
    return f"""    <h2>{cab}</h2>
    <div class="rejilla">
{selector_comunidad(lang, {"es": "madrid", "ca": "cataluna"}[lang])}
{campo("ingresos", ing, ing_a, "40000")}
{campo("gastos", gas, gas_a, "5000")}
    </div>
    <details>
      <summary>{mas}</summary>
      <div class="rejilla" style="margin-top:12px">
{seleccion("modalidad", mod, MODALIDAD[lang], mod_a)}
      </div>
{casilla("inicio", *INICIO[lang])}
{casilla("cliente", *CLIENTE[lang])}
    </details>"""


def rango(lang, minimo, maximo):
    """«1.138 a 1.252 €», redondeado al euro."""
    a, b = eur(euros_enteros(minimo)), eur(euros_enteros(maximo))
    return a if a == b else f"{a.replace(' €', '')} – {b}"


def extremos(i):
    """La comunidad con menos IRPF y la que más, en el ejemplo i."""
    e = next(iter(DATOS["comunidades"].values()))["ejemplos"][i]
    return e["mas_barata"], e["mas_cara"]


def tabla_ejemplos(lang):
    cab = {"es": ("Facturas al año", "Gastos", "Cuota 2026", "Cuota 2027", "IRPF del año", "Te queda al mes"),
           "ca": ("Factures a l'any", "Despeses", "Quota 2026", "Quota 2027", "IRPF de l'any", "Et queda al mes")}[lang]
    filas = []
    for i, ejemplo in enumerate(DATOS["ejemplos"]):
        barata, cara = (DATOS["comunidades"][c]["ejemplos"][i] for c in extremos(i))
        celdas = (eur(ejemplo["ingresos"]), eur(ejemplo["gastos"]), eur(barata["cuota_mensual"]), eur(DATOS["cuota_2027"][i]),
                  rango(lang, barata["irpf"], cara["irpf"]), rango(lang, cara["neto_mensual"], barata["neto_mensual"]))
        filas.append("        <tr>" + "".join(f"<td>{c}</td>" for c in celdas) + "</tr>")
    cuerpo = "\n".join(filas)
    return f"""<div class="tabla-ancha">
    <table>
      <thead><tr>{"".join(f"<th>{c}</th>" for c in cab)}</tr></thead>
      <tbody>
{cuerpo}
      </tbody>
    </table>
    </div>"""


def extra(lang):
    ruta = {"es": "", "ca": "ca/"}[lang]
    if lang == "es":
        cif = cifras([
            (f"{MINIMA_2026} – {MAXIMA_2026}", "Cuota mínima al mes en 2026, del tramo más bajo al más alto"),
            (f"{MINIMA} – {MAXIMA}", "Cuota mínima al mes en 2027, del tramo más bajo al más alto"),
            ("88,64 €", "Al mes con la tarifa plana en 2026"),
        ])
        return f"""<section class="tarjeta">
    <h2>Cuánto paga un autónomo: ejemplos</h2>
    {cif}
    <p>La cuota depende de lo que ganas y es igual en toda España. El IRPF cambia con la comunidad: la tabla da el más bajo y el más alto de las 15 comunidades de régimen común en 2026.</p>
    {tabla_ejemplos(lang)}
    <p class="nota">Autónomo en estimación directa simplificada, sin hijos, sin la reducción por inicio de actividad y pagando la cuota mínima de su tramo. El IRPF y lo que queda al mes, en 12 pagas, son de 2026. La cuota de 2027 sube más con 30.000 € porque los gastos de difícil justificación bajan del 10 % al 5 % y ese ejemplo pasa a un tramo más alto.</p>
  </section>

  <section class="tarjeta">
    <h2>El IRPF de un autónomo en cada comunidad</h2>
    <p>Elige tu comunidad para ver su escala, sus tipos y más ejemplos.</p>
    {lista_comunidades(lang, "irpf", ruta)}
  </section>

  """
    cif = cifras([
        (f"{MINIMA_2026} – {MAXIMA_2026}", "Quota mínima al mes el 2026, del tram més baix al més alt"),
        (f"{MINIMA} – {MAXIMA}", "Quota mínima al mes el 2027, del tram més baix al més alt"),
        ("88,64 €", "Al mes amb la tarifa plana el 2026"),
    ])
    return f"""<section class="tarjeta">
    <h2>Quant paga un autònom: exemples</h2>
    {cif}
    <p>La quota depèn del que guanyes i és igual a tot Espanya. L'IRPF canvia amb la comunitat: la taula dona el més baix i el més alt de les 15 comunitats de règim comú el 2026.</p>
    {tabla_ejemplos(lang)}
    <p class="nota">Autònom en estimació directa simplificada, sense fills, sense la reducció per inici d'activitat i pagant la quota mínima del seu tram. L'IRPF i el que queda al mes, en 12 pagues, són del 2026. La quota del 2027 puja més amb 30.000 € perquè les despeses de difícil justificació baixen del 10 % al 5 % i aquest exemple passa a un tram més alt.</p>
  </section>

  <section class="tarjeta">
    <h2>L'IRPF d'un autònom a cada comunitat</h2>
    <p>Tria la teva comunitat per veure'n l'escala, els tipus i més exemples.</p>
    {lista_comunidades(lang, "irpf", ruta)}
  </section>

  """


def _ejemplo_40000(lang):
    c_barata, c_cara = extremos(EJEMPLO_REF)
    barata, cara = ref(c_barata), ref(c_cara)
    return (eur(barata["cuota_mensual"]), eur(euros_enteros(cara["neto_mensual"])), NOMBRES[lang][c_cara][1],
            eur(euros_enteros(barata["neto_mensual"])), NOMBRES[lang][c_barata][1])


CUOTA_40, NETO_MIN, EN_CARA, NETO_MAX, EN_BARATA = _ejemplo_40000("es")
_, _, A_CARA, _, A_BARATA = _ejemplo_40000("ca")

FUENTES = [
    FUENTES_SUELDO[0],
    ("Cuota de 2027: Real Decreto-ley 46/2026, artículo 3 (BOE)", BOE_RDL_46),
    ("Ley General de la Seguridad Social, artículo 308: rendimientos que cuentan para la cuota (BOE)", BOE_LGSS_308),
    ("Tarifa plana: guía de trabajo autónomo (Seguridad Social)", SS_GUIA),
    *FUENTES_SUELDO[1:],
    *LEYES.values(),
]

INICIO_ES = {
    "lang": "es",
    "clave": "inicio",
    "script": "inicio-app.js",
    "cabeza": VERIFICACION,
    "titulo": "Calculadora de autónomos: cuota, IRPF y sueldo neto · Gratis",
    "descripcion": "Calculadora de autónomos gratis para toda España: tu cuota de 2026 y 2027, el IRPF de tu comunidad y lo que te queda al mes, con datos oficiales.",
    "nombre": "Calculadora de autónomos",
    "og_titulo": "Calculadoras gratis para autónomos: IRPF, IVA, cuota y más",
    "og_descripcion": "IRPF por comunidad, IVA, cuota de autónomos, modelos 130 y 303 y sueldo neto. Gratis, sin registro y sin cookies.",
    "h1": "Calculadora de autónomos: cuota, IRPF y sueldo neto",
    "entradilla": "Escribe lo que facturas y lo que gastas, y mira cuánto pagas de cuota de autónomos y de IRPF en tu comunidad y cuánto te queda al mes.",
    "formulario": formulario("es"),
    "extra": extra("es"),
    "faq": [
        ("¿Cuánto paga un autónomo al mes?",
         f'De cuota de autónomos, según lo que gane, entre {MINIMA_2026} y {MAXIMA_2026} al mes en 2026 con la base mínima de cada tramo, y entre {MINIMA} y {MAXIMA} en 2027. Puedes elegir una base más alta y pagar más. '
         'Tienes la tabla de los 15 tramos en la <a href="cuota-autonomos-2026/">cuota de 2026</a> y en la <a href="cuota-autonomos-2027/">cuota de 2027</a>. Aparte se paga el IRPF, que depende de lo que ganas y de tu comunidad.'),
        ("¿Cuánto le queda limpio a un autónomo que factura 40.000 € al año?",
         f'En 2026, con 5.000 € de gastos y la cuota mínima de su tramo ({CUOTA_40} al mes), entre unos {NETO_MIN} al mes {EN_CARA} y unos {NETO_MAX} {EN_BARATA}, en 12 pagas. '
         'Para poner tu propia cuota, usa la <a href="sueldo-neto-autonomo/">calculadora de sueldo neto</a>.'),
        ("¿Y si me doy de alta por primera vez?",
         f'Si cumples los requisitos de la tarifa plana, en 2026 pagas 88,64 € al mes durante los primeros 12 meses, según la <a href="{SS_GUIA}">guía de la Seguridad Social</a>. Esta calculadora usa la cuota normal: mira los requisitos y el ahorro en la <a href="tarifa-plana-autonomos-2026/">calculadora de la tarifa plana</a>.'),
        ("¿Qué impuestos paga un autónomo?",
         f'El IRPF, por lo que gana. Si está en estimación directa, lo adelanta cada trimestre con el <a href="modelo-130/">modelo 130</a>, salvo los profesionales que el año anterior tuvieron retención en al menos el 70 % de sus ingresos (<a href="{BOE_RIRPF}#a109">artículo 109 del Reglamento del IRPF</a>), y lo ajusta en la declaración de la renta. '
         f'Si sus facturas llevan IVA, lo ingresa con el <a href="modelo-303/">modelo 303</a> después de restar el de sus gastos. En Canarias se aplica el IGIC, y en Ceuta y Melilla, el IPSI. La cuota de autónomos va aparte: es la cotización a la Seguridad Social.'),
        ("¿Por qué cambia el resultado según la comunidad?",
         f'Porque una parte del IRPF la fija cada comunidad con su propia escala. La cuota de autónomos es igual en toda España. El País Vasco y Navarra no están porque tienen su propio IRPF foral, y Ceuta y Melilla tampoco, porque sus residentes aplican otra escala y una deducción del 60 % (<a href="{BOE_LIRPF}#a68">artículo 68.4 de la Ley del IRPF</a>).'),
        ("¿Sirve para 2027?",
         'La cuota de 2027 sí: el resultado la muestra al lado de la de 2026. Con los mismos datos puedes pasar a un tramo más alto, porque en estimación directa simplificada los gastos de difícil justificación bajan del 10 % al 5 % (<a href="' + BOE_RIRPF + '#a30">artículo 30 del Reglamento del IRPF</a>). El IRPF y lo que te queda al mes se calculan con las normas de 2026.'),
        ("¿Qué no incluye esta calculadora?",
         'La tarifa plana y otras bonificaciones, otras rentas como un sueldo o alquileres, el mínimo por hijos, las deducciones y la tributación conjunta. La <a href="calculadora-irpf-autonomos/">calculadora de IRPF por comunidad</a> sí tiene en cuenta los hijos y las retenciones.'),
        ("¿Guardáis mis datos?",
         'No. La página no tiene registro ni cookies, y los importes que escribes no salen de tu navegador. Solo contamos las visitas de forma anónima con GoatCounter, sin cookies: <a href="transparencia/">cómo se financia esta web</a>.'),
    ],
    "aviso": "es una estimación orientativa y no sustituye el consejo de un asesor fiscal o laboral. Supone un año entero de alta y solo rendimientos de tu actividad como autónomo persona física. No incluye las deducciones autonómicas del IRPF. Fuentes:",
    "fuentes": FUENTES,
}

INICIO_CA = {
    "lang": "ca",
    "clave": "inicio",
    "script": "inicio-app.js",
    "titulo": "Calculadora d'autònoms: quota, IRPF i sou net · Gratuïta",
    "descripcion": "Calculadora d'autònoms gratuïta per a tot Espanya: la teva quota del 2026 i el 2027, l'IRPF de la teva comunitat i el que et queda al mes.",
    "nombre": "Calculadora d'autònoms",
    "og_titulo": "Calculadores gratuïtes per a autònoms: IRPF, IVA, quota i més",
    "og_descripcion": "IRPF per comunitat, IVA, quota d'autònoms, models 130 i 303 i sou net. Gratuït, sense registre i sense galetes.",
    "h1": "Calculadora d'autònoms: quota, IRPF i sou net",
    "entradilla": "Escriu el que factures i el que gastes, i mira quant pagues de quota d'autònoms i d'IRPF a la teva comunitat i quant et queda al mes.",
    "formulario": formulario("ca"),
    "extra": extra("ca"),
    "faq": [
        ("Quant paga un autònom al mes?",
         f'De quota d\'autònoms, segons el que guanyi, entre {MINIMA_2026} i {MAXIMA_2026} al mes el 2026 amb la base mínima de cada tram, i entre {MINIMA} i {MAXIMA} el 2027. Pots triar una base més alta i pagar més. '
         'Tens la taula dels 15 trams a la <a href="quota-autonoms-2026/">quota del 2026</a> i a la <a href="quota-autonoms-2027/">quota del 2027</a>. A part es paga l\'IRPF, que depèn del que guanyes i de la teva comunitat.'),
        ("Quant li queda net a un autònom que factura 40.000 € l'any?",
         f'El 2026, amb 5.000 € de despeses i la quota mínima del seu tram ({CUOTA_40} al mes), entre uns {NETO_MIN} al mes {A_CARA} i uns {NETO_MAX} {A_BARATA}, en 12 pagues. '
         'Per posar-hi la teva pròpia quota, fes servir la <a href="sou-net-autonom/">calculadora de sou net</a>.'),
        ("I si em dono d'alta per primera vegada?",
         f'Si compleixes els requisits de la tarifa plana, el 2026 pagues 88,64 € al mes durant els primers 12 mesos, segons la <a href="{SS_GUIA}">guia de la Seguretat Social</a>. Aquesta calculadora fa servir la quota normal: mira els requisits i l\'estalvi a la <a href="tarifa-plana-autonoms-2026/">calculadora de la tarifa plana</a>.'),
        ("Quins impostos paga un autònom?",
         f'L\'IRPF, pel que guanya. Si és en estimació directa, l\'avança cada trimestre amb el <a href="model-130/">model 130</a>, excepte els professionals que l\'any anterior van tenir retenció en almenys el 70 % dels seus ingressos (<a href="{BOE_RIRPF}#a109">article 109 del Reglament de l\'IRPF</a>), i l\'ajusta a la declaració de la renda. '
         f'Si les seves factures porten IVA, l\'ingressa amb el <a href="model-303/">model 303</a> després de restar el de les seves despeses. A les Canàries s\'aplica l\'IGIC, i a Ceuta i Melilla, l\'IPSI. La quota d\'autònoms va a part: és la cotització a la Seguretat Social.'),
        ("Per què canvia el resultat segons la comunitat?",
         f'Perquè una part de l\'IRPF la fixa cada comunitat amb la seva pròpia escala. La quota d\'autònoms és igual a tot Espanya. El País Basc i Navarra no hi són perquè tenen el seu propi IRPF foral, i Ceuta i Melilla tampoc, perquè els seus residents apliquen una altra escala i una deducció del 60 % (<a href="{BOE_LIRPF}#a68">article 68.4 de la Llei de l\'IRPF</a>).'),
        ("Serveix per al 2027?",
         'La quota del 2027 sí: el resultat la mostra al costat de la del 2026. Amb les mateixes dades pots passar a un tram més alt, perquè en estimació directa simplificada les despeses de difícil justificació baixen del 10 % al 5 % (<a href="' + BOE_RIRPF + '#a30">article 30 del Reglament de l\'IRPF</a>). L\'IRPF i el que et queda al mes es calculen amb les normes del 2026.'),
        ("Què no inclou aquesta calculadora?",
         'La tarifa plana i altres bonificacions, altres rendes com un sou o lloguers, el mínim per fills, les deduccions i la tributació conjunta. La <a href="calculadora-irpf-autonoms/">calculadora d\'IRPF per comunitat</a> sí que té en compte els fills i les retencions.'),
        ("Deseu les meves dades?",
         'No. La pàgina no té registre ni galetes, i els imports que escrius no surten del teu navegador. Només comptem les visites de manera anònima amb GoatCounter, sense galetes: <a href="transparencia/">com es finança aquest web</a>.'),
    ],
    "aviso": "és una estimació orientativa i no substitueix el consell d'un assessor fiscal o laboral. Suposa un any sencer d'alta i només rendiments de la teva activitat com a autònom persona física. No inclou les deduccions autonòmiques de l'IRPF. Fonts, en castellà:",
    "fuentes": FUENTES,
}

PAGINAS = [INICIO_ES, INICIO_CA, *PAGINAS_ANTERIORES]
