"""Ilustraciones de la cabecera: una por tipo de página, con el mismo marco (dos tarjetas, un círculo
arriba a la derecha y una pastilla con una marca abajo). Son decorativas: van en línea, con
aria-hidden, y los colores salen de estilos.css (clases .ilustracion ...) para el modo claro y el oscuro.
Las páginas de cada comunidad usan la ilustración de su calculadora (PADRE en generar.py).
"""

G = 'fill="url(#ilus-g)"'
N = 'class="n"'
A2 = 'class="a2"'

# Lo que va dentro de la tarjeta principal (x 58-260, y 76-210) y el dibujo del círculo (centro 292,58).
DIBUJOS = {
    # Portada (IRPF de Cataluña): la ilustración de siempre.
    "irpf": (
        '<rect class="n" x="58" y="76" width="90" height="10" rx="5"/>'
        f'<rect {G} x="58" y="96" width="150" height="24" rx="8"/>'
        '<rect class="a1" x="58" y="176" width="22" height="42" rx="5"/>'
        '<rect class="a2" x="90" y="158" width="22" height="60" rx="5"/>'
        f'<rect {G} x="122" y="142" width="22" height="76" rx="5"/>'
        '<rect class="v" x="154" y="166" width="22" height="52" rx="5"/>'
        '<rect class="n" x="196" y="146" width="64" height="8" rx="4"/>'
        '<rect class="n" x="196" y="164" width="46" height="8" rx="4"/>'
        '<rect class="n" x="196" y="182" width="56" height="8" rx="4"/>',
        '<path d="M302 44a17 17 0 1 0 0 28M276 54h20M276 63h20"/>',
    ),
    # IRPF por comunidad: ranking de barras con una destacada.
    "irpf_es": (
        '<rect class="n" x="58" y="76" width="90" height="10" rx="5"/>'
        + "".join(
            f'<rect class="n" x="58" y="{y + 2}" width="28" height="8" rx="4"/><rect {c} x="96" y="{y}" width="{w}" height="12" rx="6"/>'
            for y, w, c in ((100, 160, 'class="a2"'), (122, 138, 'class="a1"'), (144, 118, G), (166, 98, 'class="a1"'), (188, 80, 'class="v"'))
        ),
        '<path d="M292 76s-14-13-14-25a14 14 0 0 1 28 0c0 12-14 25-14 25z"/><circle cx="292" cy="51" r="4"/>',
    ),
    # Cuota: la escalera de tramos con uno marcado.
    "cuota": (
        '<rect class="n" x="58" y="76" width="110" height="10" rx="5"/>'
        + "".join(
            f'<rect {c} x="{58 + i * 34}" y="{196 - h}" width="26" height="{h}" rx="5"/>'
            for i, (h, c) in enumerate(((22, 'class="a1"'), (36, 'class="a1"'), (50, 'class="a2"'), (64, G), (78, 'class="a2"'), (92, 'class="v"')))
        )
        + f'<circle {G} cx="173" cy="120" r="6"/>',
        '<circle cx="292" cy="49" r="8"/><path d="M276 75a16 16 0 0 1 32 0"/>',
    ),
    # Tarifa plana: la cuota normal frente a la reducida.
    "tarifa": (
        '<rect class="n" x="58" y="76" width="90" height="10" rx="5"/>'
        '<rect class="n" x="58" y="102" width="60" height="8" rx="4"/>'
        '<rect class="a2" x="58" y="116" width="196" height="22" rx="8"/>'
        '<rect class="n" x="58" y="156" width="70" height="8" rx="4"/>'
        f'<rect {G} x="58" y="170" width="62" height="22" rx="8"/>'
        '<path class="t" d="M150 146v34m-9-9 9 9 9-9"/>',
        '<path d="M282 76V40M282 42h22l-5 8 5 8h-22"/>',
    ),
    # Regularización: la balanza entre lo pagado y lo que tocaba.
    "regularizacion": (
        '<rect class="n" x="58" y="76" width="90" height="10" rx="5"/>'
        '<path class="k" d="M159 104v92M131 198h56M99 116l120-16M99 116l-14 36M99 116l14 36M219 100l-14 36M219 100l14 36"/>'
        '<path class="a2" d="M79 152h40a20 20 0 0 1-40 0z"/>'
        f'<path {G} d="M199 136h40a20 20 0 0 1-40 0z"/>'
        f'<circle {G} cx="159" cy="104" r="7"/>',
        '<path d="M279 52a14 14 0 0 1 25-6M305 64a14 14 0 0 1-25 6M304 38v9h-9M280 78v-9h9"/>',
    ),
    # Factura: conceptos, raya y total.
    "factura": (
        '<rect class="n" x="58" y="76" width="70" height="10" rx="5"/><rect class="n" x="200" y="76" width="60" height="10" rx="5"/>'
        + "".join(f'<rect class="n" x="58" y="{y}" width="{w}" height="8" rx="4"/><rect class="a1" x="222" y="{y}" width="38" height="8" rx="4"/>'
                  for y, w in ((104, 112), (122, 92), (140, 104)))
        + '<rect class="n" x="58" y="160" width="202" height="2" rx="1"/>'
        '<rect class="n" x="58" y="178" width="60" height="10" rx="5"/>'
        f'<rect {G} x="176" y="172" width="84" height="22" rx="8"/>',
        '<path d="M308 42 276 56l13 5 5 13zM289 61l19-19"/>',
    ),
    # Plantilla: una factura en blanco para descargar.
    "plantilla": (
        f'<rect {G} x="58" y="76" width="28" height="28" rx="6"/>'
        '<rect class="n" x="96" y="80" width="70" height="8" rx="4"/><rect class="n" x="96" y="94" width="50" height="8" rx="4"/>'
        '<rect class="n" x="58" y="118" width="62" height="7" rx="3.5"/><rect class="n" x="58" y="130" width="48" height="7" rx="3.5"/>'
        '<rect class="n" x="170" y="118" width="62" height="7" rx="3.5"/><rect class="n" x="170" y="130" width="48" height="7" rx="3.5"/>'
        '<rect class="a2" x="58" y="150" width="202" height="14" rx="4"/>'
        '<rect class="a1" x="58" y="172" width="202" height="10" rx="3"/><rect class="a1" x="58" y="188" width="130" height="10" rx="3"/>',
        '<path d="M292 40v26M281 56l11 11 11-11M279 76h26"/>',
    ),
    # Calculadora de IVA: pantalla y teclas.
    "iva": (
        f'<rect {G} x="58" y="76" width="202" height="34" rx="8"/><rect class="w" x="196" y="88" width="50" height="10" rx="5"/>'
        + "".join(
            f'<rect class="{"a2" if (f, c) == (0, 3) else "v" if (f, c) == (2, 3) else "n"}" x="{58 + c * 53}" y="{122 + f * 30}" width="43" height="22" rx="6"/>'
            for f in range(3) for c in range(4)
        ),
        '<path d="M292 40v16M284 48h16M284 70h16"/>',
    ),
    # Modelo 303: casillas del impreso con una marcada.
    "m303": (
        '<rect class="n" x="58" y="76" width="80" height="10" rx="5"/>'
        f'<rect {G} x="206" y="74" width="54" height="14" rx="7"/>'
        + "".join(
            f'<rect class="n" x="{x}" y="{y}" width="30" height="6" rx="3"/>'
            + (f'<rect {G} x="{x}" y="{y + 10}" width="44" height="18" rx="4"/>' if (x, y) == (162, 134)
               else f'<rect class="c" x="{x + 1}" y="{y + 11}" width="42" height="16" rx="4"/>')
            for y in (100, 134, 168) for x in (58, 110, 162, 214)
            if not (y == 168 and x >= 162)
        ),
        '<path d="M304 44l-24 28"/><circle cx="283" cy="48" r="4"/><circle cx="301" cy="68" r="4"/>',
    ),
    # Modelo 130: trimestres y el 20 % del rendimiento.
    "m130": (
        "".join(f'<rect {G if i == 2 else N} x="{58 + i * 52}" y="76" width="44" height="20" rx="6"/>' for i in range(4))
        + '<circle class="a1" cx="106" cy="160" r="40"/>'
        f'<path {G} d="M106 160V120A40 40 0 0 1 144.04 147.64Z"/>'
        '<rect class="n" x="170" y="132" width="86" height="8" rx="4"/><rect class="n" x="170" y="150" width="62" height="8" rx="4"/>'
        '<rect class="v" x="170" y="168" width="74" height="10" rx="5"/>',
        '<rect x="278" y="45" width="28" height="27" rx="4"/><path d="M278 54h28M285 40v8M299 40v8M286 63l4 4 7-7"/>',
    ),
    # Modelo 130 en 2027: calendario y pago domiciliado.
    "m130_2027": (
        '<rect class="c" x="59" y="77" width="88" height="80" rx="8"/>'
        f'<rect {G} x="58" y="76" width="90" height="20" rx="8"/>'
        + "".join(f'<rect class="{"a2" if (f, c) == (1, 2) else "n"}" x="{68 + c * 19}" y="{106 + f * 17}" width="12" height="10" rx="3"/>'
                  for f in range(3) for c in range(4))
        + '<rect class="a2" x="166" y="96" width="94" height="60" rx="9"/><rect class="n" x="166" y="110" width="94" height="10"/>'
        '<rect class="v" x="178" y="132" width="20" height="14" rx="3"/>'
        '<rect class="n" x="58" y="176" width="120" height="8" rx="4"/>'
        f'<rect {G} x="58" y="192" width="80" height="12" rx="6"/>',
        '<path d="M278 50l14-9 14 9zM282 54v13M292 54v13M302 54v13M277 72h30"/>',
    ),
    # IVA anual: cuatro trimestres que pasan a uno.
    "iva_anual": (
        '<rect class="n" x="58" y="76" width="90" height="10" rx="5"/>'
        + "".join(f'<rect class="a1" x="{x}" y="{y}" width="32" height="32" rx="6"/>' for x in (58, 98) for y in (98, 138))
        + '<path class="t" d="M144 136h34m-10-10 10 10-10 10"/>'
        f'<rect {G} x="192" y="98" width="68" height="72" rx="10"/>'
        '<rect class="w" x="204" y="116" width="44" height="6" rx="3"/><rect class="w" x="204" y="130" width="30" height="6" rx="3"/>'
        '<rect class="n" x="58" y="186" width="120" height="8" rx="4"/>',
        '<circle cx="292" cy="58" r="15"/><path d="M292 49v9l6 4"/>',
    ),
    # Rendimiento neto: la línea que sube.
    "rendimiento": (
        '<rect class="n" x="58" y="76" width="90" height="10" rx="5"/>'
        + "".join(f'<rect class="n" x="58" y="{y}" width="202" height="2" rx="1"/>' for y in (112, 146, 180))
        + '<path class="a1" d="M62 196L100 170 136 178 172 142 208 150 252 106V200H62z"/>'
        '<path class="t" d="M62 196L100 170 136 178 172 142 208 150 252 106"/>'
        f'<circle {G} cx="252" cy="106" r="8"/>',
        '<path d="M277 70l11-11 6 6 13-13M297 52h10v10"/>',
    ),
    # Sueldo neto: cartera y monedas.
    "sueldo": (
        '<rect class="n" x="58" y="76" width="90" height="10" rx="5"/>'
        '<rect class="a2" x="66" y="108" width="132" height="88" rx="14"/>'
        f'<rect {G} x="66" y="100" width="132" height="28" rx="10"/>'
        '<rect class="c" x="161" y="140" width="38" height="26" rx="8"/><circle class="v" cx="178" cy="153" r="5"/>'
        + "".join(f'<ellipse class="v" cx="236" cy="{y}" rx="22" ry="7"/><ellipse class="c" cx="236" cy="{y - 2}" rx="22" ry="7"/>'
                  for y in (194, 180, 166, 152)),
        '<path d="M292 40v20M284 52l8 8 8-8M278 64v8h28v-8"/>',
    ),
    # Cuánto facturar: la diana.
    "objetivo": (
        '<circle class="a1" cx="128" cy="150" r="58"/><circle class="p" cx="128" cy="150" r="42"/>'
        '<circle class="a2" cx="128" cy="150" r="27"/>'
        f'<circle {G} cx="128" cy="150" r="12"/>'
        '<path class="k" d="M214 82l-80 62M214 82l3-14M214 82l14-3"/>'
        '<rect class="n" x="200" y="150" width="60" height="8" rx="4"/><rect class="n" x="200" y="168" width="44" height="8" rx="4"/>',
        '<path d="M302 44a17 17 0 1 0 0 28M276 54h20M276 63h20"/>',
    ),
    # Calendario fiscal: el mes con días marcados.
    "calendario": (
        f'<rect {G} x="58" y="76" width="202" height="24" rx="8"/>'
        + "".join(
            f'<rect class="{ {(6, 0): "a2", (4, 1): "v", (2, 2): "a2"}.get((c, f), "n") }" x="{58 + c * 29.5}" y="{110 + f * 24}" width="24" height="18" rx="4"/>'
            if (c, f) not in ((1, 0), (5, 2), (3, 3)) else
            f'<rect {G} x="{58 + c * 29.5}" y="{110 + f * 24}" width="24" height="18" rx="4"/>'
            for f in range(4) for c in range(7)
            if not (f == 3 and c >= 4)
        ),
        '<path d="M282 66h20l-3-5v-8a7 7 0 0 0-14 0v8zM289 70a3 3 0 0 0 6 0"/>',
    ),
    # Transparencia: el escudo.
    "transparencia": (
        '<path class="a1" d="M159 80l56 20v40c0 36-26 58-56 68-30-10-56-32-56-68v-40z"/>'
        '<path class="t" d="M135 144l16 16 32-34"/>',
        '<rect x="280" y="56" width="24" height="18" rx="4"/><path d="M285 56v-6a7 7 0 0 1 14 0v6"/>',
    ),
    # Insertar en tu web: la ventana de código.
    "insertar": (
        '<rect class="n" x="58" y="76" width="202" height="18" rx="6"/>'
        '<circle class="a2" cx="70" cy="85" r="4"/><circle class="v" cx="82" cy="85" r="4"/><circle class="a1" cx="94" cy="85" r="4"/>'
        '<rect class="a2" x="58" y="108" width="60" height="8" rx="4"/>'
        '<rect class="n" x="76" y="124" width="110" height="8" rx="4"/>'
        f'<rect {G} x="76" y="140" width="80" height="8" rx="4"/>'
        '<rect class="n" x="94" y="156" width="90" height="8" rx="4"/>'
        '<rect class="v" x="76" y="172" width="70" height="8" rx="4"/>'
        '<rect class="a2" x="58" y="188" width="50" height="8" rx="4"/>',
        '<path d="M283 48l-9 10 9 10M301 48l9 10-9 10M296 44l-8 28"/>',
    ),
}

# Cuota de 2027: la misma escalera, con el calendario en el círculo.
DIBUJOS["cuota2027"] = (
    DIBUJOS["cuota"][0],
    '<rect x="278" y="45" width="28" height="27" rx="4"/><path d="M278 54h28M285 40v8M299 40v8M286 62h12"/>',
)

# Sobre esta web: la lista de comprobaciones, con la lupa en el círculo.
DIBUJOS["sobre"] = (
    '<rect class="n" x="58" y="76" width="110" height="10" rx="5"/>'
    + "".join(
        f'<circle class="v" cx="70" cy="{116 + i * 34}" r="11"/><path class="w-s" d="M65 {116 + i * 34}l4 4 7-7"/>'
        f'<rect class="n" x="92" y="{108 + i * 34}" width="{(150, 128, 140)[i]}" height="8" rx="4"/>'
        f'<rect class="n" x="92" y="{122 + i * 34}" width="{(96, 110, 84)[i]}" height="6" rx="3"/>'
        for i in range(3)
    ),
    '<circle cx="288" cy="54" r="11"/><path d="M296 62l9 9"/>',
)

# Las guías: pasos numerados y, al lado, un trozo del modelo.
_PASOS = (
    "".join(
        f'<circle {G if i == 0 else A2} cx="70" cy="{92 + i * 40}" r="11"/>'
        f'<rect class="n" x="92" y="{86 + i * 40}" width="{(100, 92, 80)[i]}" height="8" rx="4"/>'
        f'<rect class="n" x="92" y="{100 + i * 40}" width="{(64, 72, 50)[i]}" height="6" rx="3"/>'
        for i in range(3)
    )
    + '<path class="w-s" d="M65 92l4 4 7-7"/>'
)
_LIBRO = '<path d="M292 47c-5-4-11-5-16-4v27c5-1 11 0 16 4 5-4 11-5 16-4V43c-5-1-11 0-16 4zM292 47v27"/>'
DIBUJOS["guia303"] = (
    _PASOS
    + '<rect class="c" x="207" y="97" width="52" height="20" rx="4"/>'
    f'<rect {G} x="206" y="126" width="54" height="22" rx="4"/>'
    '<rect class="c" x="207" y="157" width="52" height="20" rx="4"/>',
    _LIBRO,
)
DIBUJOS["guia130"] = (
    _PASOS
    + '<circle class="a1" cx="232" cy="136" r="30"/>'
    f'<path {G} d="M232 136V106A30 30 0 0 1 260.53 126.73Z"/>',
    _LIBRO,
)

MARCO = (
    '<defs><linearGradient id="ilus-g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1b64a0"/>'
    '<stop offset="1" stop-color="#1f8a5b"/></linearGradient>'
    '<filter id="ilus-s" x="-25%" y="-25%" width="150%" height="150%"><feDropShadow class="sd" dx="0" dy="10" stdDeviation="12" flood-color="#102030"/></filter></defs>'
    '<rect class="b" x="76" y="16" width="240" height="170" rx="18" filter="url(#ilus-s)"/>'
    '<rect class="p" x="34" y="52" width="250" height="190" rx="20" filter="url(#ilus-s)"/>'
    "{dibujo}"
    '<circle cx="292" cy="58" r="34" fill="url(#ilus-g)" filter="url(#ilus-s)"/>'
    '<g class="i">{icono}</g>'
    '<rect class="p" x="190" y="212" width="126" height="42" rx="21" filter="url(#ilus-s)"/>'
    '<circle class="ok" cx="213" cy="233" r="12"/>'
    '<path class="w-s" d="M207 233l4.2 4.2 7.3-8"/>'
    '<rect class="v" x="233" y="229" width="66" height="8" rx="4"/>'
)


def svg(tipo):
    """El SVG de la cabecera para un tipo de página, o "" si no tiene."""
    if tipo not in DIBUJOS:
        return ""
    dibujo, icono = DIBUJOS[tipo]
    return (
        '<svg class="ilustracion" viewBox="0 0 360 280" aria-hidden="true" focusable="false">'
        + MARCO.format(dibujo=dibujo, icono=icono)
        + "</svg>"
    )
