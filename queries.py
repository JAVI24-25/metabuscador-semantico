#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QUERIES - Funciones de búsqueda genérica sobre la ontología
Busca clases, propiedades, relaciones e instancias
"""

from ontology_loader import onto
import re

def buscar_en_toda_ontologia(query_texto):
    """
    Busca en TODA la ontología:
    - Clases
    - Propiedades (DataProperties y ObjectProperties)
    - Instancias/Individuos
    - Relaciones
    """
    query_texto = query_texto.lower()
    resultados = {
        'clases': [],
        'propiedades': [],
        'instancias': [],
        'relaciones': []
    }
    
    if onto is None:
        return resultados
    
    # ============================================
    # 1. BUSCAR EN CLASES
    # ============================================
    for cls in onto.classes():
        if query_texto in cls.name.lower():
            # Contar cuántas instancias tiene esta clase
            num_instancias = len(list(cls.instances()))
            resultados['clases'].append({
                'nombre': cls.name,
                'tipo': 'Clase',
                'descripcion': f'{num_instancias} instancias',
                'uri': str(cls)
            })
    
    # ============================================
    # 2. BUSCAR EN PROPIEDADES (DataProperties y ObjectProperties)
    # ============================================
    for prop in onto.data_properties():
        if query_texto in prop.name.lower():
            # Determinar el dominio y rango
            dominio = [str(d) for d in prop.domain] if prop.domain else []
            rango = str(prop.range) if prop.range else "xsd:string"
            resultados['propiedades'].append({
                'nombre': prop.name,
                'tipo': 'DataProperty',
                'descripcion': f'Dominio: {dominio} → Rango: {rango}',
                'uri': str(prop)
            })
    
    for prop in onto.object_properties():
        if query_texto in prop.name.lower():
            dominio = [str(d) for d in prop.domain] if prop.domain else []
            rango = [str(r) for r in prop.range] if prop.range else []
            resultados['propiedades'].append({
                'nombre': prop.name,
                'tipo': 'ObjectProperty',
                'descripcion': f'Relaciona: {dominio} → {rango}',
                'uri': str(prop)
            })
    
    # ============================================
    # 3. BUSCAR EN INSTANCIAS/INDIVIDUOS
    # ============================================
    for ind in onto.individuals():
        if query_texto in ind.name.lower():
            # Determinar a qué clase pertenece
            clases = [str(cls) for cls in ind.is_a]
            clase_nombre = clases[0].split('.')[-1] if clases else "Desconocida"
            
            # Obtener algunas propiedades importantes de la instancia
            propiedades_importantes = {}
            for prop in ind.get_properties():
                valores = getattr(ind, prop.name)
                if valores:
                    # Mostrar solo los primeros 2 valores
                    valor_str = str(valores[0]) if valores else ""
                    if len(valor_str) > 50:
                        valor_str = valor_str[:50] + "..."
                    propiedades_importantes[prop.name] = valor_str
            
            resultados['instancias'].append({
                'nombre': ind.name,
                'tipo': 'Instancia',
                'clase': clase_nombre,
                'propiedades': propiedades_importantes,
                'uri': str(ind)
            })
    
    # ============================================
    # 4. BUSCAR EN RELACIONES (explorar conexiones entre instancias)
    # ============================================
    relaciones_vistas = set()
    for ind in onto.individuals():
        for prop in onto.object_properties():
            if hasattr(ind, prop.name):
                valores = getattr(ind, prop.name)
                for valor in valores:
                    # Crear una clave única para la relación
                    clave = f"{ind.name} → {prop.name} → {valor.name}"
                    if clave not in relaciones_vistas:
                        if query_texto in ind.name.lower() or query_texto in prop.name.lower() or query_texto in valor.name.lower():
                            relaciones_vistas.add(clave)
                            resultados['relaciones'].append({
                                'sujeto': ind.name,
                                'predicado': prop.name,
                                'objeto': valor.name,
                                'descripcion': f'{ind.name} {prop.name} {valor.name}'
                            })
    
    return resultados


def buscar_productos(query_texto):
    """Busca productos específicamente (versión simplificada)"""
    query_texto = query_texto.lower()
    resultados = []
    
    if onto is None:
        return resultados
    
    # Buscar la clase Producto
    Producto_cls = None
    for cls in onto.classes():
        if cls.name == "Producto":
            Producto_cls = cls
            break
    
    if Producto_cls:
        # Detectar filtros
        precio_max = None
        ciudad_filtro = None
        marca_filtro = None
        
        match = re.search(r'(menos|menor|hasta).*?(\d+)', query_texto)
        if match:
            precio_max = float(match.group(2))
        
        for ciudad in ["la paz", "santa cruz", "cochabamba", "sucre"]:
            if ciudad in query_texto:
                ciudad_filtro = ciudad.title()
                break
        
        for marca in ["iphone", "samsung", "dell", "logitech", "lg", "canon", "nike", "sony"]:
            if marca in query_texto:
                marca_filtro = marca
                break
        
        for ind in Producto_cls.instances():
            nombre = ""
            precio = 0.0
            marca = ""
            
            if hasattr(ind, 'nombreProducto') and ind.nombreProducto:
                nombre = str(ind.nombreProducto[0])
            if hasattr(ind, 'precio') and ind.precio:
                try:
                    precio = float(ind.precio[0])
                except:
                    precio = 0.0
            if hasattr(ind, 'marca') and ind.marca:
                marca = str(ind.marca[0])
            
            # Aplicar filtros
            if precio_max and precio >= precio_max:
                continue
            if marca_filtro and marca_filtro not in nombre.lower():
                continue
            
            # Buscar stock
            stock = 0
            Inventario_cls = None
            for cls in onto.classes():
                if cls.name == "Inventario":
                    Inventario_cls = cls
                    break
            
            if Inventario_cls:
                for inv in Inventario_cls.instances():
                    if hasattr(inv, 'contieneProducto') and inv.contieneProducto:
                        if ind in inv.contieneProducto:
                            if hasattr(inv, 'cantidadDisponible') and inv.cantidadDisponible:
                                try:
                                    stock = int(inv.cantidadDisponible[0])
                                except:
                                    stock = 0
                            break
            
            # Buscar tiendas
            tiendas = []
            Tienda_cls = None
            for cls in onto.classes():
                if cls.name == "Tienda":
                    Tienda_cls = cls
                    break
            
            if Tienda_cls:
                for tienda in Tienda_cls.instances():
                    if hasattr(tienda, 'vendeProducto') and tienda.vendeProducto:
                        if ind in tienda.vendeProducto:
                            ubicacion = ""
                            if hasattr(tienda, 'ubicacionTienda') and tienda.ubicacionTienda:
                                ubicacion = str(tienda.ubicacionTienda[0])
                            tiendas.append(ubicacion)
            
            if ciudad_filtro and ciudad_filtro not in str(tiendas):
                continue
            
            resultados.append({
                'nombre': nombre,
                'precio': f"${precio:.2f}",
                'marca': marca,
                'stock': str(stock),
                'tiendas': ', '.join(tiendas) if tiendas else 'No disponible',
                'tipo': 'Producto'
            })
    
    return resultados


def obtener_todos_productos():
    """Obtiene todos los productos (para estadísticas)"""
    productos = []
    
    if onto is None:
        return productos
    
    Producto_cls = None
    for cls in onto.classes():
        if cls.name == "Producto":
            Producto_cls = cls
            break
    
    if Producto_cls:
        for ind in Producto_cls.instances():
            nombre = ""
            precio = 0.0
            marca = ""
            
            if hasattr(ind, 'nombreProducto') and ind.nombreProducto:
                nombre = str(ind.nombreProducto[0])
            if hasattr(ind, 'precio') and ind.precio:
                try:
                    precio = float(ind.precio[0])
                except:
                    precio = 0.0
            if hasattr(ind, 'marca') and ind.marca:
                marca = str(ind.marca[0])
            
            # Buscar stock
            stock = 0
            Inventario_cls = None
            for cls in onto.classes():
                if cls.name == "Inventario":
                    Inventario_cls = cls
                    break
            
            if Inventario_cls:
                for inv in Inventario_cls.instances():
                    if hasattr(inv, 'contieneProducto') and inv.contieneProducto:
                        if ind in inv.contieneProducto:
                            if hasattr(inv, 'cantidadDisponible') and inv.cantidadDisponible:
                                try:
                                    stock = int(inv.cantidadDisponible[0])
                                except:
                                    stock = 0
                            break
            
            productos.append({
                'nombre': nombre,
                'precio': precio,
                'marca': marca,
                'stock': stock
            })
    
    return productos