from z3 import *
class Verificador: 
    def __init__(self, formulas, traductor, reglas):
        self.formulas=formulas
        self.traductor=traductor
        self.reglas=reglas
    def encontrar_contradiccion(self):
        contradicciones=[]
        for i in range(len(self.reglas)):
            for j in range(i+1, len(self.reglas)):
                if(self.reglas[i].cabeza.nombre == self.reglas[j].cabeza.nombre):
                    #tengo dos reglas con la misma cabeza, vale la pena verificar 
                    s=Solver()
                    s.add(self.formulas) #añado todas las formulas del sistema
                    vars_locales_i = {}
                    vars_locales_j = {}
                    cabeza_i=self.traductor._traducir_predicado(self.reglas[i].cabeza, vars_locales_i)
                    cabeza_j=self.traductor._traducir_predicado(self.reglas[j].cabeza, vars_locales_j)
                    s.add(cabeza_i)
                    s.add(Not(cabeza_j))
                    if(s.check()==sat):
                        contradicciones.append((self.reglas[i], self.reglas[j]))
        return contradicciones
    def encontrar_redundancias(self):
        redundancias = []
        for i in range(len(self.reglas)):
            if len(self.reglas[i].cuerpo) == 0:
                continue
            # verificar si ya existe una regla anterior idéntica
            es_duplicada = False
            for k in range(i):
                if self.reglas[k].cabeza.nombre == self.reglas[i].cabeza.nombre:
                    formulas_sin_k = [self.formulas[j] for j in range(len(self.formulas)) if j != k]
                    s = Solver()
                    s.add(formulas_sin_k)
                    vars_locales = {}
                    cabeza = self.traductor._traducir_predicado(self.reglas[i].cabeza, vars_locales)
                    s.add(cabeza)
                    if s.check() == sat:
                        es_duplicada = True
                        break
            if es_duplicada:
                redundancias.append(self.reglas[i])
        return redundancias

                           