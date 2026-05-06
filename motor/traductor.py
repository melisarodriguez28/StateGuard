from z3 import *
class Traductor:
    def __init__(self):
        self.entidad=DeclareSort('Entidad')
        self.funciones={}
        self.constantes={}
    
    def escanear(self, reglas):
        #llena self.funciones y self.constantes
        for regla in reglas:
            self._registrar_predicado(regla.cabeza)
            for predicado in regla.cuerpo:
                self._registrar_predicado(predicado)

    def _registrar_predicado(self,predicado):
        nombre=predicado.nombre
        aridad=len(predicado.argumentos)
        if nombre in self.funciones:
            aridad_registrada = self.funciones[nombre].arity()
            if aridad_registrada != aridad:
                raise ValueError(
                    f"Error: el predicado '{nombre}' aparece con aridad "
                    f"{aridad_registrada} y {aridad} en distintas reglas"
                )
        else:
            tipos= [self.entidad]*aridad+[BoolSort()]
            self.funciones[nombre]=Function(nombre, *tipos)
            
        for argumento in predicado.argumentos:
            argumento.valor_z3(self, {})          
    
    def traducir(self, reglas):
        formulas=[]
        for regla in reglas:
            vars_locales={}
            cabeza_z3= self._traducir_predicado(regla.cabeza,vars_locales)
            cuerpo_z3= [self._traducir_predicado(p,vars_locales) for p in regla.cuerpo]
            if len(cuerpo_z3)==0:
                formulas.append(cabeza_z3)
            else:
                variables= list(vars_locales.values())
                formulas.append(ForAll(variables, Implies(And(*cuerpo_z3),cabeza_z3)))
        return formulas
    
    def _traducir_predicado(self, predicado, vars_locales):
        funcion= self.funciones[predicado.nombre]
        argumentos = [arg.valor_z3(self, vars_locales) for arg in predicado.argumentos]
        return funcion(*argumentos)
