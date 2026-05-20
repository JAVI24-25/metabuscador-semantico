#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ONTOLOGY LOADER - Carga la ontología con Owlready2
"""

from owlready2 import *
import os

def cargar_ontologia():
    """Carga tu ontología original con owlready2"""
    if os.path.exists("ecommerce_ontology.owl"):
        try:
            onto = get_ontology("ecommerce_ontology.owl").load()
            print(f"✅ Ontología cargada: {len(list(onto.individuals()))} individuos")
            return onto
        except Exception as e:
            print(f"⚠️ Error cargando ontología: {e}")
            return None
    else:
        print("⚠️ No se encuentra ecommerce_ontology.owl")
        return None

# Variable global que se usará desde otros módulos
onto = cargar_ontologia()