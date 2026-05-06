from z3 import *
class Predicado:
    
    def __init__(self, nombre:str, argumentos:list[Variable | Constante]):
        self.nombre=nombre
        self.argumentos=argumentos
    
    def __repr__(self):
        args = ', '.join(str(a) for a in self.argumentos)
        return f"{self.nombre}({args})"
    
class Regla:
    
    def __init__(self, id:str, descripcion:str, cabeza:Predicado, cuerpo:list[Predicado]):
        self.id=id
        self.descripcion=descripcion
        self.cabeza=cabeza
        self.cuerpo=cuerpo
    
    def __repr__(self):
        return f"Regla({self.id}:{self.cabeza}:-{self.cuerpo})"

class Variable:
    def __init__(self, nombre:str):
        self.nombre=nombre
    
    def __repr__(self):
        return f"{self.nombre}"
    
    def valor_z3(self, traductor, vars_locales):
        if self.nombre not in vars_locales:
            vars_locales[self.nombre]= Const(self.nombre, traductor.entidad)
        return vars_locales[self.nombre]

class Constante:
    def __init__(self, valor:str):
        self.valor=valor
    
    def __repr__(self):
        return f"{self.valor}"
    
    def valor_z3(self, traductor, vars_locales):
        if self.valor not in traductor.constantes:
            traductor.constantes[self.valor]=Const(self.valor, traductor.entidad)
        return traductor.constantes[self.valor]