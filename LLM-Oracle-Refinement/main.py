from oracle_refinement import analizar_asercion

def mostrar_menu ():
    """
    Muestra las opciones disponibles de la herramienta.
    """

    print ("\n============================================")
    print ("          REFINAMIENTO DE ORÁCULOS")
    print ("1. Analizar una aserción.")
    print ("0. Salir.")
    print ("============================================")

def analizar ():
    """
    Solicita los datos necesarios y ejecuta el análisis de una aserción.
    """
    print ("\n--------- Análisis de una aserción ---------")

    # Se solicita la ruta del archivo Java.
    ruta_archivo = input ("\nIngresá la ruta del archivo Java: ").strip ()

    # Se solicita la aserción que se desea analizar.
    asercion = input ("Ingresá la aserción que querés analizar: ").strip ()

    # Se solicita opcionalmente el método relacionado.
    metodo = input ("Ingresá el método relacionado (opcional): ").strip ()

    if not metodo:
        metodo = None

    try:
        # Se solicita el análisis y se guarda la evidencia.
        resultado = analizar_asercion (ruta_archivo, asercion, metodo)

        # Se muestra el resultado generado por el modelo.
        print ("\n========== RESULTADO DEL ANÁLISIS ==========")
        print (resultado)
        print ("============================================")

        print ("\nEl análisis se guardó correctamente en evidencias/.")

    except (ValueError, FileNotFoundError, IsADirectoryError) as error:
        print (f"\nNo se pudo realizar el análisis: {error}")

    except OSError as error:
        print (f"\nOcurrió un error al acceder a los archivos: {error}")

    except Exception as error:
        print (f"\nOcurrió un error inesperado: {error}")

def main ():
    """
    Ejecuta el menú principal de la herramienta.
    """

    while True:
        mostrar_menu ()

        opcion = input ("Seleccioná una opción: ").strip ()

        if opcion == "1":
            analizar ()

        elif opcion == "0":
            print ("\nCerrando la herramienta. ¡Hasta luego!")
            break

        else:
            print ("\nOpción inválida. Intentá nuevamente.")

if __name__ == "__main__":
    main ()