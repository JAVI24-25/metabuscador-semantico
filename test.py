from ontology_loader import onto

if onto:
    print("=" * 50)
    print("CLASES ENCONTRADAS:")
    for cls in onto.classes():
        print(f"  - {cls.name}: {len(list(cls.instances()))} instancias")
    
    print("\n" + "=" * 50)
    print("PROPIEDADES DE UN PRODUCTO:")
    
    # Buscar un producto
    for cls in onto.classes():
        if cls.name == "Producto":
            for prod in cls.instances()[:1]:
                print(f"\nProducto: {prod.name}")
                for prop in prod.get_properties():
                    valores = getattr(prod, prop.name)
                    if valores:
                        print(f"  - {prop.name}: {valores[0]}")
                break
            break
else:
    print("❌ Ontología no cargada")