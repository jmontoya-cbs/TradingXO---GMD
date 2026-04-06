"""
Genera el Manual de Usuario PDF para Trading Analyzer.
Manual profesional para principiantes absolutos.
Ejecutar: py generate_manual.py
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, KeepTogether
)
from reportlab.platypus.flowables import Flowable

# ── Colores ──
C_BG = HexColor('#0d1117')
C_GREEN = HexColor('#3fb950')
C_RED = HexColor('#f85149')
C_YELLOW = HexColor('#d29922')
C_BLUE = HexColor('#58a6ff')
C_PURPLE = HexColor('#a371f7')
C_TEXT = HexColor('#2d2d2d')
C_MUTED = HexColor('#555555')
C_ACCENT = HexColor('#1a56a8')
C_LIGHT_BG = HexColor('#f8f9fa')
C_WHITE = white

# ── Estilos ──
styles = getSampleStyleSheet()

s_title = ParagraphStyle('CT', parent=styles['Title'],
    fontSize=36, leading=44, textColor=C_WHITE, alignment=TA_CENTER,
    fontName='Helvetica-Bold', spaceAfter=10)

s_subtitle = ParagraphStyle('CS', parent=styles['Normal'],
    fontSize=16, leading=22, textColor=HexColor('#8b949e'), alignment=TA_CENTER,
    fontName='Helvetica')

s_h1 = ParagraphStyle('H1', parent=styles['Heading1'],
    fontSize=22, leading=28, textColor=C_ACCENT, fontName='Helvetica-Bold',
    spaceBefore=20, spaceAfter=12)

s_h2 = ParagraphStyle('H2', parent=styles['Heading2'],
    fontSize=16, leading=22, textColor=HexColor('#333'), fontName='Helvetica-Bold',
    spaceBefore=14, spaceAfter=8)

s_h3 = ParagraphStyle('H3', parent=styles['Heading3'],
    fontSize=13, leading=18, textColor=HexColor('#444'), fontName='Helvetica-Bold',
    spaceBefore=10, spaceAfter=6)

s_body = ParagraphStyle('B', parent=styles['Normal'],
    fontSize=10.5, leading=15.5, textColor=C_TEXT, fontName='Helvetica',
    alignment=TA_JUSTIFY, spaceAfter=7)

s_bullet = ParagraphStyle('BL', parent=s_body,
    leftIndent=20, bulletIndent=8, spaceBefore=2, spaceAfter=2)

s_sub_bullet = ParagraphStyle('SBL', parent=s_body,
    leftIndent=40, bulletIndent=28, spaceBefore=1, spaceAfter=1, fontSize=10)

s_tip = ParagraphStyle('Tip', parent=s_body,
    fontSize=10, leading=14, textColor=HexColor('#1a5f2a'),
    backColor=HexColor('#d4edda'), borderPadding=8, leftIndent=10)

s_warn = ParagraphStyle('Warn', parent=s_body,
    fontSize=10, leading=14, textColor=HexColor('#856404'),
    backColor=HexColor('#fff3cd'), borderPadding=8, leftIndent=10)

s_danger = ParagraphStyle('Dng', parent=s_body,
    fontSize=10, leading=14, textColor=HexColor('#721c24'),
    backColor=HexColor('#f8d7da'), borderPadding=8, leftIndent=10)

s_example = ParagraphStyle('Ex', parent=s_body,
    fontSize=10, leading=14, textColor=HexColor('#1b4d6e'),
    backColor=HexColor('#d1ecf1'), borderPadding=8, leftIndent=10)

s_code = ParagraphStyle('Code', parent=s_body,
    fontSize=10, leading=14, textColor=HexColor('#333'),
    backColor=HexColor('#e9ecef'), borderPadding=6, fontName='Courier', leftIndent=10)

s_toc = ParagraphStyle('TOC', parent=s_body,
    fontSize=12, leading=20, leftIndent=20, textColor=C_ACCENT)

s_toc_sub = ParagraphStyle('TOCS', parent=s_body,
    fontSize=10.5, leading=17, leftIndent=44, textColor=C_MUTED)

s_small = ParagraphStyle('Sm', parent=s_body,
    fontSize=9, leading=12, textColor=C_MUTED)

# ── Flowables ──
class SignalBox(Flowable):
    def __init__(self, signal, color, desc, width=480):
        super().__init__()
        self.signal = signal
        self.color = color
        self.desc = desc
        self.w = width
        self.height = 40

    def draw(self):
        c = self.canv
        c.setFillColor(HexColor('#f8f9fa'))
        c.roundRect(0, 0, self.w, self.height, 6, fill=1, stroke=0)
        c.setFillColor(self.color)
        c.roundRect(0, 0, 6, self.height, 3, fill=1, stroke=0)
        c.setFont('Helvetica-Bold', 12)
        c.drawString(16, self.height - 16, self.signal)
        c.setFillColor(C_TEXT)
        c.setFont('Helvetica', 9.5)
        c.drawString(16, 8, self.desc)


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(HexColor('#e0e0e0'))
    canvas.setLineWidth(0.5)
    canvas.line(doc.leftMargin, letter[1] - 40, letter[0] - doc.rightMargin, letter[1] - 40)
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(C_MUTED)
    canvas.drawString(doc.leftMargin, letter[1] - 36, 'Trading Analyzer - Manual de Usuario Profesional')
    canvas.line(doc.leftMargin, 40, letter[0] - doc.rightMargin, 40)
    canvas.drawString(doc.leftMargin, 26, 'Trading Analyzer v1.0 - Para uso educativo')
    canvas.drawRightString(letter[0] - doc.rightMargin, 26, f'Pagina {doc.page}')
    canvas.restoreState()


def cover_bg(canvas, doc):
    w, h = letter
    canvas.setFillColor(C_BG)
    canvas.rect(0, 0, w, h, fill=1, stroke=0)
    canvas.setFillColor(C_GREEN)
    canvas.rect(0, h * 0.48, w, 4, fill=1, stroke=0)
    canvas.setFillColor(C_BLUE)
    canvas.rect(0, h * 0.48 - 4, w, 4, fill=1, stroke=0)


# ── Helpers ──
def hr():
    return HRFlowable(width='100%', thickness=1, color=HexColor('#dee2e6'), spaceBefore=6, spaceAfter=6)

def tip(t):
    return Paragraph(f'<b>TIP PROFESIONAL:</b> {t}', s_tip)

def warn(t):
    return Paragraph(f'<b>IMPORTANTE:</b> {t}', s_warn)

def danger(t):
    return Paragraph(f'<b>ADVERTENCIA:</b> {t}', s_danger)

def example(t):
    return Paragraph(f'<b>EJEMPLO:</b> {t}', s_example)

def bullet(t):
    return Paragraph(f'<bullet>&bull;</bullet>{t}', s_bullet)

def sub_bullet(t):
    return Paragraph(f'<bullet>-</bullet>{t}', s_sub_bullet)

def sp(n=6):
    return Spacer(1, n)

def tbl(headers, rows, cw=None):
    data = [headers] + rows
    t = Table(data, colWidths=cw, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), C_ACCENT),
        ('TEXTCOLOR', (0, 0), (-1, 0), C_WHITE),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9.5),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('LEADING', (0, 0), (-1, -1), 13),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#dee2e6')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [C_WHITE, C_LIGHT_BG]),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    return t


# ══════════════════════════════════════════
# CONTENIDO
# ══════════════════════════════════════════
def build():
    doc = SimpleDocTemplate('Manual_Trading_Analyzer.pdf', pagesize=letter,
        topMargin=55, bottomMargin=55, leftMargin=58, rightMargin=58)

    s = []  # story
    W = doc.width

    # ── PORTADA ──
    s.append(Spacer(1, 150))
    s.append(Paragraph('TRADING ANALYZER', s_title))
    s.append(sp(8))
    s.append(Paragraph('Manual de Usuario Profesional',
        ParagraphStyle('x', parent=s_subtitle, fontSize=20, textColor=C_GREEN)))
    s.append(sp(20))
    s.append(Paragraph('Guia completa de analisis tecnico', s_subtitle))
    s.append(Paragraph('desde cero hasta operativa avanzada', s_subtitle))
    s.append(sp(50))
    s.append(Paragraph('Version 1.0 - Abril 2026', ParagraphStyle('v', parent=s_subtitle, fontSize=12)))
    s.append(sp(30))
    s.append(Paragraph('Broker: Deriv | Conexion en tiempo real via WebSocket',
        ParagraphStyle('v', parent=s_subtitle, fontSize=11, textColor=HexColor('#58a6ff'))))
    s.append(PageBreak())

    # ── TABLA DE CONTENIDOS ──
    s.append(Paragraph('TABLA DE CONTENIDOS', s_h1))
    s.append(hr())

    toc = [
        ('1', 'Que es el Trading y Como Funciona', [
            '1.1 Conceptos basicos que debes conocer',
            '1.2 Que son los CFDs y los indices sinteticos',
            '1.3 Como se gana (y se pierde) dinero',
        ]),
        ('2', 'Tu Primer Contacto con Trading Analyzer', [
            '2.1 Navegacion de la aplicacion',
            '2.2 Conectar a Deriv en tiempo real',
            '2.3 Simbolos y temporalidades',
        ]),
        ('3', 'El Grafico de Velas Japonesas', [
            '3.1 Anatomia de una vela',
            '3.2 Como leer tendencias',
            '3.3 Soportes y resistencias visuales',
        ]),
        ('4', 'Indicadores de Tendencia: SMA, EMA y VWAP', []),
        ('5', 'Indicadores de Momentum: RSI, Estocastico, Williams %R', []),
        ('6', 'Indicadores de Volatilidad: Bollinger Bands y ATR', []),
        ('7', 'MACD: El Rey de los Indicadores', []),
        ('8', 'Patrones de Velas: Lectura del Sentimiento', []),
        ('9', 'Puntos Pivot: Soportes y Resistencias Calculados', []),
        ('10', 'Sistema de Senales y Confluencia', []),
        ('11', 'Como Operar Paso a Paso', [
            '11.1 Checklist antes de operar',
            '11.2 Operacion de COMPRA paso a paso',
            '11.3 Operacion de VENTA paso a paso',
            '11.4 Cuando NO operar',
        ]),
        ('12', 'Gestion de Riesgo: La Clave del Exito', []),
        ('13', 'Psicologia del Trading', []),
        ('14', 'Errores Fatales que Debes Evitar', []),
        ('15', 'Plan de Aprendizaje: Tu Ruta de 30 Dias', []),
        ('16', 'Glosario de Terminos', []),
    ]

    for num, title, subs in toc:
        s.append(Paragraph(f'<b>{num}.</b> {title}', s_toc))
        for sub in subs:
            s.append(Paragraph(sub, s_toc_sub))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 1 - QUE ES EL TRADING
    # ══════════════════════════════════════
    s.append(Paragraph('1. QUE ES EL TRADING Y COMO FUNCIONA', s_h1))
    s.append(hr())

    s.append(Paragraph(
        'Si nunca has hecho trading antes, esta seccion es tu punto de partida. Vamos a explicar '
        'todo desde cero, sin asumir conocimientos previos.', s_body))

    s.append(Paragraph('1.1 Conceptos basicos que debes conocer', s_h2))

    s.append(Paragraph(
        '<b>Trading</b> significa comprar y vender activos financieros (divisas, indices, materias primas) '
        'con el objetivo de obtener ganancias a partir de los movimientos del precio. A diferencia '
        'de invertir (que es a largo plazo), el trading busca aprovechar movimientos de corto y '
        'mediano plazo.', s_body))

    s.append(Paragraph('<b>Conceptos clave:</b>', s_body))

    s.append(tbl(
        ['Termino', 'Que significa', 'Ejemplo simple'],
        [
            ['Activo', 'Lo que compras o vendes', 'EUR/USD, Volatility 100, Oro'],
            ['Precio de compra\n(Ask)', 'Precio al que puedes comprar', 'Si EUR/USD Ask = 1.0850,\npagas 1.0850 para comprar'],
            ['Precio de venta\n(Bid)', 'Precio al que puedes vender', 'Si EUR/USD Bid = 1.0848,\nrecibes 1.0848 al vender'],
            ['Spread', 'Diferencia entre Ask y Bid.\nEs el costo de operar.', 'Ask 1.0850 - Bid 1.0848 = 0.0002\nEse es tu costo por entrar'],
            ['Lote / Tamano', 'Cuanto dinero pones en\nla operacion', 'Un lote de $1 significa que por\ncada punto ganas o pierdes $1'],
            ['Stop Loss (SL)', 'Orden automatica que cierra\ntu operacion si pierdes mucho', 'Si compras a 1000 con SL en 995,\nlo maximo que pierdes es 5 puntos'],
            ['Take Profit (TP)', 'Orden automatica que cierra\ntu operacion al llegar a tu\nobjetivo de ganancia', 'Si compras a 1000 con TP en 1015,\nla operacion se cierra con +15 puntos'],
            ['Tendencia', 'Direccion general del precio', 'Alcista (sube), Bajista (baja),\nLateral (sin direccion)'],
        ],
        cw=[95, 140, W - 235]
    ))

    s.append(sp(8))
    s.append(Paragraph('1.2 Que son los CFDs y los indices sinteticos', s_h2))

    s.append(Paragraph(
        'En Deriv puedes operar <b>indices sinteticos</b> y <b>Forex</b>. Los indices sinteticos son '
        'instrumentos creados por algoritmos que simulan el comportamiento de mercados reales. '
        'Su gran ventaja es que estan disponibles <b>24 horas al dia, 7 dias a la semana</b>, '
        'incluyendo fines de semana.', s_body))

    s.append(Paragraph(
        'Operas mediante <b>CFDs</b> (Contratos por Diferencia): no compras el activo real, sino '
        'que especulas sobre si el precio subira o bajara. Esto te permite ganar tanto en mercados '
        'alcistas como bajistas.', s_body))

    s.append(sp(6))
    s.append(Paragraph('1.3 Como se gana (y se pierde) dinero', s_h2))

    s.append(Paragraph('<b>Para ganar comprando (posicion larga):</b>', s_body))
    s.append(bullet('Compras a un precio bajo y vendes a un precio mas alto'))
    s.append(bullet('Ganancia = (Precio de venta - Precio de compra) x Tamano de posicion'))
    s.append(example('Compras Volatility 100 a 1000.00 y vendes a 1012.50. Con $1 por punto, ganaste $12.50'))

    s.append(sp(4))
    s.append(Paragraph('<b>Para ganar vendiendo (posicion corta):</b>', s_body))
    s.append(bullet('Vendes a un precio alto y recompras a un precio mas bajo'))
    s.append(bullet('Ganancia = (Precio de venta - Precio de recompra) x Tamano de posicion'))
    s.append(example('Vendes EUR/USD a 1.0850 y recompras a 1.0820. Con $10 por pip, ganaste $30'))

    s.append(sp(4))
    s.append(danger(
        'Puedes perder dinero de la misma forma: si compras y el precio baja, o si vendes '
        'y el precio sube, pierdes la diferencia. Por eso el Stop Loss es OBLIGATORIO.'))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 2 - PRIMER CONTACTO
    # ══════════════════════════════════════
    s.append(Paragraph('2. TU PRIMER CONTACTO CON TRADING ANALYZER', s_h1))
    s.append(hr())

    s.append(Paragraph(
        'Trading Analyzer es tu asistente de analisis tecnico. Analiza el precio usando multiples '
        'indicadores matematicos y te dice si las condiciones son favorables para comprar, vender, '
        'o si es mejor no hacer nada.', s_body))

    s.append(Paragraph('2.1 Navegacion de la aplicacion', s_h2))

    s.append(tbl(
        ['Pestana', 'Icono', 'Para que sirve'],
        [
            ['Grafico', 'Grafico de barras', 'Muestra el grafico de velas con indicadores.\nAqui ves la accion del precio en tiempo real.\nIncluye overlays (medias moviles, Bollinger)\ny paneles inferiores (RSI, MACD, etc.)'],
            ['Senales', 'Diana / objetivo', 'Muestra la senal principal (COMPRA/VENTA/NEUTRAL),\nla tabla detallada de cada indicador con su peso,\nlos patrones de velas detectados y los Puntos Pivot.\nEs el "veredicto" del analisis.'],
            ['Datos', 'Enchufe', 'Conectar a Deriv en vivo, cargar un archivo CSV\ncon datos historicos, o generar datos demo para\npracticar sin riesgo.'],
        ],
        cw=[65, 85, W - 150]
    ))

    s.append(sp(4))
    s.append(Paragraph(
        'En la pestana <b>Grafico</b> encontraras dos filas de botones:', s_body))
    s.append(bullet('<b>Overlays:</b> Se dibujan encima del grafico de velas. Incluyen SMA 20, SMA 50, EMA 9, EMA 21, Bollinger Bands y VWAP. Haz clic para activar/desactivar cada uno.'))
    s.append(bullet('<b>Paneles:</b> Se muestran como graficos separados debajo de las velas. Incluyen RSI, MACD, Estocastico, ATR y Volumen.'))

    s.append(sp(6))
    s.append(Paragraph('2.2 Conectar a Deriv en tiempo real', s_h2))

    s.append(Paragraph('<b>Paso 1:</b> Abre la pestana <b>Datos</b>.', s_body))
    s.append(Paragraph('<b>Paso 2:</b> En "Conectar a Deriv en Tiempo Real", elige el simbolo.', s_body))
    s.append(Paragraph('<b>Paso 3:</b> Elige la temporalidad (recomendado: 15m o 1H para empezar).', s_body))
    s.append(Paragraph('<b>Paso 4:</b> Presiona <b>Conectar</b>.', s_body))
    s.append(Paragraph('<b>Paso 5:</b> Veras un punto verde pulsante indicando conexion activa. Cambia a las pestanas Grafico o Senales.', s_body))

    s.append(sp(4))
    s.append(tip('No necesitas cuenta de Deriv ni API key para ver los datos. La conexion es publica y gratuita.'))

    s.append(sp(6))
    s.append(Paragraph('2.3 Simbolos y temporalidades', s_h2))

    s.append(Paragraph('<b>Indices Sinteticos (disponibles 24/7):</b>', s_h3))
    s.append(tbl(
        ['Simbolo', 'Volatilidad', 'Recomendado para'],
        [
            ['Volatility 10 (R_10)', 'Muy baja', 'Principiantes. Movimientos lentos y predecibles.'],
            ['Volatility 25 (R_25)', 'Baja', 'Principiantes-Intermedios.'],
            ['Volatility 50 (R_50)', 'Media', 'Intermedios. Balance entre velocidad y control.'],
            ['Volatility 75 (R_75)', 'Media-Alta', 'Intermedios-Avanzados.'],
            ['Volatility 100 (R_100)', 'Alta', 'Avanzados. Rapido, mas oportunidades pero mas riesgo.'],
            ['Boom 500/1000', 'Especial', 'Avanzados. Spikes alcistas periodicos.'],
            ['Crash 500/1000', 'Especial', 'Avanzados. Spikes bajistas periodicos.'],
        ],
        cw=[130, 80, W - 210]
    ))

    s.append(sp(4))
    s.append(Paragraph('<b>Temporalidades:</b>', s_h3))
    s.append(tbl(
        ['Tiempo', 'Estilo', 'Descripcion'],
        [
            ['1 minuto', 'Scalping', 'Operaciones de segundos a minutos. Muy rapido,\nmucho "ruido" (movimientos aleatorios). Para expertos.'],
            ['5 minutos', 'Scalping', 'Operaciones de 15-60 min. Rapido pero manejable.'],
            ['15 minutos', 'Day Trading', 'RECOMENDADO PARA INICIAR. Buen balance entre\nsenal y ruido. Operaciones de 1-4 horas.'],
            ['30 minutos', 'Day Trading', 'Buenas senales. Operaciones de 2-6 horas.'],
            ['1 hora', 'Swing Intraday', 'RECOMENDADO. Senales muy limpias y confiables.\nOperaciones de 4-24 horas.'],
            ['4 horas', 'Swing Trading', 'Operaciones de 1-5 dias. Muy confiable.'],
            ['1 dia', 'Position Trading', 'Vision macro. Operaciones de semanas.'],
        ],
        cw=[70, 90, W - 160]
    ))

    s.append(sp(4))
    s.append(warn('Si eres principiante, empieza con <b>Volatility 10 o 25</b> en temporalidad de <b>15 minutos o 1 hora</b>. Menos volatilidad = menos riesgo = mas tiempo para pensar.'))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 3 - VELAS JAPONESAS
    # ══════════════════════════════════════
    s.append(Paragraph('3. EL GRAFICO DE VELAS JAPONESAS', s_h1))
    s.append(hr())

    s.append(Paragraph(
        'Las velas japonesas fueron inventadas en Japon hace mas de 300 anos para analizar el precio '
        'del arroz. Hoy son el estandar mundial en trading. Cada vela cuenta una historia sobre '
        'la batalla entre compradores y vendedores.', s_body))

    s.append(Paragraph('3.1 Anatomia de una vela', s_h2))

    s.append(tbl(
        ['Parte de la Vela', 'Que es', 'Que te dice'],
        [
            ['Apertura (Open)', 'Primer precio del periodo', 'Donde empezo la "pelea"'],
            ['Cierre (Close)', 'Ultimo precio del periodo', 'Quien "gano" la pelea'],
            ['Maximo (High)', 'Precio mas alto alcanzado', 'Hasta donde llegaron los compradores'],
            ['Minimo (Low)', 'Precio mas bajo alcanzado', 'Hasta donde llegaron los vendedores'],
            ['Cuerpo', 'Rectangulo entre Open y Close', 'La fuerza del movimiento.\nCuerpo grande = movimiento fuerte.\nCuerpo pequeno = indecision.'],
            ['Mecha superior\n(sombra)', 'Linea fina arriba del cuerpo', 'Rechazo del precio alto.\nMecha larga = vendedores rechazaron ese nivel.'],
            ['Mecha inferior\n(sombra)', 'Linea fina debajo del cuerpo', 'Rechazo del precio bajo.\nMecha larga = compradores defendieron ese nivel.'],
        ],
        cw=[105, 140, W - 245]
    ))

    s.append(sp(6))
    s.append(Paragraph('<b>Colores en Trading Analyzer:</b>', s_body))
    s.append(SignalBox('VELA VERDE (Alcista)', C_GREEN, 'El cierre es MAYOR que la apertura. Los compradores ganaron. El precio SUBIO.'))
    s.append(sp(4))
    s.append(SignalBox('VELA ROJA (Bajista)', C_RED, 'El cierre es MENOR que la apertura. Los vendedores ganaron. El precio BAJO.'))

    s.append(sp(8))
    s.append(Paragraph('3.2 Como leer tendencias', s_h2))

    s.append(Paragraph('<b>Tendencia alcista (el precio sube):</b>', s_body))
    s.append(bullet('Las velas hacen <b>maximos mas altos</b> y <b>minimos mas altos</b> (como subir escaleras)'))
    s.append(bullet('Predominan las velas verdes'))
    s.append(bullet('El precio esta por encima de las medias moviles'))
    s.append(example('Imagina una escalera subiendo: cada escalon (minimo de la vela) es mas alto que el anterior.'))

    s.append(sp(4))
    s.append(Paragraph('<b>Tendencia bajista (el precio baja):</b>', s_body))
    s.append(bullet('Las velas hacen <b>maximos mas bajos</b> y <b>minimos mas bajos</b> (como bajar escaleras)'))
    s.append(bullet('Predominan las velas rojas'))
    s.append(bullet('El precio esta por debajo de las medias moviles'))

    s.append(sp(4))
    s.append(Paragraph('<b>Rango / Consolidacion (sin direccion):</b>', s_body))
    s.append(bullet('El precio se mueve entre dos niveles sin romper ninguno'))
    s.append(bullet('Las velas alternan verde y rojo sin patron claro'))
    s.append(bullet('Los indicadores dan senales contradictorias'))
    s.append(warn('Cuando el mercado esta en rango, la mejor decision suele ser <b>NO operar</b> y esperar a que se defina una tendencia.'))

    s.append(sp(6))
    s.append(Paragraph('3.3 Soportes y resistencias visuales', s_h2))
    s.append(Paragraph(
        'Un <b>soporte</b> es un nivel de precio donde el precio deja de bajar y rebota al alza. '
        'Una <b>resistencia</b> es un nivel donde el precio deja de subir y rebota a la baja. '
        'Son como "pisos" y "techos" del precio.', s_body))
    s.append(bullet('Si el precio se acerca a un soporte y rebota, es una zona de compra potencial'))
    s.append(bullet('Si el precio se acerca a una resistencia y rebota, es una zona de venta potencial'))
    s.append(bullet('Si el precio <b>rompe</b> un soporte o resistencia con una vela grande, es probable que continue en esa direccion'))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 4 - INDICADORES TENDENCIA
    # ══════════════════════════════════════
    s.append(Paragraph('4. INDICADORES DE TENDENCIA: SMA, EMA Y VWAP', s_h1))
    s.append(hr())

    s.append(Paragraph(
        'Los indicadores de tendencia son lineas que se superponen al grafico de velas. '
        'Te ayudan a ver la direccion general del precio filtrando el "ruido" de las fluctuaciones '
        'pequenas. Piensa en ellos como un "GPS" que te muestra si el precio va hacia arriba o hacia abajo.', s_body))

    # SMA
    s.append(Paragraph('SMA - Media Movil Simple', s_h2))
    s.append(Paragraph(
        'La SMA calcula el promedio de los ultimos N precios de cierre. Por ejemplo, la SMA 20 '
        'suma los ultimos 20 cierres y los divide entre 20. Es una linea suave que sigue al precio.', s_body))

    s.append(tbl(
        ['Indicador', 'Color', 'Periodos', 'Para que sirve'],
        [
            ['SMA 20', 'Naranja', '20', 'Tendencia de CORTO plazo. Reacciona rapido.\nMuestra el impulso reciente del precio.'],
            ['SMA 50', 'Morado', '50', 'Tendencia de MEDIANO plazo. Mas estable.\nFiltra mejor el ruido.'],
        ],
        cw=[70, 65, 60, W - 195]
    ))

    s.append(sp(4))
    s.append(Paragraph('<b>Reglas de lectura:</b>', s_body))
    s.append(bullet('Precio <b>por encima</b> de la SMA = tendencia alcista (el precio esta "caro" vs el promedio)'))
    s.append(bullet('Precio <b>por debajo</b> de la SMA = tendencia bajista (el precio esta "barato" vs el promedio)'))
    s.append(bullet('SMA 20 <b>cruza hacia arriba</b> a SMA 50 = <b>Golden Cross</b> = COMPRA'))
    s.append(bullet('SMA 20 <b>cruza hacia abajo</b> a SMA 50 = <b>Death Cross</b> = VENTA'))
    s.append(bullet('La SMA actua como <b>soporte/resistencia dinamica</b>: el precio tiende a rebotar en ella'))

    s.append(sp(4))
    s.append(example(
        'Si ves que el precio cae y toca la SMA 20, y luego rebota hacia arriba con una vela verde, '
        'la SMA 20 actuo como "piso". Es una zona de compra potencial.'))

    # EMA
    s.append(sp(6))
    s.append(Paragraph('EMA - Media Movil Exponencial', s_h2))
    s.append(Paragraph(
        'La EMA es similar a la SMA pero da <b>mas importancia a los precios recientes</b>. '
        'Esto la hace mas rapida y sensible a cambios del precio. Es la favorita de traders profesionales.', s_body))

    s.append(tbl(
        ['Indicador', 'Color', 'Velocidad', 'Uso'],
        [
            ['EMA 9', 'Verde', 'Muy rapida', 'Detecta cambios de tendencia rapidamente.\nIdeal para entradas y salidas de corto plazo.'],
            ['EMA 21', 'Rosa', 'Rapida', 'Confirma la tendencia de corto plazo.\nMenos senales falsas que la EMA 9.'],
        ],
        cw=[70, 65, 70, W - 205]
    ))

    s.append(sp(4))
    s.append(Paragraph('<b>Cruce EMA 9/21 - La senal mas importante (Peso: 3):</b>', s_body))
    s.append(SignalBox('COMPRA - Golden Cross', C_GREEN, 'EMA 9 (verde) cruza POR ENCIMA de EMA 21 (rosa). Momento de comprar.'))
    s.append(sp(4))
    s.append(SignalBox('VENTA - Death Cross', C_RED, 'EMA 9 (verde) cruza POR DEBAJO de EMA 21 (rosa). Momento de vender.'))

    s.append(sp(4))
    s.append(tip('El cruce de EMAs es una de las senales mas confiables. Cuando ocurre un Golden Cross y ademas el RSI esta en sobreventa, tienes una confluencia muy fuerte.'))

    # Tendencia combinada
    s.append(sp(6))
    s.append(Paragraph('Senal de Tendencia Combinada (Peso: 2)', s_h2))
    s.append(Paragraph('La app evalua si precio, SMA 20 y SMA 50 estan alineados:', s_body))
    s.append(SignalBox('COMPRA - Alcista', C_GREEN, 'Precio > SMA20 > SMA50. Todo alineado al alza. La tendencia es TU amiga.'))
    s.append(sp(3))
    s.append(SignalBox('VENTA - Bajista', C_RED, 'Precio < SMA20 < SMA50. Todo alineado a la baja.'))
    s.append(sp(3))
    s.append(SignalBox('NEUTRAL', C_YELLOW, 'Las medias estan entrelazadas. Mercado sin direccion clara. No operes.'))

    # VWAP
    s.append(sp(6))
    s.append(Paragraph('VWAP - Precio Medio Ponderado por Volumen', s_h2))
    s.append(Paragraph(
        'El VWAP (linea morada clara) muestra el precio "justo" segun el volumen operado. '
        'Los traders institucionales (bancos, fondos) lo usan como referencia.', s_body))
    s.append(bullet('Precio encima del VWAP = compradores dominan, sesgo alcista'))
    s.append(bullet('Precio debajo del VWAP = vendedores dominan, sesgo bajista'))
    s.append(bullet('El precio tiende a regresar al VWAP como un iman'))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 5 - MOMENTUM
    # ══════════════════════════════════════
    s.append(Paragraph('5. INDICADORES DE MOMENTUM', s_h1))
    s.append(hr())

    s.append(Paragraph(
        'El momentum mide la <b>velocidad y fuerza</b> con la que se mueve el precio. '
        'Te ayudan a responder: "El movimiento actual tiene fuerza para continuar o se esta agotando?" '
        'Estos indicadores se muestran en paneles separados debajo del grafico principal.', s_body))

    # RSI
    s.append(Paragraph('RSI - Indice de Fuerza Relativa (Peso: 1-2)', s_h2))
    s.append(Paragraph(
        'El RSI es probablemente el indicador mas popular del mundo. Oscila entre 0 y 100 y mide '
        'si el precio ha subido o bajado "demasiado rapido". Usa 14 periodos.', s_body))

    s.append(Paragraph('<b>En el panel RSI veras:</b>', s_body))
    s.append(bullet('Linea morada: el valor actual del RSI'))
    s.append(bullet('Linea roja punteada en 70: zona de sobrecompra'))
    s.append(bullet('Linea verde punteada en 30: zona de sobreventa'))
    s.append(bullet('Linea gris punteada en 50: punto medio'))

    s.append(sp(4))
    s.append(tbl(
        ['Zona RSI', 'Senal', 'Que significa', 'Peso'],
        [
            ['0 - 30', 'COMPRA', 'SOBREVENTA. El precio bajo demasiado rapido.\nEs como un resorte comprimido: probable rebote al alza.\nLos vendedores estan agotados.', '2'],
            ['30 - 40', 'COMPRA\n(debil)', 'Zona baja. El precio puede estar recuperandose.\nLa fuerza vendedora disminuye.', '1'],
            ['40 - 60', 'NEUTRAL', 'Zona de equilibrio. Ni sobrecompra ni sobreventa.\nNo hay senal clara del RSI.', '0'],
            ['60 - 70', 'VENTA\n(debil)', 'Zona alta. Los compradores empiezan a agotarse.\nPrecaucion en compras.', '1'],
            ['70 - 100', 'VENTA', 'SOBRECOMPRA. El precio subio demasiado rapido.\nProbable correccion a la baja.\nLos compradores estan agotados.', '2'],
        ],
        cw=[60, 55, W - 155, 40]
    ))

    s.append(sp(4))
    s.append(example(
        'El RSI esta en 25 (sobreventa) y empieza a subir. Al mismo tiempo, ves un Hammer en el grafico. '
        'Esto indica que los vendedores se agotaron y los compradores estan entrando. Buena senal de compra.'))

    s.append(sp(4))
    s.append(warn(
        'En tendencias muy fuertes, el RSI puede quedarse en sobrecompra (>70) o sobreventa (<30) '
        'durante mucho tiempo. NO operes contra la tendencia solo porque el RSI esta en una zona extrema. '
        'Siempre confirma con otros indicadores.'))

    # Estocastico
    s.append(sp(6))
    s.append(Paragraph('Estocastico (Peso: 1-2)', s_h2))
    s.append(Paragraph(
        'El Estocastico compara el precio actual con el rango alto-bajo de los ultimos 14 periodos. '
        'Tiene dos lineas que se cruzan y generan senales:', s_body))
    s.append(bullet('<b>%K (azul):</b> Linea rapida. Reacciona primero.'))
    s.append(bullet('<b>%D (naranja):</b> Linea lenta. Es el promedio de %K. Funciona como "gatillo".'))

    s.append(sp(4))
    s.append(tbl(
        ['Condicion', 'Senal', 'Significado', 'Peso'],
        [
            ['%K < 20 y cruza\nencima de %D', 'COMPRA', 'Cruce alcista en sobreventa.\nEs la senal MAS fuerte del Estocastico.', '2'],
            ['%K < 20\n(sin cruce)', 'COMPRA\n(debil)', 'En sobreventa pero sin confirmacion\ndel cruce. Espera el cruce.', '1'],
            ['%K > 80 y cruza\ndebajo de %D', 'VENTA', 'Cruce bajista en sobrecompra.\nSenal muy fuerte de caida.', '2'],
            ['%K > 80\n(sin cruce)', 'VENTA\n(debil)', 'En sobrecompra pero sin confirmacion.\nEspera el cruce.', '1'],
            ['20 < %K < 80', 'NEUTRAL', 'Zona normal. Sin senal.', '0'],
        ],
        cw=[105, 55, W - 200, 40]
    ))

    # Williams %R
    s.append(sp(6))
    s.append(Paragraph('Williams %R (Peso: 1)', s_h2))
    s.append(Paragraph(
        'Creado por Larry Williams, funciona similar al Estocastico pero invertido (oscila entre 0 y -100). '
        'Es una confirmacion adicional de sobrecompra/sobreventa.', s_body))
    s.append(bullet('<b>Menor a -80:</b> COMPRA. Sobreventa.'))
    s.append(bullet('<b>Entre -80 y -20:</b> NEUTRAL. Zona normal.'))
    s.append(bullet('<b>Mayor a -20:</b> VENTA. Sobrecompra.'))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 6 - VOLATILIDAD
    # ══════════════════════════════════════
    s.append(Paragraph('6. INDICADORES DE VOLATILIDAD', s_h1))
    s.append(hr())

    s.append(Paragraph(
        'La volatilidad mide cuanto se mueve el precio. Alta volatilidad = movimientos grandes y rapidos. '
        'Baja volatilidad = movimientos pequenos y lentos. Estos indicadores te ayudan a ajustar '
        'tu estrategia segun las condiciones del mercado.', s_body))

    # Bollinger
    s.append(Paragraph('Bandas de Bollinger (Peso: 2)', s_h2))
    s.append(Paragraph(
        'Son 3 lineas azules en el grafico que forman un "canal" alrededor del precio:', s_body))
    s.append(bullet('<b>Banda superior:</b> SMA 20 + 2 desviaciones estandar (techo estadistico)'))
    s.append(bullet('<b>Banda media:</b> SMA 20 (el promedio)'))
    s.append(bullet('<b>Banda inferior:</b> SMA 20 - 2 desviaciones estandar (piso estadistico)'))

    s.append(sp(4))
    s.append(Paragraph(
        '<b>Concepto clave:</b> Estadisticamente, el 95% del tiempo el precio se mantiene dentro de las bandas. '
        'Cuando toca o sale de una banda, es un evento significativo.', s_body))

    s.append(sp(4))
    s.append(tbl(
        ['Lo que ves', 'Senal', 'Que hacer'],
        [
            ['Precio toca la banda\nINFERIOR', 'COMPRA\n(Peso 2)', 'El precio llego a un extremo bajo estadistico.\nAlta probabilidad de rebote al alza.\nBusca confirmacion con RSI en sobreventa.'],
            ['Precio toca la banda\nSUPERIOR', 'VENTA\n(Peso 2)', 'El precio llego a un extremo alto estadistico.\nAlta probabilidad de retroceso.\nBusca confirmacion con RSI en sobrecompra.'],
            ['Bandas MUY juntas\n(Squeeze)', 'NEUTRAL\n(Alerta)', 'ATENCION: Volatilidad muy baja.\nSe aproxima un movimiento FUERTE.\nNo indica direccion, solo que viene algo grande.\nEspera la ruptura para operar.'],
            ['Bandas MUY separadas', 'Precaucion', 'Volatilidad extrema. El movimiento podria\nestar agotandose. Cuidado al entrar.'],
        ],
        cw=[120, 65, W - 185]
    ))

    s.append(sp(4))
    s.append(tip(
        'El "Squeeze" de Bollinger (ancho < 2%) es una de las senales mas poderosas en trading. '
        'Es como el silencio antes de la tormenta. Cuando las bandas se comprimen, se viene un '
        'movimiento explosivo. Combina con MACD y EMA para saber la direccion.'))

    # ATR
    s.append(sp(6))
    s.append(Paragraph('ATR - Average True Range (Panel inferior)', s_h2))
    s.append(Paragraph(
        'El ATR mide cuanto se mueve el precio en promedio por periodo. Es TU MEJOR HERRAMIENTA '
        'para calcular donde poner el Stop Loss y el Take Profit. No indica direccion, solo magnitud.', s_body))

    s.append(Paragraph('<b>Usos practicos del ATR:</b>', s_body))

    s.append(tbl(
        ['Uso', 'Formula', 'Ejemplo (ATR = 5 puntos)'],
        [
            ['Stop Loss', '1.5x - 2x ATR\npor debajo/encima\nde tu entrada', 'Compras a 1000.\nSL = 1000 - (5 x 1.5) = 992.5\nRiesgo maximo: 7.5 puntos'],
            ['Take Profit', '2x - 3x ATR\nen direccion\nde la operacion', 'Compras a 1000.\nTP = 1000 + (5 x 2.5) = 1012.5\nGanancia objetivo: 12.5 puntos'],
            ['Tamano de posicion', 'ATR alto = posicion\nmas pequena\nATR bajo = normal', 'Si ATR es el doble de lo normal,\nreduce tu tamano a la mitad\npara mantener el mismo riesgo.'],
        ],
        cw=[100, 110, W - 210]
    ))

    s.append(sp(4))
    s.append(Paragraph(
        'La app muestra el ATR como valor absoluto y como porcentaje del precio, '
        'lo cual es util para comparar volatilidad entre activos diferentes.', s_body))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 7 - MACD
    # ══════════════════════════════════════
    s.append(Paragraph('7. MACD: EL REY DE LOS INDICADORES', s_h1))
    s.append(hr())

    s.append(Paragraph(
        'El MACD (Moving Average Convergence Divergence) es considerado por muchos traders profesionales '
        'como el indicador mas completo. Combina informacion de tendencia Y momentum en un solo lugar. '
        'La app usa la configuracion estandar mundial: periodos 12, 26, 9.', s_body))

    s.append(Paragraph('Componentes (lo que ves en el panel MACD)', s_h2))
    s.append(tbl(
        ['Componente', 'Color', 'Que es', 'Como leerlo'],
        [
            ['Linea MACD', 'Azul', 'EMA(12) - EMA(26)', 'Si esta arriba de cero = alcista.\nAbajo de cero = bajista.'],
            ['Linea Signal', 'Naranja', 'EMA(9) del MACD', 'Funciona como "gatillo".\nCuando MACD la cruza, genera senal.'],
            ['Histograma', 'Verde/Rojo', 'MACD - Signal', 'Verde = momentum alcista.\nRojo = momentum bajista.\nAltura = fuerza del momentum.'],
            ['Linea Cero', 'Gris puntead.', 'Referencia', 'Separa territorio alcista de bajista.'],
        ],
        cw=[85, 70, 100, W - 255]
    ))

    s.append(sp(6))
    s.append(Paragraph('Senales del MACD (las mas importantes de la app)', s_h2))

    s.append(tbl(
        ['Evento', 'Senal', 'Peso', 'Que hacer'],
        [
            ['Histograma cruza de\nnegativo a POSITIVO', 'COMPRA', '3', 'La senal MAS FUERTE. El momentum cambio de\nbajista a alcista. Momento ideal para comprar.'],
            ['Histograma cruza de\npositivo a NEGATIVO', 'VENTA', '3', 'La senal MAS FUERTE. El momentum cambio de\nalcista a bajista. Momento de vender.'],
            ['Histograma es positivo\n(barras verdes)', 'COMPRA\n(debil)', '1', 'El momentum sigue siendo alcista pero\nno hay cruce nuevo. Mantener compra.'],
            ['Histograma es negativo\n(barras rojas)', 'VENTA\n(debil)', '1', 'El momentum sigue siendo bajista.\nMantener venta o no comprar.'],
        ],
        cw=[115, 55, 35, W - 205]
    ))

    s.append(sp(6))
    s.append(Paragraph('Divergencias MACD (Peso: 2) - Senal Avanzada', s_h2))
    s.append(Paragraph(
        'Las divergencias son senales "ocultas" que anticipan cambios de tendencia. Ocurren cuando '
        'el precio y el MACD cuentan historias diferentes:', s_body))

    s.append(sp(4))
    s.append(SignalBox('DIVERGENCIA ALCISTA = COMPRA', C_GREEN,
        'El precio hace minimos MAS BAJOS pero el MACD hace minimos MAS ALTOS. Fuerza compradora oculta.'))
    s.append(sp(4))
    s.append(Paragraph(
        'Esto significa que aunque el precio sigue bajando, la fuerza de la caida se esta debilitando. '
        'Los compradores estan ganando terreno "por debajo del agua".', s_body))

    s.append(sp(4))
    s.append(SignalBox('DIVERGENCIA BAJISTA = VENTA', C_RED,
        'El precio hace maximos MAS ALTOS pero el MACD hace maximos MAS BAJOS. Debilidad oculta.'))
    s.append(sp(4))
    s.append(Paragraph(
        'Esto significa que aunque el precio sigue subiendo, la fuerza de la subida se esta agotando. '
        'Es como un auto que acelera pero el motor empieza a fallar.', s_body))

    s.append(sp(4))
    s.append(warn('Las divergencias son senales de "anticipacion". Pueden tardar varios periodos en materializarse. NO operes solo por ver una divergencia. Espera confirmacion del cruce del histograma o de un patron de vela.'))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 8 - PATRONES
    # ══════════════════════════════════════
    s.append(Paragraph('8. PATRONES DE VELAS: LECTURA DEL SENTIMIENTO', s_h1))
    s.append(hr())

    s.append(Paragraph(
        'Los patrones de velas revelan la psicologia del mercado: miedo, codicia, indecision. '
        'La app los detecta automaticamente en la ultima vela y los muestra en la pestana Senales. '
        'Son como "huellas" que dejan compradores y vendedores.', s_body))

    s.append(tbl(
        ['Patron', 'Tipo', 'Como se ve', 'Que significa', 'Como operar'],
        [
            ['Doji', 'NEUTRAL',
             'Cuerpo minimo.\nApert. = Cierre.',
             'Indecision total.\nNi compradores ni\nvendedores ganan.',
             'NO operes. Espera la\nsiguiente vela para\nver quien gana.'],
            ['Hammer\n(Martillo)', 'COMPRA',
             'Mecha inferior\nmuy larga (2x\nel cuerpo). Aparece\ntras una caida.',
             'Los vendedores empujaron\nel precio abajo pero los\ncompradores lo recuperaron.\nFuerza compradora.',
             'Compra si la vela\nsiguiente cierra\nverde. SL debajo del\nminimo del Hammer.'],
            ['Hanging Man\n(Hombre\ncolgado)', 'VENTA',
             'Igual al Hammer\npero aparece tras\nuna subida.',
             'Los compradores perdieron\nfuerza. Los vendedores\nestan entrando.',
             'Vende si la vela\nsiguiente cierra roja.\nSL encima del maximo.'],
            ['Inverted\nHammer', 'COMPRA',
             'Mecha superior\nmuy larga. Aparece\ntras una caida.',
             'Los compradores intentaron\nsubir pero no pudieron\nmantener. Sin embargo,\nla presion compradora\nesta creciendo.',
             'Compra con\nconfirmacion (siguiente\nvela verde).'],
            ['Shooting\nStar', 'VENTA',
             'Mecha superior\nmuy larga. Aparece\ntras una subida.',
             'Los compradores empujaron\narriba pero los vendedores\nrechazaron ese nivel\ncon fuerza.',
             'Vende si la vela\nsiguiente cierra roja.\nSL encima de la mecha.'],
            ['Bullish\nEngulfing', 'COMPRA\nFUERTE',
             'Vela verde grande\nque "envuelve"\ncompletamente la\nvela roja anterior.',
             'Los compradores\naplastaron a los vendedores\ncompletamente.\nReversion alcista fuerte.',
             'COMPRA. Una de las\nsenales mas confiables.\nSL debajo del minimo\nde la vela envolvente.'],
            ['Bearish\nEngulfing', 'VENTA\nFUERTE',
             'Vela roja grande\nque "envuelve"\ncompletamente la\nvela verde anterior.',
             'Los vendedores aplastaron\na los compradores.\nReversion bajista fuerte.',
             'VENTA. Muy confiable.\nSL encima del maximo\nde la vela envolvente.'],
        ],
        cw=[65, 50, 95, 115, W - 325]
    ))

    s.append(sp(6))
    s.append(tip(
        'Los patrones Engulfing (envolventes) son los mas confiables, especialmente cuando aparecen '
        'en zonas de soporte (Bullish) o resistencia (Bearish). Si coinciden con RSI extremo y '
        'cruce de MACD, la senal es MUY fuerte.'))

    s.append(sp(4))
    s.append(warn(
        'NUNCA operes un patron de vela aislado. Un Hammer solo no es suficiente. '
        'Siempre busca confirmacion: que la siguiente vela cierre en la direccion esperada '
        'y que otros indicadores lo apoyen.'))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 9 - PIVOT
    # ══════════════════════════════════════
    s.append(Paragraph('9. PUNTOS PIVOT: SOPORTES Y RESISTENCIAS CALCULADOS', s_h1))
    s.append(hr())

    s.append(Paragraph(
        'Los Puntos Pivot son niveles de precio calculados matematicamente usando el maximo, minimo '
        'y cierre del periodo anterior. Son usados por traders institucionales y de piso en todo el mundo '
        'como niveles clave donde el precio tiende a reaccionar.', s_body))

    s.append(tbl(
        ['Nivel', 'Color', 'Funcion', 'Como usarlo en tu operativa'],
        [
            ['R3', 'Rojo', 'Resistencia extrema', 'Rara vez se alcanza. Si llega, el precio esta\n"estirado". Alta probabilidad de rebote bajista.'],
            ['R2', 'Rojo', 'Resistencia fuerte', 'Excelente zona para tomar ganancias en compras.\nO para buscar ventas si el precio rechaza.'],
            ['R1', 'Rojo', 'Primera resistencia', 'Primer obstaculo para el precio que sube.\nSi lo rompe, busca R2 como siguiente objetivo.'],
            ['Pivot (P)', 'Amarillo', 'Punto de equilibrio', 'El nivel MAS importante. Precio encima = sesgo\nalcista. Debajo = sesgo bajista. Usado para\ndefinir la direccion del dia/sesion.'],
            ['S1', 'Verde', 'Primer soporte', 'Primer "piso". Si el precio lo toca y rebota,\nes una zona de compra. Si lo rompe, busca S2.'],
            ['S2', 'Verde', 'Soporte fuerte', 'Excelente zona para comprar retrocesos.\nO para colocar Take Profit de ventas.'],
            ['S3', 'Verde', 'Soporte extremo', 'Rara vez se alcanza. Si llega, alta probabilidad\nde rebote alcista. Zona de compra agresiva.'],
        ],
        cw=[45, 55, 100, W - 200]
    ))

    s.append(sp(6))
    s.append(Paragraph('Estrategia practica con Pivots', s_h2))
    s.append(bullet('<b>Sesgo alcista</b> (precio arriba del Pivot): Busca COMPRAS en retrocesos hacia S1'))
    s.append(bullet('<b>Sesgo bajista</b> (precio abajo del Pivot): Busca VENTAS en rebotes hacia R1'))
    s.append(bullet('<b>Take Profit compras:</b> Apunta a R1, R2 como objetivos'))
    s.append(bullet('<b>Take Profit ventas:</b> Apunta a S1, S2 como objetivos'))
    s.append(bullet('<b>Stop Loss:</b> Justo al otro lado del siguiente nivel Pivot'))

    s.append(sp(4))
    s.append(example(
        'El precio esta en 1005, el Pivot esta en 1000, S1 en 995 y R1 en 1010. '
        'El precio esta encima del Pivot (sesgo alcista). Si el precio baja y rebota en el Pivot (1000), '
        'es una buena compra con SL en 994 (debajo de S1) y TP en 1010 (R1). Ratio riesgo/beneficio: 1:1.7'))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 10 - SISTEMA DE SENALES
    # ══════════════════════════════════════
    s.append(Paragraph('10. SISTEMA DE SENALES Y CONFLUENCIA', s_h1))
    s.append(hr())

    s.append(Paragraph(
        'Este es el corazon de Trading Analyzer. En lugar de depender de un solo indicador '
        '(que puede equivocarse facilmente), la app combina TODOS los indicadores y genera un '
        'veredicto basado en la <b>confluencia</b>: cuantos indicadores coinciden en la misma direccion.', s_body))

    s.append(Paragraph(
        'Piensa en ello como un jurado: cada indicador es un "juez" que vota COMPRA, VENTA o NEUTRAL. '
        'Cuantos mas jueces voten igual, mas confiable es el veredicto.', s_body))

    s.append(sp(4))
    s.append(Paragraph('Tabla de Pesos', s_h2))
    s.append(tbl(
        ['Indicador', 'Peso Max', 'Que evalua', 'Por que ese peso'],
        [
            ['Cruce EMA 9/21', '3', 'Golden/Death Cross', 'Senal de tendencia muy confiable'],
            ['MACD Cruce', '3', 'Cruce del histograma', 'Cambio de momentum confirmado'],
            ['Divergencia MACD', '2', 'Precio vs MACD divergen', 'Anticipacion de cambio de tendencia'],
            ['RSI', '2', 'Sobrecompra/Sobreventa', 'Extremos de momentum'],
            ['Bollinger Bands', '2', 'Precio en bandas extremas', 'Extremos estadisticos del precio'],
            ['Estocastico', '2', 'Cruce %K/%D en zonas', 'Confirmacion de extremos'],
            ['Tendencia SMA', '2', 'Alineacion medias', 'Direccion de la tendencia macro'],
            ['Williams %R', '1', 'Sobrecompra/Sobreventa', 'Confirmacion adicional'],
            ['ATR', '0', 'Volatilidad (info)', 'No da direccion, solo contexto'],
        ],
        cw=[100, 55, 130, W - 285]
    ))

    s.append(sp(6))
    s.append(Paragraph('Lectura de la Senal Final', s_h2))

    s.append(tbl(
        ['Senal', 'Score', 'Significado', 'Accion'],
        [
            ['COMPRA\nFUERTE', '> +40%', '5+ indicadores alineados\nen COMPRA. Alta confluencia.\nCondiciones ideales.', 'COMPRA con confianza.\nAlta probabilidad de exito.\nUsa tamano normal de posicion.'],
            ['COMPRA', '+15% a\n+40%', 'La mayoria de indicadores\napuntan al alza. Confluencia\nmoderada.', 'Compra con cautela.\nConfirma con patron de vela.\nUsa tamano reducido.'],
            ['NEUTRAL', '-15% a\n+15%', 'Indicadores divididos.\nNo hay consenso.\nMercado indeciso.', 'NO OPERES.\nEspera que se defina\nuna direccion clara.'],
            ['VENTA', '-40% a\n-15%', 'La mayoria de indicadores\napuntan a la baja.\nConfluencia moderada.', 'Vende con cautela.\nConfirma con patron de vela.\nUsa tamano reducido.'],
            ['VENTA\nFUERTE', '< -40%', '5+ indicadores alineados\nen VENTA. Alta confluencia.\nCondiciones ideales.', 'VENTA con confianza.\nAlta probabilidad de exito.\nUsa tamano normal de posicion.'],
        ],
        cw=[60, 55, 150, W - 265]
    ))

    s.append(sp(6))
    s.append(Paragraph('La Barra de Confluencia', s_h2))
    s.append(Paragraph('Visible tanto en el Grafico (parte inferior) como en la pestana Senales:', s_body))
    s.append(bullet('<b>Barra verde larga</b> = Confluencia fuerte alcista. Buena para comprar.'))
    s.append(bullet('<b>Barra roja larga</b> = Confluencia fuerte bajista. Buena para vender.'))
    s.append(bullet('<b>Barra corta / amarilla</b> = Senal debil o neutral. NO operes.'))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 11 - COMO OPERAR
    # ══════════════════════════════════════
    s.append(Paragraph('11. COMO OPERAR PASO A PASO', s_h1))
    s.append(hr())

    s.append(Paragraph('11.1 Checklist antes de cada operacion', s_h2))
    s.append(Paragraph('Antes de poner dinero real en riesgo, verifica TODOS estos puntos:', s_body))

    checklist = [
        ['1', 'Senal', 'La senal general NO es NEUTRAL'],
        ['2', 'Confluencia', 'El score es mayor a +15% (compra) o menor a -15% (venta)'],
        ['3', 'Indicadores', 'Al menos 4-5 indicadores coinciden en la misma direccion'],
        ['4', 'MACD', 'El histograma del MACD apoya la direccion de tu operacion'],
        ['5', 'Tendencia', 'Estas operando A FAVOR de la tendencia (no en contra)'],
        ['6', 'Patron', 'Hay un patron de vela que confirma (o al menos no contradice)'],
        ['7', 'Pivot', 'No estas comprando en una resistencia ni vendiendo en un soporte'],
        ['8', 'Stop Loss', 'Tienes definido EXACTAMENTE donde pondras tu Stop Loss'],
        ['9', 'Take Profit', 'Tu TP es al menos 2x tu SL (ratio minimo 1:2)'],
        ['10', 'Riesgo', 'No arriesgas mas del 1-2% de tu capital en esta operacion'],
    ]
    s.append(tbl(['#', 'Que verificar', 'Condicion'], checklist, cw=[25, 85, W - 110]))

    s.append(sp(4))
    s.append(danger('Si CUALQUIERA de estos puntos no se cumple, NO abras la operacion. La disciplina es lo que separa a los traders rentables de los perdedores.'))

    s.append(sp(8))
    s.append(Paragraph('11.2 Operacion de COMPRA paso a paso', s_h2))

    s.append(Paragraph('<b>Escenario ideal para comprar:</b>', s_body))
    s.append(bullet('Senal general: COMPRA o COMPRA FUERTE'))
    s.append(bullet('RSI en zona baja (< 40, idealmente < 30)'))
    s.append(bullet('EMA 9 por encima de EMA 21 (o cruzando en ese momento)'))
    s.append(bullet('MACD histograma positivo o cruzando a positivo'))
    s.append(bullet('Precio cerca de la banda inferior de Bollinger o de un soporte Pivot'))
    s.append(bullet('Patron de vela alcista (Hammer, Bullish Engulfing)'))

    s.append(sp(4))
    s.append(Paragraph('<b>Ejecucion:</b>', s_body))
    s.append(Paragraph('<b>1. Entrada:</b> Compra al precio actual en tu plataforma Deriv.', s_body))
    s.append(Paragraph('<b>2. Stop Loss:</b> 1.5x - 2x ATR por debajo del precio de entrada. O justo debajo del ultimo soporte Pivot (S1 o S2).', s_body))
    s.append(Paragraph('<b>3. Take Profit:</b> Apunta a la siguiente resistencia Pivot (R1, R2) o a 2x-3x el ATR.', s_body))
    s.append(Paragraph('<b>4. Ratio:</b> Verifica que TP/SL >= 2. Si no, ajusta o no operes.', s_body))

    s.append(sp(4))
    s.append(example(
        'Volatility 75 en 15 minutos. Senal: COMPRA FUERTE (score +52%). RSI: 27 (sobreventa). '
        'MACD acaba de cruzar a positivo. Bullish Engulfing en el grafico. Precio: 5230. '
        'ATR: 15 puntos. Pivot S1: 5210. | Entrada: 5230 | SL: 5205 (debajo de S1, 25 pts) | '
        'TP: 5280 (R1, 50 pts) | Ratio: 1:2. Operacion valida.'))

    s.append(sp(8))
    s.append(Paragraph('11.3 Operacion de VENTA paso a paso', s_h2))

    s.append(Paragraph('<b>Escenario ideal para vender:</b>', s_body))
    s.append(bullet('Senal general: VENTA o VENTA FUERTE'))
    s.append(bullet('RSI en zona alta (> 60, idealmente > 70)'))
    s.append(bullet('EMA 9 por debajo de EMA 21 (o cruzando en ese momento)'))
    s.append(bullet('MACD histograma negativo o cruzando a negativo'))
    s.append(bullet('Precio cerca de la banda superior de Bollinger o de una resistencia Pivot'))
    s.append(bullet('Patron de vela bajista (Shooting Star, Bearish Engulfing)'))

    s.append(sp(4))
    s.append(Paragraph('<b>Ejecucion:</b>', s_body))
    s.append(Paragraph('<b>1. Entrada:</b> Vende al precio actual.', s_body))
    s.append(Paragraph('<b>2. Stop Loss:</b> 1.5x - 2x ATR por encima de la entrada. O justo encima de R1 o R2.', s_body))
    s.append(Paragraph('<b>3. Take Profit:</b> Apunta al siguiente soporte Pivot (S1, S2) o a 2x-3x el ATR hacia abajo.', s_body))

    s.append(sp(8))
    s.append(Paragraph('11.4 Cuando NO operar', s_h2))
    s.append(danger('Situaciones donde la mejor operacion es NO hacer nada:'))
    s.append(sp(3))
    s.append(bullet('La senal es <b>NEUTRAL</b> (score entre -15% y +15%)'))
    s.append(bullet('Los indicadores estan divididos (algunos COMPRA, otros VENTA)'))
    s.append(bullet('Bollinger muestra un Squeeze (espera la explosion)'))
    s.append(bullet('El ATR es extremadamente alto (mercado caotico)'))
    s.append(bullet('Acabas de perder 2-3 operaciones seguidas (emociones alteradas)'))
    s.append(bullet('No encuentras un lugar logico para el Stop Loss'))
    s.append(bullet('El ratio riesgo/beneficio es menor a 1:1.5'))
    s.append(bullet('Estas operando por aburrimiento, venganza o FOMO'))

    s.append(sp(4))
    s.append(tip(
        'Los traders profesionales pasan mas tiempo ESPERANDO que operando. '
        'Un sniper no dispara a todo lo que ve; espera el tiro perfecto. '
        'Tu rentabilidad viene de la calidad de tus operaciones, no de la cantidad.'))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 12 - GESTION DE RIESGO
    # ══════════════════════════════════════
    s.append(Paragraph('12. GESTION DE RIESGO: LA CLAVE DEL EXITO', s_h1))
    s.append(hr())

    s.append(danger(
        'La gestion de riesgo es MAS IMPORTANTE que cualquier indicador, patron o senal. '
        'Puedes tener la mejor estrategia del mundo, pero sin gestion de riesgo perdereras '
        'todo tu dinero. Esta seccion puede ser la diferencia entre ser rentable o quebrar.'))

    s.append(sp(6))
    s.append(Paragraph('Las 7 Reglas de Oro del Riesgo', s_h2))

    s.append(tbl(
        ['#', 'Regla', 'Descripcion detallada'],
        [
            ['1', 'Regla del 1-2%', 'NUNCA arriesgues mas del 1-2% de tu cuenta en\nuna operacion. Si tu cuenta es $1000, maximo pierdes\n$10-$20 por trade. Asi, necesitarias 50 perdidas\nseguidas para perder todo. Eso no va a pasar.'],
            ['2', 'Siempre Stop Loss', 'JAMAS abras una operacion sin SL. Sin excepcion.\n"Ya va a regresar" es la frase mas cara del trading.\nEl SL es tu cinturon de seguridad.'],
            ['3', 'Ratio R/B minimo 1:2', 'Si arriesgas $10 (SL), tu objetivo debe ser al menos\n$20 (TP). Asi, aunque pierdas el 50% de tus trades,\nsigues siendo rentable.'],
            ['4', 'No promedies perdidas', 'Si una operacion va en tu contra, NO agregues mas\ndinero. Eso es como echar gasolina al fuego.\nAcepta la perdida y pasa a la siguiente.'],
            ['5', 'Max 2-3 operaciones', 'No abras mas de 2-3 posiciones a la vez.\nMas operaciones = riesgo incontrolable.\nCalidad sobre cantidad.'],
            ['6', 'Limite diario de\nperdida', 'Si pierdes el 5% de tu cuenta en un dia, PARA.\nApaga la computadora. Manana es otro dia.\nOperar enojado o frustrado = perder mas.'],
            ['7', 'Lleva un diario', 'Registra CADA operacion: entrada, salida, razon,\nresultado, emociones. Revisa semanalmente.\nAprender de tus errores te hace rentable.'],
        ],
        cw=[20, 105, W - 125]
    ))

    s.append(sp(6))
    s.append(Paragraph('Calculando el tamano correcto de posicion', s_h2))
    s.append(Paragraph('<b>Formula:</b>', s_body))
    s.append(Paragraph('<b>Tamano = (Capital x % Riesgo) / Distancia al Stop Loss</b>', s_code))

    s.append(sp(4))
    s.append(Paragraph('<b>Ejemplo paso a paso:</b>', s_body))
    s.append(bullet('Tu cuenta tiene: <b>$500</b>'))
    s.append(bullet('Riesgo maximo por operacion: <b>2% = $10</b>'))
    s.append(bullet('ATR actual: <b>8 puntos</b>'))
    s.append(bullet('Stop Loss: <b>1.5 x ATR = 12 puntos</b>'))
    s.append(bullet('Tamano de posicion: <b>$10 / 12 = $0.83 por punto</b>'))
    s.append(bullet('Si pierdes, pierdes maximo $10 (2%). Si ganas 2x (24 pts), ganas $20 (4%).'))

    s.append(sp(4))
    s.append(tip('Siempre calcula el tamano de posicion ANTES de abrir la operacion. Nunca al reves. Primero defines cuanto puedes perder, luego calculas cuanto puedes invertir.'))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 13 - PSICOLOGIA
    # ══════════════════════════════════════
    s.append(Paragraph('13. PSICOLOGIA DEL TRADING', s_h1))
    s.append(hr())

    s.append(Paragraph(
        'El 80% del exito en trading es psicologia, solo el 20% es estrategia. Puedes tener las '
        'mejores herramientas del mundo (como Trading Analyzer), pero si no controlas tus emociones, '
        'perdereras dinero. Estos son los enemigos internos que debes conocer y dominar:', s_body))

    enemies = [
        ['MIEDO', 'No entrar cuando hay buena senal.\nCerrar operaciones ganadoras\ndemasiado pronto.',
         'Confia en tu analisis. Si el checklist se cumple,\nentra. Define SL y TP antes de operar y\nNO los muevas una vez puestos.'],
        ['CODICIA', 'Operar con tamano excesivo.\nNo tomar ganancias cuando\nllegas al objetivo.\nMover el TP "un poquito mas".',
         'Respeta tu plan. Cuando llegues al TP,\ncierra. Es mejor ganar poco que perder todo.\nUn pajaro en mano vale mas que cien volando.'],
        ['VENGANZA', 'Despues de perder, operar\ninmediatamente para "recuperar".\nAumentar el tamano de posicion\npara compensar perdidas.',
         'PARA despues de 2-3 perdidas.\nLa venganza contra el mercado SIEMPRE pierde.\nEl mercado no te debe nada.\nManana hay mas oportunidades.'],
        ['FOMO\n(miedo a\nperderse\nalgo)', 'Entrar tarde porque "ya se\nmovio mucho". Operar sin\nsenal porque otros estan\nganando.',
         'Si perdiste la entrada, dejala ir.\nSiempre habra otra oportunidad.\nEntrar tarde = peor ratio R/B.\nEl mercado estara ahi manana.'],
        ['ESPERANZA', 'Mover el SL cuando la operacion\nva en contra. "Ya va a\nregresar". Esperar y esperar\nmientras la perdida crece.',
         'El SL es SAGRADO. Nunca lo muevas\nen contra de tu operacion. Si llega\nal SL, la analisis estaba mal.\nAceptalo y sigue adelante.'],
        ['SOBRE-\nCONFIANZA', 'Despues de varias ganancias,\npensar que "ya entiendes el\nmercado". Aumentar tamano\ndrasticamente.',
         'Las rachas ganadoras terminan.\nManten SIEMPRE el mismo tamano de\nposicion segun la regla del 1-2%.\nLa humildad te mantiene vivo.'],
    ]

    s.append(tbl(
        ['Enemigo', 'Como se manifiesta', 'Como combatirlo'],
        enemies,
        cw=[72, 165, W - 237]
    ))

    s.append(sp(6))
    s.append(Paragraph('Habitos de un trader profesional', s_h2))
    s.append(bullet('Opera SOLO cuando hay senales claras (calidad sobre cantidad)'))
    s.append(bullet('Sigue su plan de trading al pie de la letra'))
    s.append(bullet('Acepta las perdidas como parte del negocio'))
    s.append(bullet('No se afecta emocionalmente por una operacion individual'))
    s.append(bullet('Lleva registro de todas sus operaciones'))
    s.append(bullet('Revisa y mejora su estrategia cada semana'))
    s.append(bullet('Descansa y tiene vida fuera del trading'))
    s.append(bullet('Nunca deja de aprender'))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 14 - ERRORES FATALES
    # ══════════════════════════════════════
    s.append(Paragraph('14. ERRORES FATALES QUE DEBES EVITAR', s_h1))
    s.append(hr())

    s.append(tbl(
        ['#', 'Error Fatal', 'Por que es peligroso', 'Solucion'],
        [
            ['1', 'Operar sin\nStop Loss', 'Una sola operacion puede\ndestruir toda tu cuenta.', 'SIEMPRE pon SL antes de entrar.\nSin excepcion. Es innegociable.'],
            ['2', 'Operar contra\nla tendencia', 'Es como nadar contra\nla corriente.', 'Si la senal dice COMPRA, no vendas.\nSigue la direccion de la confluencia.'],
            ['3', 'Overtrading\n(operar de\nmas)', 'Mas operaciones = mas comisiones\n+ mas errores + mas estres.', 'Maximo 3-5 operaciones por dia.\nCalidad sobre cantidad.'],
            ['4', 'Arriesgar\ndemasiado', 'Basta una mala racha para\nquebrar la cuenta.', 'Regla del 1-2%. Siempre.\nCalcula el tamano de posicion.'],
            ['5', 'Depender de\nun solo\nindicador', 'Ningun indicador acierta\nel 100% de las veces.', 'Usa la CONFLUENCIA de la app.\nMinimo 4-5 indicadores alineados.'],
            ['6', 'Mover el SL\nen contra', 'Conviertes una perdida\npequena en una catastrofe.', 'El SL es SAGRADO. Si lo toca,\naceptas y sigues.'],
            ['7', 'No tener\nplan', 'Sin plan operas por emociones.\nEso = perder.', 'Define antes: senal, entrada, SL,\nTP, tamano. Escribe tu plan.'],
            ['8', 'Operar con\ndinero que\nnecesitas', 'La presion emocional te hace\ntomar malas decisiones.', 'Solo opera con dinero que puedes\nperder al 100% sin afectar tu vida.'],
            ['9', 'Cambiar de\nestrategia\nconstantemente', 'Nunca perfeccionas nada.\nSiempre buscando el "santo grial".', 'Elige UNA estrategia. Practicala\n100 veces antes de cambiar.'],
            ['10', 'Operar\nnoticias sin\nexperiencia', 'Los indicadores tecnicos no\nfuncionan durante noticias.', 'Evita operar durante eventos\neconomicos importantes.\nLos sinteticos no tienen noticias.'],
        ],
        cw=[20, 80, 145, W - 245]
    ))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 15 - PLAN 30 DIAS
    # ══════════════════════════════════════
    s.append(Paragraph('15. PLAN DE APRENDIZAJE: TU RUTA DE 30 DIAS', s_h1))
    s.append(hr())

    s.append(Paragraph(
        'Si estas empezando desde cero, sigue este plan de 30 dias. No te apures. '
        'La paciencia ahora te ahorrara mucho dinero despues.', s_body))

    s.append(tbl(
        ['Semana', 'Objetivo', 'Actividades'],
        [
            ['Semana 1\n(Dias 1-7)', 'Aprender\na leer', 'Lee este manual completo. Abre Trading Analyzer\ncon datos demo. Identifica visualmente las velas\nalcistas y bajistas. Activa cada overlay uno por\nuno y observa como se comporta. No operes.'],
            ['Semana 2\n(Dias 8-14)', 'Entender\nindicadores', 'Conecta a Deriv con Volatility 10 en 1H.\nObserva como cambian los indicadores.\nPractica leyendo la pestana de Senales.\nIdentifica cuando la senal es COMPRA/VENTA.\nAnota en papel 10 "operaciones imaginarias".'],
            ['Semana 3\n(Dias 15-21)', 'Practicar\nsin dinero', 'Haz 20 operaciones en CUENTA DEMO en Deriv.\nSigue el checklist de la seccion 11.1 al pie\nde la letra. Registra cada operacion en un diario:\nentrada, SL, TP, resultado, que salio bien/mal.'],
            ['Semana 4\n(Dias 22-30)', 'Evaluar y\ndecidir', 'Revisa tu diario. Calcula: Tasa de acierto,\nRatio R/B promedio, Ganancias vs Perdidas.\nSi fuiste rentable en demo, CONSIDERA empezar\ncon una cuenta real MUY PEQUENA ($10-$50).\nSi no fuiste rentable, repite la semana 3.'],
        ],
        cw=[70, 65, W - 135]
    ))

    s.append(sp(8))
    s.append(warn(
        'NUNCA pases a dinero real antes de ser consistentemente rentable en demo durante al menos '
        '2-3 semanas. La cuenta demo es gratuita e ilimitada. No hay prisa. El mercado estara ahi manana.'))

    s.append(sp(6))
    s.append(Paragraph('Criterios para pasar a cuenta real', s_h2))
    s.append(bullet('Tasa de acierto en demo > 50% durante 2+ semanas'))
    s.append(bullet('Ratio riesgo/beneficio promedio > 1:1.5'))
    s.append(bullet('Seguiste el checklist en el 90%+ de tus operaciones'))
    s.append(bullet('No tuviste episodios de venganza o FOMO'))
    s.append(bullet('Respetaste el SL en TODAS las operaciones'))

    s.append(PageBreak())

    # ══════════════════════════════════════
    # CAP 16 - GLOSARIO
    # ══════════════════════════════════════
    s.append(Paragraph('16. GLOSARIO DE TERMINOS', s_h1))
    s.append(hr())

    glossary = [
        ['ATR', 'Average True Range. Mide la volatilidad promedio del precio.'],
        ['Banda Bollinger', 'Canal estadistico alrededor del precio (2 desv. estandar).'],
        ['Candlestick', 'Vela japonesa. Representa precio en un periodo de tiempo.'],
        ['CFD', 'Contrato por Diferencia. Especulas sobre el movimiento sin comprar el activo.'],
        ['Confluencia', 'Cuando multiples indicadores coinciden en la misma senal.'],
        ['Death Cross', 'Cuando una media rapida cruza debajo de una lenta. Senal bajista.'],
        ['Divergencia', 'Precio y un indicador se mueven en direcciones opuestas.'],
        ['EMA', 'Media Movil Exponencial. Da mas peso a precios recientes.'],
        ['Engulfing', 'Patron de vela donde una vela "envuelve" completamente a la anterior.'],
        ['FOMO', 'Fear Of Missing Out. Miedo a perderse una oportunidad.'],
        ['Golden Cross', 'Cuando una media rapida cruza encima de una lenta. Senal alcista.'],
        ['Indice Sintetico', 'Instrumento de Deriv creado por algoritmo. Disponible 24/7.'],
        ['Lote', 'Unidad de tamano de una operacion.'],
        ['MACD', 'Moving Average Convergence Divergence. Indicador de tendencia y momentum.'],
        ['Momentum', 'Velocidad y fuerza del movimiento del precio.'],
        ['Pip', 'Minimo movimiento de precio en Forex (0.0001 en la mayoria de pares).'],
        ['Pivot Point', 'Nivel de precio calculado como soporte/resistencia.'],
        ['Resistencia', 'Nivel donde el precio tiende a dejar de subir y rebotar a la baja.'],
        ['RSI', 'Relative Strength Index. Mide sobrecompra/sobreventa.'],
        ['Scalping', 'Estilo de trading con operaciones de segundos a minutos.'],
        ['SMA', 'Media Movil Simple. Promedio de los ultimos N precios.'],
        ['Soporte', 'Nivel donde el precio tiende a dejar de bajar y rebotar al alza.'],
        ['Spread', 'Diferencia entre precio de compra y venta. Costo de operar.'],
        ['Squeeze', 'Compresion de Bandas de Bollinger. Anticipa movimiento explosivo.'],
        ['Stop Loss (SL)', 'Orden que cierra automaticamente una operacion perdedora.'],
        ['Swing Trading', 'Estilo de trading con operaciones de dias a semanas.'],
        ['Take Profit (TP)', 'Orden que cierra automaticamente una operacion ganadora.'],
        ['Tendencia', 'Direccion general del precio: alcista, bajista o lateral.'],
        ['Timeframe', 'Temporalidad. El periodo que representa cada vela (1m, 1H, 1D, etc.).'],
        ['VWAP', 'Volume Weighted Average Price. Precio promedio ponderado por volumen.'],
        ['WebSocket', 'Tecnologia de conexion en tiempo real usada para recibir datos de Deriv.'],
        ['Williams %R', 'Indicador de momentum similar al Estocastico.'],
    ]

    s.append(tbl(['Termino', 'Definicion'], glossary, cw=[95, W - 95]))

    s.append(PageBreak())

    # ── DISCLAIMER FINAL ──
    s.append(Spacer(1, 40))
    s.append(Paragraph('AVISO LEGAL', s_h1))
    s.append(hr())
    s.append(sp(8))
    s.append(danger(
        '<b>DISCLAIMER IMPORTANTE</b><br/><br/>'
        'Trading Analyzer es una herramienta de analisis tecnico creada exclusivamente para fines '
        'EDUCATIVOS e INFORMATIVOS. Las senales, indicadores y recomendaciones mostradas se basan '
        'en calculos matematicos sobre datos historicos y en tiempo real, y NO constituyen consejo '
        'financiero, asesoria de inversion, ni recomendacion de compra o venta de ningun instrumento '
        'financiero.<br/><br/>'
        'El trading de CFDs, Forex e indices sinteticos conlleva un ALTO RIESGO de perdida de capital. '
        'Estadisticamente, entre el 70-85% de las cuentas minoristas pierden dinero al operar CFDs. '
        'Puedes perder TODO el dinero invertido.<br/><br/>'
        'NUNCA inviertas dinero que no puedas permitirte perder al 100%. Los resultados pasados '
        'NO garantizan resultados futuros. Ninguna herramienta, indicador o estrategia puede '
        'predecir el mercado con certeza.<br/><br/>'
        'Se recomienda encarecidamente practicar en una cuenta DEMO antes de usar dinero real, '
        'y consultar con un asesor financiero profesional antes de tomar decisiones de inversion.'))

    s.append(sp(20))
    s.append(Paragraph(
        'Manual creado para Trading Analyzer v1.0 - Abril 2026',
        ParagraphStyle('footer', parent=s_body, alignment=TA_CENTER, textColor=C_MUTED)))

    # BUILD
    doc.build(s, onFirstPage=cover_bg, onLaterPages=header_footer)
    print('Manual generado: Manual_Trading_Analyzer.pdf')


if __name__ == '__main__':
    build()
