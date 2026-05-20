#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
METABUSCADOR SEMÁNTICO - SERVIDOR FLASK
Buscador genérico: busca clases, propiedades, instancias y relaciones
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from ontology_loader import onto
from queries import buscar_en_toda_ontologia, buscar_productos, obtener_todos_productos
from reasoning import obtener_clientes_premium, obtener_ofertas_activas, obtener_resumen_estadisticas

app = Flask(__name__)
app.secret_key = 'metabuscador_semantico_2026'
CORS(app)

# ============================================
# ENDPOINTS DE LA API
# ============================================

@app.route('/')
def index():
    """Página principal"""
    return render_template('metabuscador.html')


@app.route('/api/buscar', methods=['POST'])
def buscar():
    """Endpoint para realizar búsquedas - Busca en TODA la ontología"""
    data = request.get_json()
    consulta = data.get('query', '')
    
    print(f"📝 Consulta: {consulta}")
    
    if not consulta:
        return jsonify({'error': 'Consulta vacía'}), 400
    
    consulta_lower = consulta.lower()
    resultados = []
    
    # ============================================
    # DETECTAR SI ES BÚSQUEDA DE PRODUCTOS
    # ============================================
    
    # Palabras clave que indican búsqueda de productos
    palabras_producto = ["producto", "iphone", "samsung", "dell", "logitech", "lg", 
                         "canon", "nike", "sony", "tenis", "libro", "mouse", "monitor"]
    
    es_busqueda_producto = any(p in consulta_lower for p in palabras_producto)
    
    if es_busqueda_producto or "precio" in consulta_lower or "stock" in consulta_lower:
        print("🔍 Búsqueda específica de productos")
        resultados = buscar_productos(consulta)
    else:
        # Búsqueda genérica en toda la ontología
        print("🔍 Búsqueda genérica en toda la ontología")
        busqueda = buscar_en_toda_ontologia(consulta)
        
        # Combinar todos los resultados
        for item in busqueda['clases']:
            resultados.append(item)
        for item in busqueda['propiedades']:
            resultados.append(item)
        for item in busqueda['instancias']:
            # Limitar propiedades mostradas para no saturar
            item['propiedades_resumidas'] = item.pop('propiedades', {})
            resultados.append(item)
        for item in busqueda['relaciones']:
            resultados.append(item)
    
    print(f"✅ {len(resultados)} resultados encontrados")
    
    return jsonify({
        'exito': True,
        'consulta_original': consulta,
        'total_resultados': len(resultados),
        'resultados': resultados
    })


@app.route('/api/analytics/resumen', methods=['GET'])
def resumen():
    """Endpoint para estadísticas generales"""
    if onto is None:
        return jsonify({'total_clases': 0, 'total_instancias': 0})
    
    clases = len(list(onto.classes()))
    instancias = len(list(onto.individuals()))
    
    return jsonify({
        'total_clases': str(clases),
        'total_instancias': str(instancias),
        'total_productos': str(len(obtener_todos_productos())),
        'mensaje': f'La ontología contiene {clases} clases y {instancias} instancias'
    })


@app.route('/api/razonamiento', methods=['GET'])
def razonamiento():
    """Endpoint para inferencias automáticas"""
    ofertas = obtener_ofertas_activas()
    premium = obtener_clientes_premium()
    
    # Mostrar estadísticas de la ontología
    stats = obtener_resumen_estadisticas()
    
    return jsonify({
        'ofertas_activas': ofertas,
        'clientes_premium': premium,
        'productos_recomendados': [],
        'estadisticas_ontologia': {
            'total_clases': stats.get('total_clases', 0),
            'total_instancias': stats.get('total_instancias', 0)
        }
    })


@app.route('/api/verificar', methods=['GET'])
def verificar():
    """Endpoint para verificar la ontología cargada"""
    if onto is None:
        return jsonify({'error': 'Ontología no cargada'})
    
    clases = [cls.name for cls in onto.classes()]
    individuos = [ind.name for ind in onto.individuals()]
    
    return jsonify({
        'ontologia_cargada': True,
        'archivo': 'ecommerce_ontology.owl',
        'total_clases': len(clases),
        'clases': clases[:20],
        'total_individuos': len(individuos),
        'individuos': individuos[:20]
    })


# ============================================
# INICIO DEL SERVIDOR
# ============================================

if __name__ == '__main__':
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║     METABUSCADOR SEMÁNTICO - SERVIDOR FLASK                 ║
    ║     BUSCADOR GENÉRICO                                       ║
    ║     Busca: Clases | Propiedades | Instancias | Relaciones   ║
    ║     http://localhost:5000                                   ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    if onto:
        print("📊 ESTADÍSTICAS DE LA ONTOLOGÍA:")
        print(f"   • Clases: {len(list(onto.classes()))}")
        print(f"   • Instancias: {len(list(onto.individuals()))}")
        print(f"   • DataProperties: {len(list(onto.data_properties()))}")
        print(f"   • ObjectProperties: {len(list(onto.object_properties()))}")
    else:
        print("❌ No se pudo cargar la ontología")
    
    app.run(debug=True, host='0.0.0.0', port=5000)