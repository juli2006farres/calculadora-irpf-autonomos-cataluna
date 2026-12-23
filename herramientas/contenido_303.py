"""Páginas del modelo 303 y de la plantilla de factura, en castellano y en catalán."""
from contenido import BOE_IVA, campo, seleccion
from contenido_ampliacion import secciones
from contenido_extra import PAGINAS as PAGINAS_ANTERIORES

AEAT_303 = "https://sede.agenciatributaria.gob.es/Sede/todas-gestiones/impuestos-tasas/iva/modelo-303-iva-autoliquidacion_/instrucciones-2026.html"
BOE_FACTURACION = "https://www.boe.es/buscar/act.php?id=BOE-A-2012-14696#a6"
BOE_FACT = BOE_FACTURACION.split("#")[0]
AEAT_VERIFACTU = "https://sede.agenciatributaria.gob.es/Sede/iva/sistemas-informaticos-facturacion-verifactu/preguntas-frecuentes/cuestiones-generales-ambitos-aplicacion.html"
# Verifactu: el Real Decreto-ley 43/2026 (disposición final primera) lo liga al final del plazo de la letra b) de la
# disposición final cuarta del Real Decreto 238/2026 (24 meses desde la Orden HAC/1028/2026, en vigor el 6-10-2026).
BOE_RDL_43_2026 = "https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-24701"
BOE_RD_238_2026 = "https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-7295"
BOE_ORDEN_1028_2026 = "https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-20587"


def bases(prefijo, leyenda, lang, valor21=""):
    nombre = {"es": "Base al {t} % (€)", "ca": "Base al {t} % (€)"}[lang]
    campos = []
    for tipo in (21, 10, 4):
        v = valor21 if tipo == 21 else ""
        valor = f' value="{v}"' if v else ""
        campos.append(
            f'        <label for="{prefijo}{tipo}">{nombre.format(t=tipo)}</label>\n'
            f'        <input id="{prefijo}{tipo}" name="{prefijo}{tipo}" type="text" inputmode="decimal" autocomplete="off"{valor}>'
        )
    return f"      <fieldset>\n        <legend>{leyenda}</legend>\n" + "\n".join(campos) + "\n      </fieldset>"


def formulario_303(lang):
    if lang == "es":
        cab, trim, ayuda_t, comp, ayuda_c = ("Tus datos del trimestre", "Trimestre", "En el 4T se puede pedir la devolución.",
                                             "Pendiente de compensar (€)", "Lo que te quedó «a compensar» en trimestres anteriores, también de años anteriores (casilla 110).")
        nota = "Escribe las bases sin IVA, sumando todas las facturas del trimestre. Si no tienes nada a un tipo, déjalo vacío."
        ventas, gastos = "Ventas (facturas emitidas)", "Gastos con IVA deducible"
        trimestres = [("1", "1T (enero a marzo)"), ("2", "2T (abril a junio)"), ("3", "3T (julio a septiembre)"), ("4", "4T (octubre a diciembre)")]
    else:
        cab, trim, ayuda_t, comp, ayuda_c = ("Les teves dades del trimestre", "Trimestre", "Al 4T es pot demanar la devolució.",
                                             "Pendent de compensar (€)", "El que et va quedar «a compensar» en trimestres anteriors, també d'anys anteriors (casella 110).")
        nota = "Escriu les bases sense IVA, sumant totes les factures del trimestre. Si no tens res a un tipus, deixa-ho buit."
        ventas, gastos = "Vendes (factures emeses)", "Despeses amb IVA deduïble"
        trimestres = [("1", "1T (gener a març)"), ("2", "2T (abril a juny)"), ("3", "3T (juliol a setembre)"), ("4", "4T (octubre a desembre)")]
    return f"""    <h2>{cab}</h2>
    <div class="rejilla">
{seleccion("trimestre", trim, trimestres, ayuda_t)}
{campo("compensar", comp, ayuda_c, "0")}
    </div>
    <p class="nota">{nota}</p>
    <div class="trimestres">
{bases("v", ventas, lang, "10000")}
{bases("g", gastos, lang, "2000")}
    </div>"""


M303_ES = {
    "lang": "es",
    "clave": "m303",
    "script": "modelo303-app.js",
    "titulo": "Calculadora modelo 303 · IVA trimestral de autónomos gratis",
    "descripcion": "Calcula gratis tu modelo 303: IVA repercutido menos IVA soportado, compensación de trimestres anteriores y resultado a ingresar. Toda España.",
    "og_titulo": "Calculadora del modelo 303 (IVA trimestral)",
    "og_descripcion": "Cuánto IVA pagas este trimestre: el de tus facturas menos el de tus gastos.",
    "h1": "Calculadora del modelo 303: el IVA de cada trimestre",
    "entradilla": "Calcula cuánto IVA tienes que pagar este trimestre: el IVA de tus facturas menos el de tus gastos, con lo pendiente de trimestres anteriores. Vale para toda España salvo Canarias, Ceuta, Melilla, País Vasco y Navarra.",
    "formulario": formulario_303("es"),
    "faq": [
        ("¿Qué es el modelo 303?",
         "Es la declaración trimestral del IVA. En ella ingresas a Hacienda la diferencia entre el IVA que has cobrado en tus facturas (IVA repercutido) y el que has pagado en los gastos de tu actividad (IVA soportado)."),
        ("¿Cuándo se presenta el modelo 303?",
         "Del 1 al 20 de abril, julio y octubre, y del 1 al 30 de enero del año siguiente para el cuarto trimestre."),
        ("¿Qué IVA de mis gastos puedo deducir?",
         "Solo el de gastos relacionados con tu actividad y con factura completa a tu nombre. Algunos gastos tienen reglas especiales: los turismos, por ejemplo, se presumen afectos a la actividad al 50 %, con excepciones, según el <a href=\"https://www.boe.es/buscar/act.php?id=BOE-A-1992-28740#a95\">artículo 95 de la Ley del IVA</a>."),
        ("¿Qué pasa si me sale negativo?",
         "En los trimestres 1 a 3 queda «a compensar» y lo restas en los siguientes. En el cuarto trimestre puedes pedir que Hacienda te devuelva todo el saldo a tu favor, incluido lo que te quedaba por compensar de trimestres anteriores, o seguir compensándolo el año siguiente."),
        ("¿Quién no presenta el modelo 303?",
         "Los autónomos que solo hacen operaciones exentas de IVA, como muchos servicios sanitarios o de enseñanza; los comerciantes minoristas en recargo de equivalencia, por esas ventas, y los de Canarias, Ceuta y Melilla, que tienen otros impuestos. En el País Vasco y Navarra se presenta ante sus haciendas forales. Desde 2027, quien facture hasta 85.000 € puede cambiar los cuatro 303 por el <a href=\"../iva-anual-autonomos-2027/\">IVA anual</a>."),
    ],
    "aviso": "es una estimación orientativa y no sustituye el consejo de un asesor fiscal. No incluye prorrata, recargo de equivalencia, criterio de caja, operaciones intracomunitarias ni inversión del sujeto pasivo. Fuentes:",
    "fuentes": [
        ("Instrucciones del modelo 303 de 2026 (Agencia Tributaria)", AEAT_303),
        ("Ley 37/1992 del IVA, artículos 90 y 91 (BOE)", BOE_IVA),
    ],
}

M303_CA = {
    "lang": "ca",
    "clave": "m303",
    "script": "modelo303-app.js",
    "titulo": "Calculadora model 303 · IVA trimestral d'autònoms gratis",
    "descripcion": "Calcula gratis el teu model 303: IVA repercutit menys IVA suportat, compensació de trimestres anteriors i resultat a ingressar. Tot Espanya.",
    "og_titulo": "Calculadora del model 303 (IVA trimestral)",
    "og_descripcion": "Quant IVA pagues aquest trimestre: el de les teves factures menys el de les despeses.",
    "h1": "Calculadora del model 303: l'IVA de cada trimestre",
    "entradilla": "Calcula quant IVA has de pagar aquest trimestre: l'IVA de les teves factures menys el de les despeses, amb el pendent de trimestres anteriors. Serveix per a tot Espanya excepte les Canàries, Ceuta, Melilla, el País Basc i Navarra.",
    "formulario": formulario_303("ca"),
    "faq": [
        ("Què és el model 303?",
         "És la declaració trimestral de l'IVA. Hi ingresses a Hisenda la diferència entre l'IVA que has cobrat a les factures (IVA repercutit) i el que has pagat a les despeses de l'activitat (IVA suportat)."),
        ("Quan es presenta el model 303?",
         "De l'1 al 20 d'abril, juliol i octubre, i de l'1 al 30 de gener de l'any següent per al quart trimestre."),
        ("Quin IVA de les despeses puc deduir?",
         "Només el de despeses relacionades amb l'activitat i amb factura completa al teu nom. Algunes despeses tenen regles especials: els turismes, per exemple, es presumeixen afectes a l'activitat al 50 %, amb excepcions, segons l'<a href=\"https://www.boe.es/buscar/act.php?id=BOE-A-1992-28740#a95\">article 95 de la Llei de l'IVA</a>."),
        ("Què passa si em surt negatiu?",
         "Als trimestres 1 a 3 queda «a compensar» i el restes als següents. Al quart trimestre pots demanar que Hisenda et retorni tot el saldo a favor teu, inclòs el que et quedava per compensar de trimestres anteriors, o continuar compensant-lo l'any següent."),
        ("Qui no presenta el model 303?",
         "Els autònoms que només fan operacions exemptes d'IVA, com molts serveis sanitaris o d'ensenyament; els comerciants minoristes en recàrrec d'equivalència, per aquestes vendes, i els de les Canàries, Ceuta i Melilla, que tenen altres impostos. Al País Basc i Navarra es presenta davant les seves hisendes forals. Des del 2027, qui factura fins a 85.000 € pot canviar els quatre 303 per l'<a href=\"../iva-anual-autonoms-2027/\">IVA anual</a>."),
    ],
    "aviso": "és una estimació orientativa i no substitueix el consell d'un assessor fiscal. No inclou prorrata, recàrrec d'equivalència, criteri de caixa, operacions intracomunitàries ni inversió del subjecte passiu. Fonts, en castellà:",
    "fuentes": M303_ES["fuentes"],
}


def cuerpo_plantilla(lang):
    raiz = "../" * (2 if lang == "ca" else 1)
    if lang == "es":
        textos = ("Descarga la plantilla", "Elige el formato que uses. Las dos son gratis y no hace falta registrarse.",
                  "Excel", "El IVA, la retención y el total se calculan solos.", "Descargar Excel",
                  "Word", "Para rellenar a mano y guardar en PDF.", "Descargar Word",
                  "Qué incluye", ["Número de factura, fecha de expedición y fecha de la operación.",
                                  "Tus datos y los del cliente: nombre o razón social, NIF y domicilio.",
                                  "Hasta 8 conceptos con cantidad y precio unitario sin IVA.",
                                  "IVA del 21 %, 10 %, 4 % o 0 %, y retención del 15 %, 7 % o 0 %.",
                                  "Forma de pago y notas de uso."],
                  "¿Prefieres calcular primero el total?", "Usa la calculadora de factura", "factura-autonomos/")
        archivo = "factura-autonomo"
    else:
        textos = ("Descarrega la plantilla", "Tria el format que facis servir. Totes dues són gratuïtes i no cal registrar-se.",
                  "Excel", "L'IVA, la retenció i el total es calculen sols.", "Descarregar Excel",
                  "Word", "Per omplir a mà i desar en PDF.", "Descarregar Word",
                  "Què inclou", ["Número de factura, data d'expedició i data de l'operació.",
                                 "Les teves dades i les del client: nom o raó social, NIF i domicili.",
                                 "Fins a 8 conceptes amb quantitat i preu unitari sense IVA.",
                                 "IVA del 21 %, 10 %, 4 % o 0 %, i retenció del 15 %, 7 % o 0 %.",
                                 "Forma de pagament i notes d'ús."],
                  "Prefereixes calcular primer el total?", "Fes servir la calculadora de factura", "ca/factura-autonoms/")
        archivo = "factura-autonom"
    (titulo, intro, x_nombre, x_texto, x_boton, w_nombre, w_texto, w_boton, incluye, lista, pregunta, enlace, ruta_factura) = textos
    items = "".join(f"<li>{x}</li>" for x in lista)
    # Ejemplo propio con cifras: base 1.000 €, IVA 21 % y retención 15 % (o 7 %).
    if lang == "es":
        ej = ("Ejemplo: una factura de 1.000 € con IVA y retención",
              "Una diseñadora factura a una empresa un trabajo de 1.000 € sin IVA, con el IVA general y la retención del 15 %:",
              [("Base imponible (precio sin IVA)", "1.000,00 €"), ("IVA (21 % de la base)", "+ 210,00 €"),
               ("Retención de IRPF (15 % de la base)", "− 150,00 €"), ("Total a cobrar", "1.060,00 €")],
              f'Los 210 € de IVA se los ingresas a Hacienda en tu <a href="{raiz}modelo-303/">modelo 303</a>. Los 150 € de retención los ingresa tu cliente por ti, y tú los restas en tu <a href="{raiz}modelo-130/">modelo 130</a> y en la renta. Si estás en el año de inicio o en uno de los dos siguientes, con el 7 % la retención sería de 70 € y el total, de 1.140 €.')
    else:
        ej = ("Exemple: una factura de 1.000 € amb IVA i retenció",
              "Una dissenyadora factura a una empresa una feina de 1.000 € sense IVA, amb l'IVA general i la retenció del 15 %:",
              [("Base imposable (preu sense IVA)", "1.000,00 €"), ("IVA (21 % de la base)", "+ 210,00 €"),
               ("Retenció d'IRPF (15 % de la base)", "− 150,00 €"), ("Total a cobrar", "1.060,00 €")],
              f"Els 210 € d'IVA els ingresses a Hisenda al teu <a href=\"{raiz}ca/model-303/\">model 303</a>. Els 150 € de retenció els ingressa el teu client per tu, i tu els restes al teu <a href=\"{raiz}ca/model-130/\">model 130</a> i a la renda. Si ets a l'any d'inici o en un dels dos següents, amb el 7 % la retenció seria de 70 € i el total, de 1.140 €.")
    ej_titulo, ej_intro, ej_filas, ej_nota = ej
    filas = "".join(
        f'<tr{" class=\"fuerte\"" if i == len(ej_filas) - 1 else ""}><td>{a}</td><td>{b.replace(" ", "&nbsp;")}</td></tr>'
        for i, (a, b) in enumerate(ej_filas))
    ejemplo = f"""
    <h3 class="subtitulo">{ej_titulo}</h3>
    <p>{ej_intro}</p>
    <table>{filas}</table>
    <p class="nota">{ej_nota}</p>"""
    return f"""<section class="tarjeta">
    <h2>{titulo}</h2>
    <p>{intro}</p>
    <div class="descargas">
      <a class="descarga" href="{raiz}plantillas/{archivo}.xlsx" download>
        <span class="icono" aria-hidden="true">📊</span>
        <span><strong>{x_nombre}</strong><span>{x_texto}</span></span>
        <span class="boton">{x_boton}</span>
      </a>
      <a class="descarga" href="{raiz}plantillas/{archivo}.docx" download>
        <span class="icono" aria-hidden="true">📝</span>
        <span><strong>{w_nombre}</strong><span>{w_texto}</span></span>
        <span class="boton">{w_boton}</span>
      </a>
    </div>
    <h3 class="subtitulo">{incluye}</h3>
    <ul class="lista">{items}</ul>{ejemplo}
    <p class="nota">{pregunta} <a href="{raiz}{ruta_factura}">{enlace}</a>.</p>
  </section>

  """ + "\n\n  ".join(secciones("plantilla", lang))


PLANTILLA_ES = {
    "lang": "es",
    "clave": "plantilla",
    "script": None,
    "cuerpo": cuerpo_plantilla("es"),
    "titulo": "Plantilla de factura para autónomos gratis · Excel y Word 2026",
    "descripcion": "Plantilla de factura de autónomo gratis en Excel y Word: IVA y retención calculados, cómo rellenarla y qué cambia si el cliente es particular o extranjero.",
    "og_titulo": "Plantilla de factura para autónomos (Excel y Word)",
    "og_descripcion": "Factura gratis lista para rellenar, con IVA y retención de IRPF.",
    "h1": "Plantilla de factura para autónomos en Excel y Word",
    "entradilla": "Descarga gratis una factura lista para rellenar, con todos los datos que exige la ley. En el Excel, el IVA, la retención de IRPF y el total se calculan solos. Abajo tienes cómo rellenarla y qué cambia si facturas a un particular o a una empresa de otro país.",
    "faq": [
        ("¿Qué datos tiene que llevar una factura de autónomo?",
         f'Número y serie correlativos, fecha de expedición, nombre o razón social, NIF y domicilio tuyos y del cliente, descripción de lo que facturas con el precio unitario sin IVA, el tipo de IVA y su cuota, y la fecha de la operación si es distinta, según el <a href="{BOE_FACTURACION}">artículo 6 del Reglamento de facturación</a>.'),
        ("¿Puedo seguir usando Excel o Word con Verifactu?",
         f'Según la <a href="{AEAT_VERIFACTU}">Agencia Tributaria</a>, sí, si los usas solo para escribir, emitir, imprimir y guardar las facturas. Si los usas con macros para generar el libro registro u otras obligaciones fiscales, cuentan como sistema de facturación y deben cumplir Verifactu. El <a href="{BOE_RDL_43_2026}">Real Decreto-ley 43/2026</a>, publicado en el BOE el 25 de noviembre de 2026, retrasó esa obligación, que para los autónomos empezaba el 1 de julio de 2027, hasta que la factura electrónica sea obligatoria para todos: en octubre de 2028, 24 meses después de que entrara en vigor la <a href="{BOE_ORDEN_1028_2026}">Orden HAC/1028/2026</a> el 6 de octubre de 2026. Esta plantilla no lleva macros.'),
        ("¿Tengo que poner la retención de IRPF?",
         "Si eres profesional y facturas a una empresa o a otro autónomo, sí: el 15 %, o el 7 % el año de inicio y los dos siguientes. Si facturas a un particular, no. Si tu actividad es empresarial, como el comercio o la hostelería, tampoco, salvo las agrícolas, ganaderas y forestales y algunas en módulos, que tienen sus propios porcentajes (artículo 95 del Reglamento del IRPF)."),
        ("¿Cómo numero las facturas?",
         "Con una numeración correlativa dentro de cada serie, sin saltos, por ejemplo 2026-001, 2026-002. Las facturas rectificativas van en una serie aparte."),
        ("¿Cuándo tengo que hacer la factura?",
         f'En el momento de la operación. Si el cliente es una empresa o un autónomo, tienes hasta antes del día 16 del mes siguiente, según el <a href="{BOE_FACT}#a11">artículo 11 del Reglamento de facturación</a>.'),
        ("¿Qué es una factura rectificativa?",
         f'La que corrige otra factura: cuando le faltaba un dato obligatorio, el IVA estaba mal calculado o cambia el importe, por ejemplo por un descuento o una devolución. Se hace en cuanto lo sabes y, como máximo, cuatro años después; va en su propia serie e indica los datos de la factura que corrige, según el <a href="{BOE_FACT}#a15">artículo 15 del Reglamento de facturación</a>.'),
        ("¿Puedo hacer una factura simplificada o un tique?",
         f'Sí, si el importe no pasa de 400 € con IVA, o de 3.000 € en las ventas al por menor, la hostelería y otras actividades del <a href="{BOE_FACT}#a4">artículo 4 del Reglamento de facturación</a>. Pero si tu cliente es una empresa o un autónomo y te lo pide, tiene que llevar también su NIF, su domicilio y la cuota de IVA por separado (artículo 7.2). Con una factura completa como esta ya lo cumples.'),
        ("¿Cuánto tiempo tengo que guardar las facturas?",
         f'Las que emites y las que recibes, durante el plazo de prescripción de la Ley General Tributaria, que es de cuatro años (<a href="https://www.boe.es/buscar/act.php?id=BOE-A-2003-23186#a66">artículo 66</a>), según el <a href="{BOE_FACT}#a19">artículo 19 del Reglamento de facturación</a>. Puedes guardarlas en papel o en formato electrónico.'),
        ("¿Funciona en Google Sheets o LibreOffice?",
         "Sí. Puedes abrir el Excel en Google Sheets o LibreOffice, y las fórmulas se recalculan al abrirlo."),
    ],
    "aviso": "es una plantilla orientativa y no sustituye el consejo de un asesor fiscal. Revisa que tus facturas incluyan todos los datos que te correspondan. Fuentes:",
    "fuentes": [
        ("Reglamento de facturación (Real Decreto 1619/2012), artículos 4, 6, 7, 11, 15 y 19 (BOE)", BOE_FACTURACION),
        ("Verifactu: ámbito de aplicación (Agencia Tributaria)", AEAT_VERIFACTU),
        ("Real Decreto-ley 43/2026, disposición final primera: nuevo plazo de Verifactu (BOE)", BOE_RDL_43_2026),
        ("Real Decreto 238/2026, disposición final cuarta: plazos de la factura electrónica (BOE)", BOE_RD_238_2026),
        ("Orden HAC/1028/2026: inicio del cómputo de esos plazos (BOE)", BOE_ORDEN_1028_2026),
    ],
}

PLANTILLA_CA = {
    "lang": "ca",
    "clave": "plantilla",
    "script": None,
    "cuerpo": cuerpo_plantilla("ca"),
    "titulo": "Plantilla de factura per a autònoms gratis · Excel i Word 2026",
    "descripcion": "Plantilla de factura d'autònom gratis en Excel i Word: IVA i retenció calculats, com omplir-la i què canvia si el client és particular o d'un altre país.",
    "og_titulo": "Plantilla de factura per a autònoms (Excel i Word)",
    "og_descripcion": "Factura gratuïta llesta per omplir, amb IVA i retenció d'IRPF.",
    "h1": "Plantilla de factura per a autònoms en Excel i Word",
    "entradilla": "Descarrega gratis una factura llesta per omplir, amb totes les dades que exigeix la llei. A l'Excel, l'IVA, la retenció d'IRPF i el total es calculen sols. Més avall tens com omplir-la i què canvia si factures a un particular o a una empresa d'un altre país.",
    "faq": [
        ("Quines dades ha de portar una factura d'autònom?",
         f'Número i sèrie correlatius, data d\'expedició, nom o raó social, NIF i domicili teus i del client, descripció del que factures amb el preu unitari sense IVA, el tipus d\'IVA i la quota, i la data de l\'operació si és diferent, segons l\'<a href="{BOE_FACTURACION}">article 6 del Reglament de facturació</a>.'),
        ("Puc continuar fent servir Excel o Word amb Verifactu?",
         f'Segons l\'<a href="{AEAT_VERIFACTU}">Agència Tributària</a>, sí, si els fas servir només per escriure, emetre, imprimir i desar les factures. Si els fas servir amb macros per generar el llibre registre o altres obligacions fiscals, compten com a sistema de facturació i han de complir Verifactu. El <a href="{BOE_RDL_43_2026}">Reial decret llei 43/2026</a>, publicat al BOE el 25 de novembre de 2026, va endarrerir aquesta obligació, que per als autònoms començava l\'1 de juliol de 2027, fins que la factura electrònica sigui obligatòria per a tothom: l\'octubre de 2028, 24 mesos després que entrés en vigor l\'<a href="{BOE_ORDEN_1028_2026}">Ordre HAC/1028/2026</a> el 6 d\'octubre de 2026. Aquesta plantilla no porta macros.'),
        ("He de posar la retenció d'IRPF?",
         "Si ets professional i factures a una empresa o a un altre autònom, sí: el 15 %, o el 7 % l'any d'inici i els dos següents. Si factures a un particular, no. Si la teva activitat és empresarial, com el comerç o l'hostaleria, tampoc, excepte les agrícoles, ramaderes i forestals i algunes en mòduls, que tenen els seus propis percentatges (article 95 del Reglament de l'IRPF)."),
        ("Com numero les factures?",
         "Amb una numeració correlativa dins de cada sèrie, sense salts, per exemple 2026-001, 2026-002. Les factures rectificatives van en una sèrie a part."),
        ("Quan he de fer la factura?",
         f"En el moment de l'operació. Si el client és una empresa o un autònom, tens fins abans del dia 16 del mes següent, segons l'<a href=\"{BOE_FACT}#a11\">article 11 del Reglament de facturació</a>."),
        ("Què és una factura rectificativa?",
         f"La que corregeix una altra factura: quan li faltava una dada obligatòria, l'IVA estava mal calculat o canvia l'import, per exemple per un descompte o una devolució. Es fa tan aviat com ho saps i, com a màxim, quatre anys després; va en una sèrie pròpia i indica les dades de la factura que corregeix, segons l'<a href=\"{BOE_FACT}#a15\">article 15 del Reglament de facturació</a>."),
        ("Puc fer una factura simplificada o un tiquet?",
         f"Sí, si l'import no passa de 400 € amb IVA, o de 3.000 € en les vendes al detall, l'hostaleria i altres activitats de l'<a href=\"{BOE_FACT}#a4\">article 4 del Reglament de facturació</a>. Però si el teu client és una empresa o un autònom i t'ho demana, també ha de portar el seu NIF, el seu domicili i la quota d'IVA per separat (article 7.2). Amb una factura completa com aquesta ja ho compleixes."),
        ("Quant de temps he de guardar les factures?",
         f"Les que emets i les que reps, durant el termini de prescripció de la Llei general tributària, que és de quatre anys (<a href=\"https://www.boe.es/buscar/act.php?id=BOE-A-2003-23186#a66\">article 66</a>), segons l'<a href=\"{BOE_FACT}#a19\">article 19 del Reglament de facturació</a>. Les pots guardar en paper o en format electrònic."),
        ("Funciona a Google Sheets o LibreOffice?",
         "Sí. Pots obrir l'Excel a Google Sheets o LibreOffice, i les fórmules es recalculen en obrir-lo."),
    ],
    "aviso": "és una plantilla orientativa i no substitueix el consell d'un assessor fiscal. Revisa que les teves factures incloguin totes les dades que et corresponguin. Fonts, en castellà:",
    "fuentes": PLANTILLA_ES["fuentes"],
}

PAGINAS = [*PAGINAS_ANTERIORES, M303_ES, M303_CA, PLANTILLA_ES, PLANTILLA_CA]
