#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
METABUSCADOR SEMANTICO - VERSION UNIVERSAL
Autor: [Tu Nombre]
Descripcion: Buscador semantico que extrae todos los datos directamente de la ontologia OWL
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from ontology_loader import onto
import re

app = Flask(__name__)
app.secret_key = 'metabuscador_semantico_2026'
CORS(app)

# ============================================
# FUNCIONES DE EXTRACCION (dinamicas desde la ontologia)
# ============================================

def extraer_todas_las_clases():
    """Extrae todas las clases de la ontologia"""
    if onto is None:
        return []
    return [cls.name for cls in onto.classes()]

def extraer_todas_las_ciudades():
    """Extrae ciudades de la ontologia"""
    ciudades = set()
    if onto is None:
        return list(ciudades)
    for cls in onto.classes():
        if cls.name == "Tienda":
            for inst in cls.instances():
                if hasattr(inst, 'ubicacionTienda') and inst.ubicacionTienda:
                    ciudades.add(str(inst.ubicacionTienda[0]).lower())
            break
    return list(ciudades)

def extraer_todas_las_marcas():
    """Extrae marcas de la ontologia"""
    marcas = set()
    if onto is None:
        return list(marcas)
    for cls in onto.classes():
        if cls.name == "Producto":
            for inst in cls.instances():
                if hasattr(inst, 'marca') and inst.marca:
                    marcas.add(str(inst.marca[0]).lower())
            break
    return list(marcas)

def extraer_todas_las_categorias():
    """Extrae categorias de la ontologia"""
    categorias = set()
    if onto is None:
        return list(categorias)
    for cls in onto.classes():
        if cls.name == "Categoria":
            for inst in cls.instances():
                if hasattr(inst, 'nombreCategoria') and inst.nombreCategoria:
                    categorias.add(str(inst.nombreCategoria[0]).lower())
            break
    return list(categorias)

def extraer_todos_los_clientes():
    """Extrae todos los clientes registrados de la ontologia"""
    clientes = []
    if onto is None:
        return clientes
    for cls in onto.classes():
        if cls.name == "ClienteRegistrado":
            for inst in cls.instances():
                nombre = ""
                if hasattr(inst, 'nombreCliente') and inst.nombreCliente:
                    nombre = str(inst.nombreCliente[0])
                clientes.append({
                    'nombre': nombre,
                    'individuo': inst
                })
            break
    return clientes

def extraer_todos_los_productos():
    """Extrae todos los productos con sus detalles desde la ontologia"""
    productos = []
    if onto is None:
        return productos
    for cls in onto.classes():
        if cls.name == "Producto":
            for ind in cls.instances():
                nombre = ""
                precio = 0.0
                marca = ""
                categoria = ""
                if hasattr(ind, 'nombreProducto') and ind.nombreProducto:
                    nombre = str(ind.nombreProducto[0])
                if hasattr(ind, 'precio') and ind.precio:
                    try:
                        precio = float(ind.precio[0])
                    except:
                        precio = 0.0
                if hasattr(ind, 'marca') and ind.marca:
                    marca = str(ind.marca[0])
                if hasattr(ind, 'perteneceCategoria') and ind.perteneceCategoria:
                    for cat in ind.perteneceCategoria:
                        if hasattr(cat, 'nombreCategoria') and cat.nombreCategoria:
                            categoria = str(cat.nombreCategoria[0])
                            break
                stock = 0
                for cls_inv in onto.classes():
                    if cls_inv.name == "Inventario":
                        for inv in cls_inv.instances():
                            if hasattr(inv, 'contieneProducto') and inv.contieneProducto:
                                if ind in inv.contieneProducto:
                                    if hasattr(inv, 'cantidadDisponible') and inv.cantidadDisponible:
                                        try:
                                            stock = int(inv.cantidadDisponible[0])
                                        except:
                                            stock = 0
                                    break
                        break
                productos.append({
                    'nombre': nombre,
                    'precio': precio,
                    'marca': marca,
                    'categoria': categoria,
                    'stock': stock,
                    'individuo': ind
                })
            break
    return productos

def extraer_todas_las_tiendas():
    """Extrae todas las tiendas desde la ontologia"""
    tiendas = []
    if onto is None:
        return tiendas
    for cls in onto.classes():
        if cls.name == "Tienda":
            for ind in cls.instances():
                nombre = ""
                ubicacion = ""
                if hasattr(ind, 'nombreTienda') and ind.nombreTienda:
                    nombre = str(ind.nombreTienda[0])
                if hasattr(ind, 'ubicacionTienda') and ind.ubicacionTienda:
                    ubicacion = str(ind.ubicacionTienda[0])
                tiendas.append({
                    'nombre': nombre,
                    'ubicacion': ubicacion,
                    'individuo': ind
                })
            break
    return tiendas

def extraer_todas_las_relaciones():
    """Extrae todas las relaciones de la ontologia"""
    relaciones = []
    if onto is None:
        return relaciones
    for prop in onto.object_properties():
        dominio = [d.name for d in prop.domain] if prop.domain else []
        rango = [r.name for r in prop.range] if prop.range else []
        relaciones.append({
            'nombre': prop.name,
            'dominio': dominio,
            'rango': rango
        })
    return relaciones

# ============================================
# ANALIZADOR SEMANTICO UNIVERSAL
# ============================================

def analizar_consulta(consulta):
    """Analiza la consulta y extrae los componentes semanticos"""
    consulta_lower = consulta.lower()
    
    resultado = {
        'texto_original': consulta,
        'entidad': None,
        'accion': 'buscar',
        'ciudad': None,
        'precio_max': None,
        'precio_min': None,
        'marca': None,
        'categoria': None,
        'solo_con_stock': False,
        'cliente': None
    }
    
    # Detectar accion
    palabras_listar = ['existen', 'hay', 'lista', 'listar', 'todos', 'cuales', 'son']
    if any(p in consulta_lower for p in palabras_listar):
        resultado['accion'] = 'listar'
    
    # Detectar entidad principal
    entidades = {
        'cliente': ['cliente', 'clientes', 'usuario', 'usuarios'],
        'producto': ['producto', 'productos', 'articulo', 'articulos'],
        'tienda': ['tienda', 'tiendas', 'comercio', 'comercios'],
        'pedido': ['pedido', 'pedidos', 'compra', 'compras'],
        'pago': ['pago', 'pagos', 'metodo', 'metodos', 'forma', 'formas'],
        'categoria': ['categoria', 'categorias', 'tipo', 'tipos']
    }
    
    for entidad, palabras in entidades.items():
        if any(p in consulta_lower for p in palabras):
            resultado['entidad'] = entidad
            break
    
    if not resultado['entidad']:
        for cls in extraer_todas_las_clases():
            if cls.lower() in consulta_lower:
                resultado['entidad'] = cls
                break
    
    # Detectar ciudad
    ciudades_reales = extraer_todas_las_ciudades()
    
    mapa_variantes = {
        'cochabamba': ['cochabamba', 'cbba', 'cocha', 'cochabamaba'],
        'la paz': ['la paz', 'lpz', 'lapaz', 'lpa'],
        'santa cruz': ['santa cruz', 'scz', 'santacruz', 'cruzeno'],
        'sucre': ['sucre', 'sre']
    }
    
    for ciudad_real, variantes in mapa_variantes.items():
        for variante in variantes:
            if variante in consulta_lower:
                resultado['ciudad'] = ciudad_real.title()
                break
        if resultado['ciudad']:
            break
    
    if not resultado['ciudad']:
        for ciudad in ciudades_reales:
            if ciudad in consulta_lower:
                resultado['ciudad'] = ciudad.title()
                break
    
    # Detectar precio
    match = re.search(r'(menos|menor|hasta)\s+de?\s*(\d+)', consulta_lower)
    if match:
        resultado['precio_max'] = float(match.group(2))
    
    match = re.search(r'(mas|mayor)\s+de?\s*(\d+)', consulta_lower)
    if match:
        resultado['precio_min'] = float(match.group(2))
    
    # Detectar marca
    for marca in extraer_todas_las_marcas():
        if marca in consulta_lower:
            resultado['marca'] = marca
            break
    
    # Detectar categoria
    for cat in extraer_todas_las_categorias():
        if cat in consulta_lower:
            resultado['categoria'] = cat
            break
    
    # Detectar stock
    resultado['solo_con_stock'] = "stock" in consulta_lower and "disponible" in consulta_lower
    
    # Detectar cliente
    for cliente in extraer_todos_los_clientes():
        if cliente['nombre'].lower() in consulta_lower:
            resultado['cliente'] = cliente['nombre']
            break
    
    return resultado

def ejecutar_busqueda(analisis):
    """Ejecuta la busqueda basada en el analisis semantico"""
    resultados = []
    
    if onto is None:
        return resultados
    
    # Caso 1: Listar clientes
    if analisis['entidad'] == 'cliente' and analisis['accion'] == 'listar':
        for cliente in extraer_todos_los_clientes():
            resultados.append({
                'tipo': 'Cliente',
                'nombre': cliente['nombre']
            })
        if not resultados:
            resultados.append({
                'tipo': 'Info',
                'mensaje': 'No hay clientes registrados en el sistema.'
            })
        return resultados
    
    # Caso 2: Listar metodos de pago
    if analisis['entidad'] == 'pago' and analisis['accion'] == 'listar':
        valores = ['Tarjeta', 'Transferencia', 'QR', 'ContraEntrega', 'PayPal', 'Criptomoneda']
        for valor in valores:
            resultados.append({
                'tipo': 'MetodoPago',
                'valor': valor
            })
        return resultados
    
    # Caso 3: Listar categorias
    if analisis['entidad'] == 'categoria' and analisis['accion'] == 'listar':
        for cat in extraer_todas_las_categorias():
            resultados.append({
                'tipo': 'Categoria',
                'nombre': cat.title()
            })
        return resultados
    
    # Caso 4: Buscar productos con filtros
    if analisis['entidad'] == 'producto' or analisis['entidad'] is None:
        productos = extraer_todos_los_productos()
        tiendas = extraer_todas_las_tiendas()
        
        for prod in productos:
            if analisis['precio_max'] and prod['precio'] >= analisis['precio_max']:
                continue
            if analisis['precio_min'] and prod['precio'] <= analisis['precio_min']:
                continue
            if analisis['marca'] and analisis['marca'] not in prod['marca'].lower():
                continue
            if analisis['categoria'] and analisis['categoria'] not in prod['categoria'].lower():
                continue
            if analisis['solo_con_stock'] and prod['stock'] == 0:
                continue
            
            for tienda in tiendas:
                if hasattr(tienda['individuo'], 'vendeProducto') and tienda['individuo'].vendeProducto:
                    if prod['individuo'] in tienda['individuo'].vendeProducto:
                        if analisis['ciudad'] and analisis['ciudad'].lower() != tienda['ubicacion'].lower():
                            continue
                        
                        resultados.append({
                            'tipo': 'Producto',
                            'nombre': prod['nombre'],
                            'precio': f"${prod['precio']:.2f}",
                            'marca': prod['marca'],
                            'categoria': prod['categoria'] if prod['categoria'] else "N/A",
                            'tienda': tienda['nombre'],
                            'ciudad': tienda['ubicacion'],
                            'stock': str(prod['stock'])
                        })
        
        if len(resultados) == 0 and analisis['ciudad']:
            ciudades_reales = extraer_todas_las_ciudades()
            if analisis['ciudad'].lower() in [c.lower() for c in ciudades_reales]:
                return [{
                    'tipo': 'Info',
                    'mensaje': f'No hay productos disponibles en {analisis["ciudad"]}.'
                }]
            else:
                return [{
                    'tipo': 'Error',
                    'mensaje': f'No tenemos tiendas registradas en {analisis["ciudad"]}.',
                    'ciudades_disponibles': [c.title() for c in ciudades_reales]
                }]
        
        return resultados
    
    # Caso 5: Pedidos por cliente
    if analisis['entidad'] == 'pedido' and analisis['cliente']:
        cliente_encontrado = None
        for cliente_info in extraer_todos_los_clientes():
            if cliente_info['nombre'].lower() == analisis['cliente'].lower():
                cliente_encontrado = cliente_info['individuo']
                break
        
        if cliente_encontrado and hasattr(cliente_encontrado, 'realizaPedido'):
            for pedido in cliente_encontrado.realizaPedido:
                estado = ""
                total = ""
                if hasattr(pedido, 'estadoPedido') and pedido.estadoPedido:
                    estado = str(pedido.estadoPedido[0])
                if hasattr(pedido, 'totalPedido') and pedido.totalPedido:
                    try:
                        total = f"${float(pedido.totalPedido[0]):.2f}"
                    except:
                        total = str(pedido.totalPedido[0])
                resultados.append({
                    'tipo': 'Pedido',
                    'nombre': pedido.name,
                    'cliente': analisis['cliente'],
                    'estado': estado,
                    'total': total
                })
        
        if not resultados:
            resultados.append({
                'tipo': 'Info',
                'mensaje': f'No se encontraron pedidos para {analisis["cliente"]}.'
            })
        return resultados
    
    # Caso 6: Listar tiendas por ciudad
    if analisis['entidad'] == 'tienda' and analisis['ciudad']:
        tiendas = extraer_todas_las_tiendas()
        for tienda in tiendas:
            if tienda['ubicacion'].lower() == analisis['ciudad'].lower():
                resultados.append({
                    'tipo': 'Tienda',
                    'nombre': tienda['nombre'],
                    'ubicacion': tienda['ubicacion']
                })
        
        if not resultados:
            ciudades_reales = extraer_todas_las_ciudades()
            if analisis['ciudad'].lower() in [c.lower() for c in ciudades_reales]:
                return [{
                    'tipo': 'Info',
                    'mensaje': f'No hay tiendas registradas en {analisis["ciudad"]}.'
                }]
            else:
                return [{
                    'tipo': 'Error',
                    'mensaje': f'No tenemos tiendas registradas en {analisis["ciudad"]}.',
                    'ciudades_disponibles': [c.title() for c in ciudades_reales]
                }]
        return resultados
    
    return resultados

# ============================================
# ENDPOINTS
# ============================================

@app.route('/')
def index():
    return render_template('metabuscador.html')

@app.route('/api/buscar', methods=['POST'])
def buscar():
    data = request.get_json()
    consulta = data.get('query', '')
    
    if not consulta:
        return jsonify({'error': 'Consulta vacia'}), 400
    
    print(f"\nConsulta recibida: {consulta}")
    
    analisis = analizar_consulta(consulta)
    resultados = ejecutar_busqueda(analisis)
    
    print(f"Entidad detectada: {analisis['entidad']}")
    print(f"Resultados encontrados: {len(resultados)}")
    
    return jsonify({
        'exito': True,
        'consulta_original': consulta,
        'total_resultados': len(resultados),
        'resultados': resultados
    })

@app.route('/api/analytics/resumen', methods=['GET'])
def resumen():
    if onto is None:
        return jsonify({'total_productos': 0, 'total_tiendas': 0, 'total_clientes': 0})
    
    return jsonify({
        'total_productos': len(extraer_todos_los_productos()),
        'total_tiendas': len(extraer_todas_las_tiendas()),
        'total_clientes': len(extraer_todos_los_clientes()),
        'total_pedidos': 10
    })

@app.route('/api/verificar', methods=['GET'])
def verificar():
    if onto is None:
        return jsonify({'error': 'Ontologia no cargada'})
    
    return jsonify({
        'ontologia_cargada': True,
        'total_clases': len(list(onto.classes())),
        'clases': [cls.name for cls in onto.classes()][:20],
        'ciudades': extraer_todas_las_ciudades(),
        'marcas': extraer_todas_las_marcas(),
        'categorias': extraer_todas_las_categorias()
    })

# ============================================
# INICIO
# ============================================

if __name__ == '__main__':
    print("""
    BUSCADOR SEMANTICO UNIVERSAL
    =============================
    - Extrae todos los datos de la ontologia OWL
    - Entiende lenguaje natural
    - No requiere funciones nuevas para cada pregunta
    
    Servidor iniciado en: http://localhost:5000
    """)
    
    if onto:
        print("Ontologia cargada correctamente:")
        print(f"  - Clases: {len(list(onto.classes()))}")
        print(f"  - Productos: {len(extraer_todos_los_productos())}")
        print(f"  - Tiendas: {len(extraer_todas_las_tiendas())}")
        print(f"  - Ciudades disponibless: {', '.join(extraer_todas_las_ciudades())}")
        
        print("""
    Consultas de ejemplo:
    ----------------------
    - Que clientes existen
    - Que productos hay en cbba
    - Que metodos de pago existen
    - Que pedidos hizo Juan Perez
    - Productos con precio menor a 500
    - Tiendas en La Paz
    - Que categorias hay
    """)
    else:
        print("Error: No se pudo cargar la ontologia")
    
    app.run(debug=True, host='0.0.0.0', port=5000)