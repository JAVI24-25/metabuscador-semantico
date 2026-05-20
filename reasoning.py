#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REASONING - Razonamiento automático (inferencias)
"""

from ontology_loader import onto

def obtener_clientes_premium():
    """Obtiene clientes con puntos acumulados > 150"""
    premium = []
    
    if onto is None:
        return premium
    
    ClienteReg_cls = None
    for cls in onto.classes():
        if cls.name == "ClienteRegistrado":
            ClienteReg_cls = cls
            break
    
    if ClienteReg_cls:
        for cliente in ClienteReg_cls.instances():
            nombre = ""
            puntos = 0
            
            if hasattr(cliente, 'nombreCliente') and cliente.nombreCliente:
                nombre = str(cliente.nombreCliente[0])
            if hasattr(cliente, 'puntosAcumulados') and cliente.puntosAcumulados:
                try:
                    puntos = int(cliente.puntosAcumulados[0])
                except:
                    puntos = 0
            
            # Inferencia: cliente premium si puntos > 150
            if puntos > 150:
                premium.append({'nombre': nombre, 'puntos': str(puntos)})
    
    return premium


def obtener_ofertas_activas():
    """Obtiene ofertas con descuento"""
    ofertas = []
    
    if onto is None:
        return ofertas
    
    Oferta_cls = None
    for cls in onto.classes():
        if cls.name == "Oferta":
            Oferta_cls = cls
            break
    
    if Oferta_cls:
        for oferta in Oferta_cls.instances():
            descuento = 0
            if hasattr(oferta, 'descuento') and oferta.descuento:
                try:
                    descuento = float(oferta.descuento[0])
                except:
                    descuento = 0
            
            if descuento > 0:
                ofertas.append({
                    'nombre': oferta.name,
                    'descuento': f"{descuento:.0f}%"
                })
    
    return ofertas


def obtener_resumen_estadisticas():
    """Obtiene estadísticas generales de la ontología"""
    productos = []
    tiendas = 0
    pedidos = 0
    
    if onto is None:
        return {'productos': 0, 'tiendas': 0, 'pedidos': 0, 'ingresos': 0}
    
    # Contar productos y sumar ingresos
    Producto_cls = None
    for cls in onto.classes():
        if cls.name == "Producto":
            Producto_cls = cls
            break
    
    if Producto_cls:
        for ind in Producto_cls.instances():
            precio = 0
            if hasattr(ind, 'precio') and ind.precio:
                try:
                    precio = float(ind.precio[0])
                except:
                    precio = 0
            productos.append(precio)
    
    # Contar tiendas
    for cls in onto.classes():
        if cls.name == "Tienda":
            tiendas = len(list(cls.instances()))
            break
    
    # Contar pedidos
    for cls in onto.classes():
        if cls.name == "Pedido":
            pedidos = len(list(cls.instances()))
            break
    
    ingresos = sum(productos)
    
    return {
        'productos': len(productos),
        'tiendas': tiendas,
        'pedidos': pedidos,
        'ingresos': ingresos
    }