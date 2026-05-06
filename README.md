# StateGuard — Policy Inference & Formal Verification Engine

**Autor:** Melisa Rodriguez Sanchez  
**Stack:** Python 3.12+ · Z3 SMT Solver (Microsoft Research)

---

## ¿Qué es StateGuard?

StateGuard es un motor de verificación estática que audita la consistencia de políticas de seguridad expresadas en Lógica de Primer Orden. El sistema detecta automáticamente **brechas de seguridad** (reglas contradictorias) y **reglas redundantes** en un conjunto de políticas de acceso, sin necesidad de que el usuario haga consultas manuales.

A diferencia de reimplementar un motor de inferencia desde cero, el aporte del proyecto está en la capa de **traducción, análisis y explicabilidad** construida sobre Z3 — el mismo solver que usan Amazon Web Services y Microsoft Azure para auditar sus políticas de IAM.

### La distinción clave

| Prolog | StateGuard |
|--------|-----------|
| ¿Es esto verdad dado este conocimiento? | ¿Es este conocimiento consistente y libre de contradicciones? |
| Responde consultas | Analiza la base de conocimiento en sí misma |
| Intérprete | Verificador |

---

## Instalación

```bash
# Clonar el repositorio
git clone https://github.com/melisarodriguezsanchez/stateguard.git
cd stateguard

# Crear entorno virtual
python -m venv .venv
.venv\Scripts\activate       # Windows
source .venv/bin/activate    # Linux/Mac

# Instalar dependencias
pip install z3-solver
```

---

## Uso

### 1. Definir las políticas en un archivo JSON

Las reglas se expresan como cláusulas de Horn. Los términos que **comienzan con mayúscula** son variables universalmente cuantificadas; los que **comienzan con minúscula** son constantes.

```json
{
  "hechos": [
    "es_admin(juan)",
    "tiene_token(juan)"
  ],
  "reglas": [
    {
      "id": "R1",
      "descripcion": "Un admin con token puede acceder",
      "cabeza": "puede_acceder(Usuario, Recurso)",
      "cuerpo": [
        "es_admin(Usuario)",
        "tiene_token(Usuario)"
      ]
    }
  ]
}
```

### 2. Ejecutar el verificador

```bash
python main.py politicas.json
```

El archivo JSON puede estar en cualquier ubicación, solo pasá la ruta como argumento:

```bash
python main.py ruta/a/mis_politicas.json
```

### 3. Interpretar el reporte

```
No se detectaron contradicciones. El sistema es consistente.
Se detectaron 1 regla/s redundante/s:
  REDUNDANCIA: R2
    puede_acceder(Usuario, Recurso) :- [es_admin(Usuario), tiene_token(Usuario)]
    Esta regla puede eliminarse sin perder conocimiento.
```

### Manejo de errores

El sistema valida el archivo de entrada y reporta errores claros:

```bash
# Archivo inexistente
python main.py archivo_inexistente.json
Error de validacion: no se encontró el archivo 'archivo_inexistente.json'

# JSON malformado
python main.py mal_formado.json
Error de validacion: el archivo 'mal_formado.json' no es un JSON válido

# Predicado con aridad inconsistente
Error de validacion: el predicado 'es_admin' aparece con aridad 1 y 2 en distintas reglas
```

---

## Arquitectura

El proyecto está organizado en capas con responsabilidades claramente separadas. Cada módulo ignora los detalles internos del anterior.

```
politicas.json
      ↓
  parser.py       Convierte JSON → objetos Python (Regla, Predicado, Variable, Constante)
      ↓
 traductor.py     Escanea predicados y traduce reglas → fórmulas Z3 (ForAll / Implies)
      ↓
verificador.py    Usa Z3 Solver para detectar contradicciones y redundancias
      ↓
 reportes.py      Formatea los resultados en texto legible
      ↓
   main.py        Orquestador — conecta todas las capas
```

### Descripción de módulos

**`motor/modulos.py`** — Vocabulario compartido. Define `Variable`, `Constante`, `Predicado` y `Regla`. Ningún otro módulo define estas estructuras, todas las importan desde acá.

**`motor/parser.py`** — Parsea strings como `"puede_acceder(Usuario, servidor_1)"` detectando variables (mayúscula inicial) y constantes (minúscula inicial). Construye objetos `Regla` completos desde el JSON. Valida la estructura del archivo y lanza excepciones descriptivas ante errores.

**`motor/traductor.py`** — Realiza dos pasos: primero escanea todas las reglas para registrar predicados y constantes como `Function` y `Const` de Z3; luego traduce cada `Regla` a una fórmula `ForAll(variables, Implies(cuerpo, cabeza))`. Valida consistencia de aridad entre predicados.

**`motor/verificador.py`** — Implementa los dos análisis automáticos usando el `Solver` de Z3.

**`cliente/reportes.py`** — Convierte las listas de resultados del verificador en texto legible para el usuario.

---

## Los dos análisis del verificador

### Detección de contradicción

Busca pares de reglas que hablen del mismo predicado y verifica si pueden derivar resultados opuestos bajo condiciones compatibles.

```
Para cada par (Ri, Rj) con la misma cabeza:
    Solver ← todas las fórmulas
    Solver ← cabeza de Ri
    Solver ← Not(cabeza de Rj)
    Si SAT → contradicción detectada (brecha de seguridad)
```

### Detección de redundancia

Verifica si una regla puede eliminarse sin que el sistema pierda conocimiento. Los hechos (reglas con cuerpo vacío) nunca se analizan como redundantes ya que son el conocimiento base del sistema.

```
Para cada regla Ri con cuerpo no vacío:
    Solver ← todas las fórmulas excepto Ri
    Solver ← cabeza de Ri como consulta
    Si SAT → Ri es redundante (su conclusión es alcanzable sin ella)
```

---

## Fundamentos teóricos

El proyecto aplica directamente los conceptos del cálculo de predicados de primer orden estudiados en base al libro *Truth, Deduction, and Computation* de Ruth Davis:

- **Cláusulas de Horn** — formato de representación del conocimiento en el JSON
- **Cuantificación universal** — las variables en las reglas se traducen como `ForAll` en Z3
- **Satisfacibilidad (SAT/UNSAT)** — base del razonamiento del verificador
- **Resolución por refutación** — para detectar contradicciones se verifica si `A ∧ ¬A` es satisfacible
- **Polimorfismo sobre términos** — `Variable` y `Constante` implementan `valor_z3()` sin necesidad de `isinstance`

---

## Caso de prueba

El archivo `politicas_test.json` incluido en el repositorio contiene 10 reglas de red con roles encadenados, restricciones de horario y casos reales de contradicción y redundancia para demostrar la generalidad del motor.

```bash
python main.py politicas_test.json
```
