from django.shortcuts import render

# Create your views here.
from django.shortcuts import render
from django.http import JsonResponse
from .services.ollama_client import ask_ollama
from .utils import encode_eval, decode_eval

# Página principal
def inicio(request):
    return render(request, "inicio.html")

# 1️⃣ Evaluación inicial
def evaluacion_inicial(request):
    if request.method == "POST":
        edad = request.POST.get("edad", "")
        peso = request.POST.get("peso", "")
        estatura = request.POST.get("estatura", "")
        objetivo = request.POST.get("objetivo", "")
        tipo = request.POST.get("tipo", "")  # gym o calistenia

        prompt = f"""
        Soy un usuario principiante del gimnasio o calistenia.
        Edad: {edad}
        Peso: {peso}
        Estatura: {estatura}
        Objetivo: {objetivo}
        Tipo de entrenamiento: {tipo}

        Dame una evaluación física simple + recomendaciones iniciales
        para preparar una rutina de {tipo}.
        """

        respuesta = ask_ollama(prompt)

        # PREPARAMOS EL "CÓDIGO" que el usuario pegará en generador de rutina
        payload = {
            "edad": edad,
            "peso": peso,
            "estatura": estatura,
            "objetivo": objetivo,
            "tipo": tipo
        }
        codigo = encode_eval(payload)

        return JsonResponse({
            "respuesta": respuesta,
            "codigo": codigo
        })

    return render(request, "evaluacion.html")
# 2️⃣ Rutinas adaptativas
def generar_rutina(request):
    """
    Acepta:
     - formulario normal: nivel, dias, preferencia (manual)
     - o { codigo_eval } en POST: decodifica y usa los datos para generar la rutina
    """
    if request.method == "POST":
        codigo_eval = request.POST.get("codigo_eval", "").strip()
        # prioridad: si viene codigo_eval, usamos eso
        if codigo_eval:
            datos = decode_eval(codigo_eval)
            # si decode falla, datos será {}
            nivel = request.POST.get("nivel", "principiante")
            dias = request.POST.get("dias", "3")  # default
            preferencia = datos.get("tipo", request.POST.get("preferencia", "gym"))
            # podemos usar edad/peso/estatura/objetivo si queremos adaptar más
            edad = datos.get("edad", "")
            peso = datos.get("peso", "")
            estatura = datos.get("estatura", "")
            objetivo = datos.get("objetivo", "")
            prompt = f"""
            Genera una rutina semanal adaptada usando los siguientes datos:
            Edad: {edad}
            Peso: {peso}
            Estatura: {estatura}
            Objetivo: {objetivo}
            Nivel: {nivel}
            Días por semana: {dias}
            Preferencia: {preferencia}

            Si la preferencia es 'gym', usa máquinas y progresión de cargas.
            Si la preferencia es 'calistenia', usa progresiones de peso corporal.
            Entrega la rutina día a día, con series, repeticiones y notas de progresión.
            """
        else:
            # flujo manual (como antes)
            nivel = request.POST.get("nivel", "principiante")
            dias = request.POST.get("dias", "3")
            preferencia = request.POST.get("preferencia", "gym")
            prompt = f"""
            Genera una rutina semanal adaptada.
            Nivel: {nivel}
            Días disponibles: {dias}
            Preferencia: {preferencia}
            Estructura la rutina por día.
            """

        respuesta = ask_ollama(prompt)
        return JsonResponse({"respuesta": respuesta})

    return render(request, "rutina.html")

# 3️⃣ Motivación y hábitos
def motivacion(request):
    if request.method == "POST":
        estado = request.POST.get("estado")

        prompt = f"""
        Soy un principiante del gimnasio. Me siento: {estado}.
        Dame motivación y hábitos simples, estilo entrenador personal.
        """

        respuesta = ask_ollama(prompt)
        return JsonResponse({
            "respuesta": respuesta  # Solo texto, no JSON dentro de JSON
        })

    # ⭐ Aquí devolvemos una frase por defecto
    frase_inicial = "💪 ¿Listo para empezar? Deja que la motivación te encuentre hoy."

    return render(request, "motivacion.html", {"frase": frase_inicial})