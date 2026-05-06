def reportar_contradicciones(contradicciones):
    if len(contradicciones) == 0:
        print("No se detectaron contradicciones. El sistema es consistente.")
    else:
        print(f"Se detectaron {len(contradicciones)} contradiccion/es:")
        for regla_i, regla_j in contradicciones:
            print(f"  CONTRADICCION entre {regla_i.id} y {regla_j.id}:")
            print(f"    {regla_i.id}: {regla_i.cabeza} :- {regla_i.cuerpo}")
            print(f"    {regla_j.id}: {regla_j.cabeza} :- {regla_j.cuerpo}")

def reportar_redundancias(redundancias):
    if len(redundancias) == 0:
        print("No se detectaron redundancias.")
    else:
        print(f"Se detectaron {len(redundancias)} regla/s redundante/s:")
        for regla in redundancias:
            print(f"  REDUNDANCIA: {regla.id}")
            print(f"    {regla.cabeza} :- {regla.cuerpo}")
            print(f"    Esta regla puede eliminarse sin perder conocimiento.")