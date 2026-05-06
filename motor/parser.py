from motor.modulos import Predicado, Regla, Variable, Constante
import json
#parsear termino, agarra un argumento y lo define como variable o constante
def parsear_termino(texto:str):
    texto = texto.strip()
    if(texto[0].isupper()):
        return Variable(texto)
    else:
        return Constante(texto)

#parsear predicado agarra un string y devuelve un predicado (usa parsear termino para cada argumento)
def parsear_predicado(texto:str):
    partes=texto.split("(") #separa nombre y argumentos
    nombre=partes[0]
    argumentos_raw=partes[1].replace(")", "")
    argumentos_lista=argumentos_raw.split(",")
    argumentos=[]
    for argumento in argumentos_lista:
        argumentos.append(parsear_termino(argumento))
    return Predicado(nombre, argumentos)
#parsear json recibe ruta de archivo y construye una lista de reglas, usa parser predicado para cabeza y cuerpo 
def parsear_json(ruta:str)->list[Regla]:
    try:
        with open(ruta, "r") as archivo:
            datos = json.load(archivo)
    except FileNotFoundError:
        raise ValueError(f"no se encontró el archivo '{ruta}'")

    except json.JSONDecodeError:
        raise ValueError(f"el archivo '{ruta}' no es un JSON válido")

    reglas=[]
    if "hechos" not in datos or "reglas" not in datos:
        raise ValueError("el JSON debe tener las claves 'hechos' y 'reglas'")

    #procesamiento de hechos 
    for i, hecho in enumerate(datos["hechos"]):
        reglas.append(Regla("H"+str(i),"",parsear_predicado(hecho),[]))
    #procesamiento de reglas
    for regla_dict in datos["reglas"]:
        cabeza=parsear_predicado(regla_dict["cabeza"])
        cuerpo=[]
        for predicado in regla_dict["cuerpo"]:
            cuerpo.append(parsear_predicado(predicado))
        reglas.append(Regla(regla_dict["id"],regla_dict["descripcion"],cabeza,cuerpo))
    return reglas
