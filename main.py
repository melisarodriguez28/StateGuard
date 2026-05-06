import sys
from motor.parser import parsear_json
from motor.traductor import Traductor
from motor.verificador import Verificador
from cliente.reportes import reportar_contradicciones, reportar_redundancias

if len(sys.argv) < 2:
    print("Uso: python main.py <archivo_politicas.json>")
    sys.exit(1)

ruta = sys.argv[1]

try:
    reglas = parsear_json(ruta)

    traductor = Traductor()
    traductor.escanear(reglas)
    formulas = traductor.traducir(reglas)

    verificador = Verificador(formulas, traductor, reglas)
    contradicciones = verificador.encontrar_contradiccion()
    redundancias = verificador.encontrar_redundancias()

    reportar_contradicciones(contradicciones)
    reportar_redundancias(redundancias)

except ValueError as e:
    print(f"Error de validacion: {e}")
except Exception as e:
    print(f"Error inesperado: {e}")