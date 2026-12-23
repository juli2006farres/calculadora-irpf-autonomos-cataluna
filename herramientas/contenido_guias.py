"""Calculadora de rendimiento neto y guías para rellenar los modelos 130 y 303 del cuarto trimestre de 2026.

Fuentes comprobadas el 9 de diciembre de 2026: instrucciones del modelo 130 y del 303 (versión 2026, periodos 2T a
4T) en la sede de la Agencia Tributaria, ayuda PRE 303 (casillas 27, 28 a 45), manual de actividades económicas
(declaración negativa del 130), artículo 108 de la Ley del IVA y Real Decreto-ley 43/2026.
"""
from contenido import BOE_LIRPF, BOE_RDL_43_2026, BOE_RIRPF, FUENTE_RDL_43, MODALIDAD, campo, casilla, seleccion
from contenido_ampliacion import secciones
from contenido_extra import CLIENTE, INICIO
from contenido_novedades_2027 import PAGINAS as PAGINAS_ANTERIORES

AEAT_130 = ("https://sede.agenciatributaria.gob.es/Sede/impuestos-tasas/impuesto-sobre-renta-personas-fisicas/"
            "modelo-130-irpf______esionales-estimacion-directa-fraccionado_/instrucciones.html")
AEAT_303 = ("https://sede.agenciatributaria.gob.es/Sede/todas-gestiones/impuestos-tasas/iva/modelo-303-iva-autoliquidacion_/"
            "instrucciones-2026/instrucciones-02-12-2t-4t-2026.html")
AEAT_DOMICILIACION = "https://sede.agenciatributaria.gob.es/Sede/ayuda/calendario-contribuyente/calendario-contribuyente-2027/plazos-presentacion-autoliquidaciones-domiciliacion-bancaria.html"
AEAT_PRE303 = "https://sede.agenciatributaria.gob.es/Sede/iva/pre-303/2026/iva-deducible.html"
AEAT_PAGOS = ("https://sede.agenciatributaria.gob.es/Sede/ayuda/manuales-videos-folletos/manuales-practicos/"
              "folleto-actividades-economicas/3-impuesto-sobre-renta-personas-fisicas/3_7-pagos-fraccionados.html")
BOE_LGSS = "https://www.boe.es/buscar/act.php?id=BOE-A-2015-11724#a308"
BOE_RGCC = "https://www.boe.es/buscar/act.php?id=BOE-A-1996-1579#a44"
BOE_LGT = "https://www.boe.es/buscar/act.php?id=BOE-A-2003-23186#a27"
BOE_LIVA_108 = "https://www.boe.es/buscar/act.php?id=BOE-A-1992-28740#a108"
BOE_LIVA_115 = "https://www.boe.es/buscar/act.php?id=BOE-A-1992-28740#a115"

# Enlaces a otras páginas de la web, relativos a cada guía (todas están a un nivel en castellano y a dos en catalán).
RUTA = {
    "es": {"m130": "../modelo-130/", "m303": "../modelo-303/", "m130_2027": "../modelo-130-2027/", "iva_anual": "../iva-anual-autonomos-2027/",
           "sueldo": "../sueldo-neto-autonomo/", "cuota": "../cuota-autonomos-2026/", "tarifa": "../tarifa-plana-autonomos-2026/",
           "rendimiento": "../rendimiento-neto-autonomo/", "calendario": "../calendario-fiscal-autonomos-2027/"},
    "ca": {"m130": "../model-130/", "m303": "../model-303/", "m130_2027": "../model-130-2027/", "iva_anual": "../iva-anual-autonoms-2027/",
           "sueldo": "../sou-net-autonom/", "cuota": "../quota-autonoms-2026/", "tarifa": "../tarifa-plana-autonoms-2026/",
           "rendimiento": "../rendiment-net-autonom/", "calendario": "../calendari-fiscal-autonoms-2027/"},
}


def euros(valor):
    """1234.5 -> «1.234,50»."""
    entero, decimales = f"{valor:,.2f}".split(".")
    return entero.replace(",", ".") + "," + decimales


def tabla(cabecera, filas, fuertes=(), clase="tabla-ancha calendario"):
    """Tabla de la guía. Con «calendario», texto a la izquierda y la última columna (la cifra) a la derecha;
    sin él, todas las cifras a la derecha."""
    cab = "".join(f"<th>{c}</th>" for c in cabecera)
    cuerpo = []
    for i, celdas in enumerate(filas):
        marca = ' class="fuerte"' if i in fuertes else ""
        cuerpo.append(f"        <tr{marca}>" + "".join(f"<td>{c}</td>" for c in celdas) + "</tr>")
    return f"""<div class="{clase}">
    <table>
      <thead><tr>{cab}</tr></thead>
      <tbody>
{chr(10).join(cuerpo)}
      </tbody>
    </table>
    </div>"""


def lista(items):
    return '<ul class="lista">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def tarjeta(titulo, contenido):
    return f"""<section class="tarjeta">
    <h2>{titulo}</h2>
    {contenido}
  </section>"""


# ---------------------------------------------------------------- Calculadora de rendimiento neto
def formulario_rendimiento(lang):
    t = {
        "es": ("Tus datos de 2026", "Ingresos anuales (€)", "Lo que facturas en el año, sin IVA.",
               "Gastos deducibles (€)", "Sin IVA y sin contar las cuotas de autónomo.",
               "Cuota de autónomos al mes (€)", "Déjala vacía para usar la cuota mínima de tu tramo.", "Mínima de tu tramo",
               "Estimación en el IRPF", "La simplificada se aplica si el año anterior facturaste como máximo 600.000 € y no has renunciado a ella (art. 28 del Reglamento del IRPF)."),
        "ca": ("Les teves dades del 2026", "Ingressos anuals (€)", "El que factures en l'any, sense IVA.",
               "Despeses deduïbles (€)", "Sense IVA i sense comptar les quotes d'autònom.",
               "Quota d'autònoms al mes (€)", "Deixa-la buida per fer servir la quota mínima del teu tram.", "Mínima del teu tram",
               "Estimació a l'IRPF", "La simplificada s'aplica si l'any anterior vas facturar com a màxim 600.000 € i no hi has renunciat (art. 28 del Reglament de l'IRPF)."),
    }[lang]
    cab, ing, ing_a, gas, gas_a, cuo, cuo_a, cuo_p, mod, mod_a = t
    return f"""    <h2>{cab}</h2>
    <div class="rejilla">
{campo("ingresos", ing, ing_a, "40000")}
{campo("gastos", gas, gas_a, "5000")}
{campo("cuota", cuo, cuo_a, "", f' placeholder="{cuo_p}"')}
{seleccion("modalidad", mod, MODALIDAD[lang], mod_a)}
    </div>
{casilla("inicio", *INICIO[lang])}
{casilla("cliente", *CLIENTE[lang])}"""


FUENTES_RENDIMIENTO = [
    ("Ley del IRPF, artículos 28, 30 y 32 (BOE)", BOE_LIRPF),
    ("Reglamento del IRPF, artículo 30: estimación directa simplificada (BOE)", BOE_RIRPF + "#a30"),
    FUENTE_RDL_43,
    ("Ley General de la Seguridad Social, artículo 308 (BOE)", BOE_LGSS),
    ("Reglamento general de cotización, artículos 44 y 46 (BOE)", BOE_RGCC),
    ("Instrucciones del modelo 130: casilla 0224 de la renta (Agencia Tributaria)", AEAT_130),
]

RENDIMIENTO_ES = {
    "lang": "es",
    "clave": "rendimiento",
    "script": "rendimiento-app.js",
    "titulo": "Calculadora rendimiento neto autónomo 2026 · IRPF y cuota",
    "descripcion": "Calcula gratis tu rendimiento neto de autónomo en 2026, paso a paso: el que declaras en el IRPF y el que usa la Seguridad Social para tu tramo de cuota.",
    "og_titulo": "Calculadora de rendimiento neto de autónomo 2026",
    "og_descripcion": "Tu rendimiento neto para el IRPF y para la cuota de autónomos, paso a paso.",
    "h1": "Calculadora de rendimiento neto de autónomo 2026",
    "entradilla": "Calcula paso a paso tu rendimiento neto: el que declaras en la renta y el que usa la Seguridad Social para tu tramo de cuota, con los gastos de difícil justificación de 2026.",
    "formulario": formulario_rendimiento("es"),
    "faq": [
        ("¿Qué es el rendimiento neto de un autónomo?",
         "Es lo que ganas con tu actividad: lo que facturas sin IVA menos los gastos deducibles, incluida la cuota de autónomos. Es la cifra que declaras en la renta y, con unos ajustes, la que usa la Seguridad Social para fijar tu tramo de cuota."),
        ("¿Cómo se calcula en estimación directa simplificada?",
         f'A los ingresos se les restan los gastos de la actividad y las cuotas de autónomo, y a lo que queda, los gastos de difícil justificación: en 2026, el 10 %, con un máximo de 3.000 € al año, según el <a href="{BOE_RDL_43_2026}">Real Decreto-ley 43/2026</a>. En 2025 eran el 5 % y 2.000 €. No se aplican en estimación directa normal ni si te aplicas la reducción para autónomos dependientes.'),
        ("¿Es el mismo rendimiento para Hacienda que para la Seguridad Social?",
         f'No del todo. La Seguridad Social parte del rendimiento neto del IRPF, le vuelve a sumar las cuotas de autónomo y resta un 7 % por gastos genéricos (un 3 % los autónomos societarios), según el <a href="{BOE_LGSS}">artículo 308 de la Ley General de la Seguridad Social</a>. Después lo divide entre los días del año y lo multiplica por 30: ese promedio mensual decide tu tramo.'),
        ("¿Cuál es el rendimiento neto de un autónomo que factura 40.000 € al año?",
         "Con 5.000 € de gastos, en estimación directa simplificada y con la cuota mínima de su tramo (427,21 € al mes), su rendimiento neto de 2026 es de 26.886,13 €: 40.000 € menos 5.000 € de gastos, 5.126,52 € de cuotas y 2.987,35 € de gastos de difícil justificación. Para la Seguridad Social es de 29.771,76 €, un promedio de 2.446,99 € al mes, que corresponde al tramo 7."),
        ("¿Dónde aparece en la declaración de la renta?",
         f'En el apartado de actividades económicas en estimación directa, en la casilla 0224, que recoge el rendimiento neto antes de las reducciones, según las <a href="{AEAT_130}">instrucciones del modelo 130</a>. Esa cifra decide también la minoración del modelo 130 del año siguiente: si es de 12.000 € o menos, restas entre 25 € y 100 € cada trimestre.'),
        ("¿Qué reducciones se aplican después?",
         "Tres, según el artículo 32 de la Ley del IRPF: la de autónomos dependientes, para quien trabaja para un solo cliente no vinculado; la de rendimientos bajos, si tus rentas no llegan a 12.000 €, y la del 20 % por inicio de actividad, el primer año con beneficios y el siguiente. Rebajan lo que tributa en el IRPF, pero no el rendimiento que usa la Seguridad Social."),
        ("¿Qué gastos puedo restar?",
         "Los necesarios para tu actividad, justificados con factura y anotados en tus libros: por ejemplo, el material, el alquiler del local, la gestoría, la publicidad o la cuota de autónomos. Escríbelos sin IVA si presentas el modelo 303, porque ese IVA ya lo recuperas allí."),
        ("¿Y cuánto me queda después del IRPF?",
         f'Usa la <a href="{RUTA["es"]["sueldo"]}">calculadora de sueldo neto</a>, que parte de este rendimiento y resta el IRPF de tu comunidad. Para ver solo la cuota de cada tramo, tienes la <a href="{RUTA["es"]["cuota"]}">calculadora de cuota de autónomos</a>.'),
    ],
    "aviso": "es una estimación orientativa y no sustituye el consejo de un asesor fiscal. Supone que trabajas todo 2026 como autónomo y no incluye la estimación objetiva (módulos), los rendimientos irregulares ni a los autónomos societarios. Fuentes:",
    "fuentes": FUENTES_RENDIMIENTO,
}

RENDIMIENTO_CA = {
    "lang": "ca",
    "clave": "rendimiento",
    "script": "rendimiento-app.js",
    "titulo": "Calculadora rendiment net autònom 2026 · IRPF i quota",
    "descripcion": "Calcula gratis el teu rendiment net d'autònom el 2026, pas a pas: el que declares a l'IRPF i el que fa servir la Seguretat Social per al teu tram de quota.",
    "og_titulo": "Calculadora de rendiment net d'autònom 2026",
    "og_descripcion": "El teu rendiment net per a l'IRPF i per a la quota d'autònoms, pas a pas.",
    "h1": "Calculadora de rendiment net d'autònom 2026",
    "entradilla": "Calcula pas a pas el teu rendiment net: el que declares a la renda i el que fa servir la Seguretat Social per al teu tram de quota, amb les despeses de difícil justificació del 2026.",
    "formulario": formulario_rendimiento("ca"),
    "faq": [
        ("Què és el rendiment net d'un autònom?",
         "És el que guanyes amb la teva activitat: el que factures sense IVA menys les despeses deduïbles, inclosa la quota d'autònoms. És la xifra que declares a la renda i, amb uns ajustos, la que fa servir la Seguretat Social per fixar el teu tram de quota."),
        ("Com es calcula en estimació directa simplificada?",
         f'Als ingressos se\'ls resten les despeses de l\'activitat i les quotes d\'autònom, i al que queda, les despeses de difícil justificació: el 2026, el 10 %, amb un màxim de 3.000 € l\'any, segons el <a href="{BOE_RDL_43_2026}">Reial decret llei 43/2026</a>. El 2025 eren el 5 % i 2.000 €. No s\'apliquen en estimació directa normal ni si t\'apliques la reducció per a autònoms dependents.'),
        ("És el mateix rendiment per a Hisenda que per a la Seguretat Social?",
         f'No del tot. La Seguretat Social parteix del rendiment net de l\'IRPF, hi torna a sumar les quotes d\'autònom i resta un 7 % per despeses genèriques (un 3 % els autònoms societaris), segons l\'<a href="{BOE_LGSS}">article 308 de la Llei general de la Seguretat Social</a>. Després el divideix entre els dies de l\'any i el multiplica per 30: aquesta mitjana mensual decideix el teu tram.'),
        ("Quin és el rendiment net d'un autònom que factura 40.000 € l'any?",
         "Amb 5.000 € de despeses, en estimació directa simplificada i amb la quota mínima del seu tram (427,21 € al mes), el seu rendiment net del 2026 és de 26.886,13 €: 40.000 € menys 5.000 € de despeses, 5.126,52 € de quotes i 2.987,35 € de despeses de difícil justificació. Per a la Seguretat Social és de 29.771,76 €, una mitjana de 2.446,99 € al mes, que correspon al tram 7."),
        ("On apareix a la declaració de la renda?",
         f'A l\'apartat d\'activitats econòmiques en estimació directa, a la casella 0224, que recull el rendiment net abans de les reduccions, segons les <a href="{AEAT_130}">instruccions del model 130</a>. Aquesta xifra decideix també la minoració del model 130 de l\'any següent: si és de 12.000 € o menys, restes entre 25 € i 100 € cada trimestre.'),
        ("Quines reduccions s'apliquen després?",
         "Tres, segons l'article 32 de la Llei de l'IRPF: la d'autònoms dependents, per a qui treballa per a un sol client no vinculat; la de rendiments baixos, si les teves rendes no arriben a 12.000 €, i la del 20 % per inici d'activitat, el primer any amb beneficis i el següent. Rebaixen el que tributa a l'IRPF, però no el rendiment que fa servir la Seguretat Social."),
        ("Quines despeses puc restar?",
         "Les necessàries per a la teva activitat, justificades amb factura i anotades als teus llibres: per exemple, el material, el lloguer del local, la gestoria, la publicitat o la quota d'autònoms. Escriu-les sense IVA si presentes el model 303, perquè aquest IVA ja el recuperes allà."),
        ("I quant em queda després de l'IRPF?",
         f'Fes servir la <a href="{RUTA["ca"]["sueldo"]}">calculadora de sou net</a>, que parteix d\'aquest rendiment i resta l\'IRPF de la teva comunitat. Per veure només la quota de cada tram, tens la <a href="{RUTA["ca"]["cuota"]}">calculadora de quota d\'autònoms</a>.'),
    ],
    "aviso": "és una estimació orientativa i no substitueix el consell d'un assessor fiscal. Suposa que treballes tot el 2026 com a autònom i no inclou l'estimació objectiva (mòduls), els rendiments irregulars ni els autònoms societaris. Fonts, en castellà:",
    "fuentes": FUENTES_RENDIMIENTO,
}


# ---------------------------------------------------------------- Guía del modelo 130
# Ejemplo calculado con modelo130/calculo.js: 10.000 € de ingresos, 2.500 € de gastos y 450 € de retenciones
# cada trimestre, en simplificada y sin minoración. Lo comprueba test/calculos.test.mjs.
EJEMPLO_130 = [  # trimestre, casilla 03, 04, 05, 06, 07
    (1, 7125, 1425, 0, 450, 975),
    (2, 14250, 2850, 975, 900, 975),
    (3, 21375, 4275, 1950, 1350, 975),
    (4, 27000, 5400, 2925, 1800, 675),
]
CASILLAS_130 = {  # casilla: (es, ca, importe del ejemplo en el cuarto trimestre o None)
    "01": ("Ingresos de la actividad desde el 1 de enero, sin IVA.", "Ingressos de l'activitat des de l'1 de gener, sense IVA.", 40000),
    "02": ("Gastos deducibles desde el 1 de enero, sin IVA. Incluye las cuotas de autónomo, las amortizaciones y, en simplificada, los gastos de difícil justificación.",
           "Despeses deduïbles des de l'1 de gener, sense IVA. Inclou les quotes d'autònom, les amortitzacions i, en simplificada, les despeses de difícil justificació.", 13000),
    "03": ("Rendimiento: casilla 01 menos casilla 02. Puede ser negativo.", "Rendiment: casella 01 menys casella 02. Pot ser negatiu.", 27000),
    "04": ("El 20 % de la casilla 03 si es positiva; si no, cero.", "El 20 % de la casella 03 si és positiva; si no, zero.", 5400),
    "05": ("Lo que salió a pagar en la casilla 07 de los trimestres anteriores del año (solo las positivas), menos lo restado en sus casillas 16.",
           "El que va sortir a pagar a la casella 07 dels trimestres anteriors de l'any (només les positives), menys el que vas restar a les seves caselles 16.", 2925),
    "06": ("Retenciones de tus facturas desde el 1 de enero.", "Retencions de les teves factures des de l'1 de gener.", 1800),
    "07": ("Casilla 04 menos las casillas 05 y 06.", "Casella 04 menys les caselles 05 i 06.", 675),
    "08 a 11": ("Solo para actividades agrícolas, ganaderas, forestales y pesqueras: se dejan en blanco.",
                "Només per a activitats agrícoles, ramaderes, forestals i pesqueres: es deixen en blanc.", None),
    "12": ("Suma de las casillas 07 y 11. Si es negativa, cero.", "Suma de les caselles 07 i 11. Si és negativa, zero.", 675),
    "13": ("Minoración: 100 €, 75 €, 50 € o 25 € si tu rendimiento neto del año anterior fue de 12.000 € o menos.",
           "Minoració: 100 €, 75 €, 50 € o 25 € si el teu rendiment net de l'any anterior va ser de 12.000 € o menys.", 0),
    "14": ("Casilla 12 menos casilla 13. Puede ser negativa.", "Casella 12 menys casella 13. Pot ser negativa.", 675),
    "15": ("Resultados negativos de trimestres anteriores del año que aún no hayas restado, sin pasar de la casilla 14.",
           "Resultats negatius de trimestres anteriors de l'any que encara no hagis restat, sense passar de la casella 14.", 0),
    "16": ("Deducción por la hipoteca de tu vivienda habitual: solo si la compraste antes de 2013 y prevés ingresar menos de 33.007,20 € al año, entre otros requisitos.",
           "Deducció per la hipoteca del teu habitatge habitual: només si el vas comprar abans del 2013 i preveus ingressar menys de 33.007,20 € l'any, entre altres requisits.", 0),
    "17": ("Casilla 14 menos las casillas 15 y 16.", "Casella 14 menys les caselles 15 i 16.", 675),
    "18": ("Solo en una declaración complementaria: lo que salió a ingresar en la anterior.", "Només en una declaració complementària: el que va sortir a ingressar a l'anterior.", 0),
    "19": ("Resultado: casilla 17 menos casilla 18.", "Resultat: casella 17 menys casella 18.", 675),
}


def cuerpo_guia_130(lang):
    r = RUTA[lang]
    es = lang == "es"
    antes = lista([
        "Lo presentan los autónomos en estimación directa, normal o simplificada. No lo presentan los profesionales que el año anterior tuvieron retención en al menos el 70 % de sus ingresos."
        if es else "El presenten els autònoms en estimació directa, normal o simplificada. No el presenten els professionals que l'any anterior van tenir retenció en almenys el 70 % dels seus ingressos.",
        "El del cuarto trimestre de 2026 se presenta del 1 de enero al 1 de febrero de 2027: el plazo normal acaba el 30 de enero, que cae en sábado. Si domicilias el pago, tienes hasta el 27 de enero."
        if es else "El del quart trimestre del 2026 es presenta de l'1 de gener a l'1 de febrer del 2027: el termini normal acaba el 30 de gener, que cau en dissabte. Si domicilies el pagament, tens fins al 27 de gener.",
        "Se presenta por internet, en la sede electrónica de la Agencia Tributaria, con certificado electrónico o Cl@ve."
        if es else "Es presenta per internet, a la seu electrònica de l'Agència Tributària, amb certificat electrònic o Cl@ve.",
        "<strong>Los importes son acumulados</strong>: desde el 1 de enero hasta el último día del trimestre, no solo los del trimestre."
        if es else "<strong>Els imports són acumulats</strong>: des de l'1 de gener fins a l'últim dia del trimestre, no només els del trimestre.",
        "Se presenta aunque no salga nada a pagar: es una declaración «negativa»."
        if es else "Es presenta encara que no surti res a pagar: és una declaració «negativa».",
    ])
    filas = [(f"<strong>{c}</strong>", (txt_es if es else txt_ca), "—" if imp is None else euros(imp).replace(" ", "&nbsp;"))
             for c, (txt_es, txt_ca, imp) in CASILLAS_130.items()]
    casillas = tabla(("Casilla" if es else "Casella", "Qué va" if es else "Què hi va", "Ejemplo 4T" if es else "Exemple 4T"),
                     filas, fuertes=(len(filas) - 1,), clase="tabla-ancha calendario casillas")
    filas_ej = [(f"{t}T", euros(c03), euros(c04), euros(c05), euros(c06), euros(c07)) for t, c03, c04, c05, c06, c07 in EJEMPLO_130]
    ejemplo = tabla(("Trimestre", "Rendimiento (03)" if es else "Rendiment (03)", "20 % (04)", "Pagado antes (05)" if es else "Pagat abans (05)",
                     "Retenciones (06)" if es else "Retencions (06)", "A pagar (07)"), filas_ej, clase="tabla-ancha")
    if es:
        intro_casillas = ("El modelo tiene tres apartados: el I para las actividades en estimación directa, el II para las agrícolas y el III con el resultado. "
                          "La columna de la derecha es el ejemplo de más abajo.")
        intro_ej = ("Una diseñadora en estimación directa simplificada factura 10.000 € cada trimestre, sin IVA. 3.000 € de cada trimestre son para empresas, "
                    "que le retienen el 15 %: 450 €. Como en 2025 también tuvo retención solo el 30 % de sus ingresos, tiene que presentar el modelo 130. Sus gastos, incluida "
                    "la cuota de autónomos, son de 2.500 € por trimestre, y en 2025 ganó más de 12.000 €, así que no tiene minoración. Todas las cifras son acumuladas:")
        nota_ej = (f'En los tres primeros trimestres de 2026 los gastos de difícil justificación son el 5 %, con un máximo de 2.000 € al año, y en el cuarto, el 10 %, '
                   f'con un máximo de 3.000 €, por el <a href="{BOE_RDL_43_2026}">Real Decreto-ley 43/2026</a>. Por eso el último pago es más bajo: en el cuarto trimestre '
                   f'la casilla 02 suma 3.000 € de gastos de difícil justificación en lugar de 1.500 €. Para hacer tus cuentas, usa la '
                   f'<a href="{r["m130"]}">calculadora del modelo 130</a>, que ya lo aplica.')
        errores = lista([
            "Poner solo lo del trimestre: las casillas 01, 02 y 06 son acumuladas desde el 1 de enero.",
            "Incluir el IVA en los ingresos o en los gastos: el IVA va en el modelo 303.",
            "Olvidar la cuota de autónomos en los gastos de la casilla 02.",
            "No restar en la casilla 05 lo que ya pagaste en los trimestres anteriores.",
            "Aplicar en el cuarto trimestre de 2026 el 5 % de gastos de difícil justificación en lugar del 10 %.",
            "Pensar que un resultado negativo del cuarto trimestre pasa al año siguiente: se presenta como «negativa» y lo pagado de más se descuenta en la renta.",
        ])
        en_2027 = (f'El <a href="{BOE_RDL_43_2026}">Real Decreto-ley 43/2026</a>, pendiente de convalidación por el Congreso, baja el pago al 19 % si en 2025 facturaste menos de 250.000 €, '
                   f'deja de exigir el modelo 130 a algunos y permite que Hacienda calcule el pago y lo cargue en tu cuenta. Compruébalo en la '
                   f'<a href="{r["m130_2027"]}">calculadora del modelo 130 en 2027</a>. Todos los plazos del año están en el <a href="{r["calendario"]}">calendario fiscal 2027</a>.')
        titulos = ("Antes de empezar", "Casilla a casilla", "Ejemplo: los cuatro trimestres de 2026", "Errores que hay que evitar", "¿Y en 2027?")
    else:
        intro_casillas = ("El model té tres apartats: el I per a les activitats en estimació directa, el II per a les agrícoles i el III amb el resultat. "
                          "La columna de la dreta és l'exemple de més avall.")
        intro_ej = ("Una dissenyadora en estimació directa simplificada factura 10.000 € cada trimestre, sense IVA. 3.000 € de cada trimestre són per a empreses, "
                    "que li retenen el 15 %: 450 €. Com que el 2025 també va tenir retenció només el 30 % dels seus ingressos, ha de presentar el model 130. Les seves despeses, inclosa "
                    "la quota d'autònoms, són de 2.500 € per trimestre, i el 2025 va guanyar més de 12.000 €, així que no té minoració. Totes les xifres són acumulades:")
        nota_ej = (f'Els tres primers trimestres del 2026 les despeses de difícil justificació són el 5 %, amb un màxim de 2.000 € l\'any, i el quart, el 10 %, '
                   f'amb un màxim de 3.000 €, pel <a href="{BOE_RDL_43_2026}">Reial decret llei 43/2026</a>. Per això l\'últim pagament és més baix: el quart trimestre '
                   f'la casella 02 suma 3.000 € de despeses de difícil justificació en lloc de 1.500 €. Per fer els teus comptes, fes servir la '
                   f'<a href="{r["m130"]}">calculadora del model 130</a>, que ja ho aplica.')
        errores = lista([
            "Posar només els imports del trimestre: les caselles 01, 02 i 06 són acumulades des de l'1 de gener.",
            "Incloure l'IVA als ingressos o a les despeses: l'IVA va al model 303.",
            "Oblidar la quota d'autònoms a les despeses de la casella 02.",
            "No restar a la casella 05 el que ja vas pagar els trimestres anteriors.",
            "Aplicar al quart trimestre del 2026 el 5 % de despeses de difícil justificació en lloc del 10 %.",
            "Pensar que un resultat negatiu del quart trimestre passa a l'any següent: es presenta com a «negativa» i el que s'ha pagat de més es descompta a la renda.",
        ])
        en_2027 = (f'El <a href="{BOE_RDL_43_2026}">Reial decret llei 43/2026</a>, pendent de convalidació pel Congrés, abaixa el pagament al 19 % si el 2025 vas facturar menys de 250.000 €, '
                   f'deixa d\'exigir el model 130 a alguns i permet que Hisenda calculi el pagament i el carregui al teu compte. Comprova-ho a la '
                   f'<a href="{r["m130_2027"]}">calculadora del model 130 el 2027</a>. Tots els terminis de l\'any són al <a href="{r["calendario"]}">calendari fiscal 2027</a>.')
        titulos = ("Abans de començar", "Casella a casella", "Exemple: els quatre trimestres del 2026", "Errors que cal evitar", "I el 2027?")
    ejemplo2, presentar, corregir = secciones("guia130", lang)
    return "\n\n  ".join([
        tarjeta(titulos[0], antes),
        tarjeta(titulos[1], f"<p>{intro_casillas}</p>\n    {casillas}"),
        tarjeta(titulos[2], f"<p>{intro_ej}</p>\n    {ejemplo}\n    <p class=\"nota\">{nota_ej}</p>"),
        ejemplo2, presentar,
        tarjeta(titulos[3], errores),
        corregir,
        tarjeta(titulos[4], f"<p>{en_2027}</p>"),
    ])


FUENTES_130 = [
    ("Instrucciones del modelo 130 (Agencia Tributaria)", AEAT_130),
    ("Manual de actividades económicas: pagos fraccionados (Agencia Tributaria)", AEAT_PAGOS),
    ("Reglamento del IRPF, artículos 109 y 110 (BOE)", BOE_RIRPF + "#a110"),
    ("Real Decreto-ley 43/2026: gastos de difícil justificación de 2026 y novedades de 2027 (BOE)", BOE_RDL_43_2026),
    ("Plazos para presentar y domiciliar en 2027 (Agencia Tributaria)", AEAT_DOMICILIACION),
    ("Ley General Tributaria, artículo 27: recargos por presentar tarde (BOE)", BOE_LGT),
]

GUIA130_ES = {
    "lang": "es",
    "clave": "guia130",
    "articulo": True,
    "cuerpo": cuerpo_guia_130("es"),
    "titulo": "Cómo rellenar el modelo 130 casilla a casilla · 4T 2026",
    "descripcion": "Cómo rellenar el modelo 130 del 4T de 2026: qué va en cada casilla, dos ejemplos con números, cómo presentarlo y corregirlo, y qué errores evitar.",
    "og_titulo": "Cómo rellenar el modelo 130: guía casilla a casilla",
    "og_descripcion": "Qué va en cada casilla del modelo 130, con un ejemplo de los cuatro trimestres de 2026.",
    "h1": "Cómo rellenar el modelo 130: guía casilla a casilla",
    "entradilla": "Qué va en cada casilla del pago trimestral del IRPF, con dos ejemplos de los cuatro trimestres de 2026, cómo presentarlo en la sede de la Agencia Tributaria, cómo corregirlo si te equivocas y los errores que hay que evitar.",
    "faq": [
        ("¿Cuándo se presenta el modelo 130 del cuarto trimestre de 2026?",
         "Del 1 de enero al 1 de febrero de 2027. El plazo normal acaba el 30 de enero, pero en 2027 cae en sábado y pasa al lunes siguiente. Si domicilias el pago, tienes hasta el 27 de enero."),
        ("¿Tengo que presentarlo si no he facturado nada?",
         f'Sí, si estás obligado a presentarlo. Cuando no sale nada a pagar se presenta una declaración negativa, como indica el <a href="{AEAT_PAGOS}">manual de la Agencia Tributaria</a>.'),
        ("¿La cuota de autónomos va en el modelo 130?",
         "Sí, como gasto deducible en la casilla 02, sumada al resto de gastos desde el 1 de enero."),
        ("¿Qué pasa si me sale negativo?",
         "En los tres primeros trimestres se marca «a deducir» y lo restas en la casilla 15 de los siguientes trimestres del año. En el cuarto se marca «negativa» y ya no se traslada: si pagaste de más durante el año, lo recuperas en la declaración de la renta."),
        ("¿Cómo se paga?",
         "Al presentarlo puedes domiciliar el pago o pagar al momento con cargo en cuenta, con tarjeta o con Bizum, según las instrucciones de la Agencia Tributaria."),
        ("¿Qué pasa si lo presento tarde?",
         f'Si lo presentas tarde por tu cuenta, sin que Hacienda te lo haya pedido, pagas un recargo del 1 % más un 1 % por cada mes completo de retraso, y a partir de los 12 meses un 15 % más intereses, según el <a href="{BOE_LGT}">artículo 27 de la Ley General Tributaria</a>. Si te lo reclama Hacienda, puede haber además una sanción.'),
    ],
    "aviso": "es una guía orientativa y no sustituye las instrucciones oficiales ni el consejo de un asesor fiscal. No trata la estimación objetiva (módulos, modelo 131), las actividades agrícolas ni los casos de Ceuta, Melilla y La Palma, con otros porcentajes. Fuentes:",
    "fuentes": FUENTES_130,
}

GUIA130_CA = {
    "lang": "ca",
    "clave": "guia130",
    "articulo": True,
    "cuerpo": cuerpo_guia_130("ca"),
    "titulo": "Com omplir el model 130 casella a casella · 4T 2026",
    "descripcion": "Com omplir el model 130 del 4T del 2026: què hi va a cada casella, dos exemples amb números, com presentar-lo i corregir-lo, i quins errors cal evitar.",
    "og_titulo": "Com omplir el model 130: guia casella a casella",
    "og_descripcion": "Què hi va a cada casella del model 130, amb un exemple dels quatre trimestres del 2026.",
    "h1": "Com omplir el model 130: guia casella a casella",
    "entradilla": "Què hi va a cada casella del pagament trimestral de l'IRPF, amb dos exemples dels quatre trimestres del 2026, com presentar-lo a la seu de l'Agència Tributària, com corregir-lo si t'equivoques i els errors que cal evitar.",
    "faq": [
        ("Quan es presenta el model 130 del quart trimestre del 2026?",
         "De l'1 de gener a l'1 de febrer del 2027. El termini normal acaba el 30 de gener, però el 2027 cau en dissabte i passa al dilluns següent. Si domicilies el pagament, tens fins al 27 de gener."),
        ("L'he de presentar si no he facturat res?",
         f'Sí, si estàs obligat a presentar-lo. Quan no surt res a pagar es presenta una declaració negativa, com indica el <a href="{AEAT_PAGOS}">manual de l\'Agència Tributària</a>.'),
        ("La quota d'autònoms va al model 130?",
         "Sí, com a despesa deduïble a la casella 02, sumada a la resta de despeses des de l'1 de gener."),
        ("Què passa si em surt negatiu?",
         "Els tres primers trimestres es marca «a deduir» i el restes a la casella 15 dels trimestres següents de l'any. El quart es marca «negativa» i ja no es trasllada: si vas pagar de més durant l'any, ho recuperes a la declaració de la renda."),
        ("Com es paga?",
         "En presentar-lo pots domiciliar el pagament o pagar al moment amb càrrec en compte, amb targeta o amb Bizum, segons les instruccions de l'Agència Tributària."),
        ("Què passa si el presento tard?",
         f'Si el presentes tard pel teu compte, sense que Hisenda te l\'hagi demanat, pagues un recàrrec de l\'1 % més un 1 % per cada mes complet de retard, i a partir dels 12 mesos un 15 % més interessos, segons l\'<a href="{BOE_LGT}">article 27 de la Llei general tributària</a>. Si t\'ho reclama Hisenda, hi pot haver a més una sanció.'),
    ],
    "aviso": "és una guia orientativa i no substitueix les instruccions oficials ni el consell d'un assessor fiscal. No tracta l'estimació objectiva (mòduls, model 131), les activitats agrícoles ni els casos de Ceuta, Melilla i La Palma, amb altres percentatges. Fonts, en castellà:",
    "fuentes": FUENTES_130,
}


# ---------------------------------------------------------------- Guía del modelo 303
# Ejemplo calculado con modelo303/calculo.js: 12.000 € de base al 21 %, 2.800 € de gastos al 21 % y 150 € pendientes
# de compensar del tercer trimestre. Lo comprueba test/calculos.test.mjs.
CASILLAS_303 = [  # (casilla, es, ca, ejemplo o None, fuerte)
    ("01 a 03", "Base, tipo y cuota de lo que facturas al 4 %.", "Base, tipus i quota del que factures al 4 %.", None, False),
    ("04 a 06", "Base, tipo y cuota de lo que facturas al 10 %.", "Base, tipus i quota del que factures al 10 %.", None, False),
    ("07 a 09", "Base, tipo y cuota de lo que facturas al 21 %.", "Base, tipus i quota del que factures al 21 %.", "12.000,00<br>21&nbsp;%<br>2.520,00", False),
    ("150 a 152", "Lo que facturas al 0 %.", "El que factures al 0 %.", None, False),
    ("10 y 11", "Compras a empresas de otros países de la UE que te facturan sin IVA, como publicidad o programas: tú calculas su IVA aquí y lo deduces en las casillas 36 a 39.",
     "Compres a empreses d'altres països de la UE que et facturen sense IVA, com publicitat o programes: tu en calcules l'IVA aquí i el dedueixes a les caselles 36 a 39.", None, False),
    ("27", "Total del IVA devengado: la suma de las cuotas anteriores.", "Total de l'IVA meritat: la suma de les quotes anteriors.", "2.520,00", True),
    ("28 y 29", "Base y cuota del IVA de tus gastos corrientes en España, con factura a tu nombre.",
     "Base i quota de l'IVA de les teves despeses corrents a Espanya, amb factura al teu nom.", "2.800,00<br>588,00", False),
    ("30 y 31", "Lo mismo para los bienes de inversión: los que usas más de un año y cuestan 3.005,06 € o más.",
     "El mateix per als béns d'inversió: els que fas servir més d'un any i costen 3.005,06 € o més.", None, False),
    ("45", "Total del IVA deducible: la suma de las cuotas que puedes deducir.", "Total de l'IVA deduïble: la suma de les quotes que pots deduir.", "588,00", True),
    ("46", "Resultado del régimen general: casilla 27 menos casilla 45.", "Resultat del règim general: casella 27 menys casella 45.", "1.932,00", True),
    ("64 a 66", "Suma de resultados. Si solo tributas en territorio común, la 65 es el 100 % y la 66 coincide con la 64.",
     "Suma de resultats. Si només tributes en territori comú, la 65 és el 100 % i la 66 coincideix amb la 64.", "1.932,00", False),
    ("110", "IVA a compensar que te quedaba de trimestres anteriores.", "IVA a compensar que et quedava de trimestres anteriors.", "150,00", False),
    ("78", "La parte de la casilla 110 que aplicas en este trimestre.", "La part de la casella 110 que apliques en aquest trimestre.", "150,00", False),
    ("87", "Lo que sigue pendiente para más adelante: casilla 110 menos casilla 78.", "El que queda pendent per a més endavant: casella 110 menys casella 78.", "0,00", False),
    ("69", "Resultado: 66 + 77 − 78 + 68 + 108. Si no usas las casillas 77, 68 ni 108, es la 66 menos la 78.", "Resultat: 66 + 77 − 78 + 68 + 108. Si no fas servir les caselles 77, 68 ni 108, és la 66 menys la 78.", "1.782,00", False),
    ("71", "Resultado de la liquidación: 69 − 70 + 109. Las casillas 70 y 109 solo se usan en las rectificativas.",
     "Resultat de la liquidació: 69 − 70 + 109. Les caselles 70 i 109 només es fan servir en les rectificatives.", "1.782,00", True),
    ("59", "Información: servicios y entregas a empresas de otros países de la UE, sin IVA.",
     "Informació: serveis i lliuraments a empreses d'altres països de la UE, sense IVA.", None, False),
    ("120", "Información: otros servicios que no tributan en España, como los que prestas a empresas de fuera de la UE.",
     "Informació: altres serveis que no tributen a Espanya, com els que prestes a empreses de fora de la UE.", None, False),
]


def cuerpo_guia_303(lang):
    r = RUTA[lang]
    es = lang == "es"
    antes = lista([
        "Es la declaración trimestral del IVA: ingresas el IVA que has cobrado en tus facturas menos el que has pagado en los gastos de tu actividad."
        if es else "És la declaració trimestral de l'IVA: ingresses l'IVA que has cobrat a les teves factures menys el que has pagat a les despeses de la teva activitat.",
        "El del cuarto trimestre de 2026 se presenta del 1 de enero al 1 de febrero de 2027, porque el 30 de enero cae en sábado. En el mismo plazo se presenta, en general, el modelo 390, el resumen anual del IVA."
        if es else "El del quart trimestre del 2026 es presenta de l'1 de gener a l'1 de febrer del 2027, perquè el 30 de gener cau en dissabte. En el mateix termini es presenta, en general, el model 390, el resum anual de l'IVA.",
        "Se presenta por internet con certificado electrónico, Cl@ve o eIDAS."
        if es else "Es presenta per internet amb certificat electrònic, Cl@ve o eIDAS.",
        "<strong>Al contrario que en el modelo 130, los importes son solo los del trimestre</strong>, no acumulados."
        if es else "<strong>Al contrari que al model 130, els imports són només els del trimestre</strong>, no acumulats.",
        "Si en el trimestre no has cobrado ni pagado IVA, se presenta igual, marcando «sin actividad»."
        if es else "Si en el trimestre no has cobrat ni pagat IVA, es presenta igualment, marcant «sense activitat».",
    ])
    filas, fuertes = [], []
    for i, (c, txt_es, txt_ca, ej, fuerte) in enumerate(CASILLAS_303):
        filas.append((f"<strong>{c if es else c.replace(' y ', ' i ')}</strong>", txt_es if es else txt_ca, "—" if ej is None else ej.replace(" ", "&nbsp;")))
        if fuerte:
            fuertes.append(i)
    casillas = tabla(("Casilla" if es else "Casella", "Qué va" if es else "Què hi va", "Ejemplo 4T" if es else "Exemple 4T"), filas, fuertes=tuple(fuertes), clase="tabla-ancha calendario casillas")
    if es:
        intro_casillas = ("Estas son las casillas principales del régimen general. Las del recargo de equivalencia, el régimen simplificado "
                          "y otros casos especiales se dejan en blanco. La columna de la derecha es el ejemplo de más abajo.")
        intro_ej = ("Un fotógrafo factura en el cuarto trimestre 12.000 € más el 21 % de IVA, 2.520 €. Sus gastos del trimestre, con facturas a su nombre, "
                    "suman 2.800 € más 588 € de IVA. Del tercer trimestre le quedaron 150 € a compensar.")
        pasos = lista([
            "IVA cobrado (casilla 27): 2.520,00 €.",
            "IVA pagado (casilla 45): 588,00 €.",
            "Diferencia (casillas 46 y 66): 1.932,00 €.",
            "Menos lo que le quedaba a compensar (casilla 78): 150,00 €.",
            "<strong>A ingresar (casilla 71): 1.782,00 €.</strong>",
        ])
        nota_ej = (f'Si el resultado del cuarto trimestre sale negativo, puedes pedir que Hacienda te devuelva todo el saldo a tu favor, incluido lo que te quedaba por '
                   f'compensar, o seguir compensándolo el año siguiente, según el <a href="{BOE_LIVA_115}">artículo 115 de la Ley del IVA</a>. Para hacer tus cuentas, '
                   f'usa la <a href="{r["m303"]}">calculadora del modelo 303</a>.')
        errores = lista([
            "Poner como base el importe con IVA: la base es el precio sin IVA.",
            "Deducir el IVA de gastos sin factura a tu nombre o que no son de tu actividad.",
            "Dejar fuera facturas que aún no has cobrado: el IVA se declara en el trimestre de la operación, salvo que estés en el régimen especial del criterio de caja.",
            "Olvidar lo que te quedaba a compensar de trimestres anteriores (casilla 110).",
            f'Poner un ordenador de 1.000 € en bienes de inversión: para el IVA solo lo son los que cuestan 3.005,06 € o más (<a href="{BOE_LIVA_108}">artículo 108 de la Ley del IVA</a>), así que va en las casillas 28 y 29.',
        ])
        en_2027 = (f'Desde 2027, quien facture hasta 85.000 € al año puede cambiar los cuatro modelos 303 por una declaración anual del IVA, según el '
                   f'<a href="{BOE_RDL_43_2026}">Real Decreto-ley 43/2026</a>, pendiente de convalidación por el Congreso. Comprueba si puedes y cuánto pagarías en la '
                   f'<a href="{r["iva_anual"]}">calculadora del IVA anual</a>. Todos los plazos del año están en el <a href="{r["calendario"]}">calendario fiscal 2027</a>.')
        titulos = ("Antes de empezar", "Casilla a casilla", "Ejemplo: el cuarto trimestre de 2026", "Errores que hay que evitar", "¿Y en 2027?")
    else:
        intro_casillas = ("Aquestes són les caselles principals del règim general. Les del recàrrec d'equivalència, el règim simplificat "
                          "i altres casos especials es deixen en blanc. La columna de la dreta és l'exemple de més avall.")
        intro_ej = ("Un fotògraf factura el quart trimestre 12.000 € més el 21 % d'IVA, 2.520 €. Les seves despeses del trimestre, amb factures al seu nom, "
                    "sumen 2.800 € més 588 € d'IVA. Del tercer trimestre li van quedar 150 € a compensar.")
        pasos = lista([
            "IVA cobrat (casella 27): 2.520,00 €.",
            "IVA pagat (casella 45): 588,00 €.",
            "Diferència (caselles 46 i 66): 1.932,00 €.",
            "Menys el que li quedava a compensar (casella 78): 150,00 €.",
            "<strong>A ingressar (casella 71): 1.782,00 €.</strong>",
        ])
        nota_ej = (f'Si el resultat del quart trimestre surt negatiu, pots demanar que Hisenda et retorni tot el saldo a favor teu, inclòs el que et quedava per '
                   f'compensar, o continuar compensant-lo l\'any següent, segons l\'<a href="{BOE_LIVA_115}">article 115 de la Llei de l\'IVA</a>. Per fer els teus comptes, '
                   f'fes servir la <a href="{r["m303"]}">calculadora del model 303</a>.')
        errores = lista([
            "Posar com a base l'import amb IVA: la base és el preu sense IVA.",
            "Deduir l'IVA de despeses sense factura al teu nom o que no són de la teva activitat.",
            "Deixar fora factures que encara no has cobrat: l'IVA es declara el trimestre de l'operació, llevat que siguis al règim especial del criteri de caixa.",
            "Oblidar el que et quedava a compensar de trimestres anteriors (casella 110).",
            f'Posar un ordinador de 1.000 € en béns d\'inversió: per a l\'IVA només ho són els que costen 3.005,06 € o més (<a href="{BOE_LIVA_108}">article 108 de la Llei de l\'IVA</a>), així que va a les caselles 28 i 29.',
        ])
        en_2027 = (f'Des del 2027, qui factura fins a 85.000 € l\'any pot canviar els quatre models 303 per una declaració anual de l\'IVA, segons el '
                   f'<a href="{BOE_RDL_43_2026}">Reial decret llei 43/2026</a>, pendent de convalidació pel Congrés. Comprova si pots i quant pagaries a la '
                   f'<a href="{r["iva_anual"]}">calculadora de l\'IVA anual</a>. Tots els terminis de l\'any són al <a href="{r["calendario"]}">calendari fiscal 2027</a>.')
        titulos = ("Abans de començar", "Casella a casella", "Exemple: el quart trimestre del 2026", "Errors que cal evitar", "I el 2027?")
    ejemplo_ue, corregir = secciones("guia303", lang)
    return "\n\n  ".join([
        tarjeta(titulos[0], antes),
        tarjeta(titulos[1], f"<p>{intro_casillas}</p>\n    {casillas}"),
        tarjeta(titulos[2], f"<p>{intro_ej}</p>\n    {pasos}\n    <p class=\"nota\">{nota_ej}</p>"),
        ejemplo_ue,
        tarjeta(titulos[3], errores),
        corregir,
        tarjeta(titulos[4], f"<p>{en_2027}</p>"),
    ])


FUENTES_303 = [
    ("Instrucciones del modelo 303 de 2026, periodos 2T a 4T (Agencia Tributaria)", AEAT_303),
    ("Ayuda PRE 303: casillas del IVA deducible (Agencia Tributaria)", AEAT_PRE303),
    ("Ley 37/1992 del IVA, artículos 108 y 115 (BOE)", BOE_LIVA_108),
    ("Real Decreto-ley 43/2026: IVA anual desde 2027 (BOE)", BOE_RDL_43_2026),
    ("Plazos para presentar y domiciliar en 2027 (Agencia Tributaria)", AEAT_DOMICILIACION),
    ("Ley General Tributaria, artículo 27: recargos por presentar tarde (BOE)", BOE_LGT),
]

GUIA303_ES = {
    "lang": "es",
    "clave": "guia303",
    "articulo": True,
    "cuerpo": cuerpo_guia_303("es"),
    "titulo": "Cómo rellenar el modelo 303 casilla a casilla · 4T 2026",
    "descripcion": "Guía para rellenar el modelo 303 del 4T de 2026: qué va en cada casilla del IVA, dos ejemplos con números, cómo corregirlo y qué errores evitar.",
    "og_titulo": "Cómo rellenar el modelo 303: guía casilla a casilla",
    "og_descripcion": "Qué va en cada casilla del modelo 303 del IVA, con un ejemplo del cuarto trimestre de 2026.",
    "h1": "Cómo rellenar el modelo 303: guía casilla a casilla",
    "entradilla": "Qué va en cada casilla de la declaración trimestral del IVA, con dos ejemplos del cuarto trimestre de 2026, uno con clientes y gastos de otros países de la UE, el plazo de enero de 2027, cómo corregirlo y los errores que hay que evitar.",
    "faq": [
        ("¿Cuándo se presenta el modelo 303 del cuarto trimestre de 2026?",
         "Del 1 de enero al 1 de febrero de 2027. El plazo normal acaba el 30 de enero, pero en 2027 cae en sábado y pasa al lunes siguiente. Si domicilias el pago, tienes hasta el 27 de enero."),
        ("¿Tengo que presentarlo si no he facturado nada?",
         "Sí. Si en el trimestre no has cobrado ni pagado IVA, se presenta marcando «sin actividad». Si no has facturado pero sí has pagado IVA en tus gastos, te sale a compensar."),
        ("¿Cuándo puedo pedir que me devuelvan el IVA?",
         "En el cuarto trimestre. En los tres primeros, un resultado negativo queda a compensar en los siguientes, salvo que estés inscrito en el registro de devolución mensual."),
        ("¿Tengo que presentar también el modelo 390?",
         "En general, sí: es el resumen anual del IVA y se presenta del 1 al 30 de enero, en 2027 hasta el 1 de febrero. No lo presentan, entre otros, quienes solo tienen actividades en el régimen simplificado del IVA o de alquiler de inmuebles urbanos, que rellenan a cambio un apartado más en el 303 del cuarto trimestre."),
        ("¿Qué IVA de mis gastos puedo deducir?",
         "Solo el de gastos relacionados con tu actividad y con factura a tu nombre. Algunos gastos tienen reglas especiales: los turismos, por ejemplo, se presumen afectos a la actividad al 50 %, con excepciones, según el <a href=\"https://www.boe.es/buscar/act.php?id=BOE-A-1992-28740#a95\">artículo 95 de la Ley del IVA</a>."),
        ("¿Qué pasa si lo presento tarde?",
         f'Si lo presentas tarde por tu cuenta, sin que Hacienda te lo haya pedido, pagas un recargo del 1 % más un 1 % por cada mes completo de retraso, y a partir de los 12 meses un 15 % más intereses, según el <a href="{BOE_LGT}">artículo 27 de la Ley General Tributaria</a>. Si te lo reclama Hacienda, puede haber además una sanción.'),
    ],
    "aviso": "es una guía orientativa y no sustituye las instrucciones oficiales ni el consejo de un asesor fiscal. No trata la prorrata, el recargo de equivalencia, el régimen simplificado, el criterio de caja ni las importaciones. Fuentes:",
    "fuentes": FUENTES_303,
}

GUIA303_CA = {
    "lang": "ca",
    "clave": "guia303",
    "articulo": True,
    "cuerpo": cuerpo_guia_303("ca"),
    "titulo": "Com omplir el model 303 casella a casella · 4T 2026",
    "descripcion": "Guia per omplir el model 303 del 4T del 2026: què hi va a cada casella de l'IVA, dos exemples amb números, com corregir-lo i quins errors cal evitar.",
    "og_titulo": "Com omplir el model 303: guia casella a casella",
    "og_descripcion": "Què hi va a cada casella del model 303 de l'IVA, amb un exemple del quart trimestre del 2026.",
    "h1": "Com omplir el model 303: guia casella a casella",
    "entradilla": "Què hi va a cada casella de la declaració trimestral de l'IVA, amb dos exemples del quart trimestre del 2026, un amb clients i despeses d'altres països de la UE, el termini del gener del 2027, com corregir-lo i els errors que cal evitar.",
    "faq": [
        ("Quan es presenta el model 303 del quart trimestre del 2026?",
         "De l'1 de gener a l'1 de febrer del 2027. El termini normal acaba el 30 de gener, però el 2027 cau en dissabte i passa al dilluns següent. Si domicilies el pagament, tens fins al 27 de gener."),
        ("L'he de presentar si no he facturat res?",
         "Sí. Si en el trimestre no has cobrat ni pagat IVA, es presenta marcant «sense activitat». Si no has facturat però sí que has pagat IVA a les teves despeses, et surt a compensar."),
        ("Quan puc demanar que em retornin l'IVA?",
         "El quart trimestre. Els tres primers, un resultat negatiu queda a compensar en els següents, llevat que estiguis inscrit al registre de devolució mensual."),
        ("He de presentar també el model 390?",
         "En general, sí: és el resum anual de l'IVA i es presenta de l'1 al 30 de gener, el 2027 fins a l'1 de febrer. No el presenten, entre d'altres, els qui només tenen activitats en el règim simplificat de l'IVA o de lloguer d'immobles urbans, que omplen a canvi un apartat més al 303 del quart trimestre."),
        ("Quin IVA de les meves despeses puc deduir?",
         "Només el de despeses relacionades amb la teva activitat i amb factura al teu nom. Algunes despeses tenen regles especials: els turismes, per exemple, es presumeixen afectes a l'activitat al 50 %, amb excepcions, segons l'<a href=\"https://www.boe.es/buscar/act.php?id=BOE-A-1992-28740#a95\">article 95 de la Llei de l'IVA</a>."),
        ("Què passa si el presento tard?",
         f'Si el presentes tard pel teu compte, sense que Hisenda te l\'hagi demanat, pagues un recàrrec de l\'1 % més un 1 % per cada mes complet de retard, i a partir dels 12 mesos un 15 % més interessos, segons l\'<a href="{BOE_LGT}">article 27 de la Llei general tributària</a>. Si t\'ho reclama Hisenda, hi pot haver a més una sanció.'),
    ],
    "aviso": "és una guia orientativa i no substitueix les instruccions oficials ni el consell d'un assessor fiscal. No tracta la prorrata, el recàrrec d'equivalència, el règim simplificat, el criteri de caixa ni les importacions. Fonts, en castellà:",
    "fuentes": FUENTES_303,
}

PAGINAS = [*PAGINAS_ANTERIORES, RENDIMIENTO_ES, RENDIMIENTO_CA, GUIA130_ES, GUIA130_CA, GUIA303_ES, GUIA303_CA]
