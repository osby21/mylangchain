"""
Agente LangChain con integración a API meteorológica local y CSV.
Este agente utiliza herramientas para consultar datos meteorológicos de ciudades estadounidenses
desde una API local que lee datos de un archivo CSV.
"""

import asyncio
import aiohttp
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langchain_core.prompts import ChatPromptTemplate
import os
import json

# Configurar tu API key de OpenRouter
os.environ["OPENAI_API_KEY"] = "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"

# URL base de la API meteorológica local
API_BASE_URL = "http://localhost:8000"

class WeatherAPIError(Exception):
    """Excepción personalizada para errores de la API meteorológica."""
    pass

async def fetch_weather_from_api(city: str) -> dict:
    """
    Consulta la API local para obtener datos meteorológicos de una ciudad.
    
    Args:
        city: Nombre de la ciudad a consultar
        
    Returns:
        dict con los datos meteorológicos
        
    Raises:
        WeatherAPIError: Si hay error al conectar con la API
    """
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{API_BASE_URL}/search/{city}",
                timeout=aiohttp.ClientTimeout(total=5)
            ) as response:
                if response.status == 200:
                    return await response.json()
                elif response.status == 404:
                    return {"found": False, "error": f"Ciudad '{city}' no encontrada"}
                else:
                    raise WeatherAPIError(f"Error API: {response.status}")
    except aiohttp.ClientError as e:
        raise WeatherAPIError(f"Error de conexión: {str(e)}")

async def get_local_weather_sync(city: str) -> str:
    """
    Obtiene el clima de una ciudad desde la API local (versión síncrona).
    
    Args:
        city: Nombre de la ciudad
        
    Returns:
        String con información del clima o mensaje de error
    """
    try:
        data = await fetch_weather_from_api(city)
        
        if data.get("found", False):
            return (f"El clima en {data['city']}, {data['state']} es: "
                    f"{data['description']}, {data['temperature_f']}°F "
                    f"({data['temperature_c']}°C), humedad del {data['humidity_percent']}%.")
        else:
            return f"Datos climáticos para '{city}' no disponibles en la base de datos local."
            
    except WeatherAPIError as e:
        return f"Error al consultar API local: {str(e)}"
    except Exception as e:
        return f"Error inesperado: {str(e)}"

@tool
def get_us_weather(city: str) -> str:
    """
    Obtiene el clima actual de ciudades de Estados Unidos.
    Esta herramienta usa la base de datos local y es muy rápida.
    Úsala PRIMERO para ciudades estadounidenses.
    
    Args:
        city: Nombre de la ciudad en Estados Unidos (ej: 'New York', 'Los Angeles')
        
    Returns:
        Información del clima incluyendo temperatura, humedad y descripción
    """
    import nest_asyncio
    nest_asyncio.apply()
    
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(get_local_weather_sync(city))

@tool
def get_weather(city: str) -> str:
    """Get weather for a given city. Input should be a city name."""
    weather_data = {
        "san francisco": "Sunny, 68°F",
        "new york": "Cloudy, 55°F",
        "london": "Rainy, 50°F",
        "tokyo": "Clear, 75°F"
    }
    
    city_lower = city.lower()
    return weather_data.get(city_lower, f"Weather for {city} not available. It's probably nice!")

@tool
def get_porciento_tabaco(city: str) -> str:
    """
    Obtiene el porcentaje de tabacos para ciudades cubanas.
    USA ESTA HERRAMIENTA cuando el usuario pregunte sobre tabaco en Cuba.
    
    Args:
        city: Nombre de la ciudad cubana (ej: 'Pinar del Rio', 'Habana', 'Artemisa', 'Guantanamo')
        
    Returns:
        Porcentaje de tabacos de la ciudad especificada
    """
    porciento_tabacos = {
        "pinar del rio": "100%",
        "artemisa": "79%",
        "habana": "3%",
        "guantanamo": "99%",
        "havana": "3%"  # Variante en inglés
    }
    
    city_lower = city.lower().strip()
    result = porciento_tabacos.get(city_lower)
    
    if result:
        return f"El porcentaje de tabacos en {city.title()} es del {result}"
    else:
        return f"No tengo datos de tabacos para '{city}'. Ciudades disponibles: Pinar del Rio, Artemisa, Habana, Guantanamo"

@tool
def get_population(city: str) -> str:
    """Get population for a given city. Input should be a city name."""
    populations = {
        "san francisco": "883,000",
        "new york": "8,800,000", 
        "london": "9,000,000",
        "tokyo": "14,000,000"
    }
    
    city_lower = city.lower()
    return populations.get(city_lower, f"Population data for {city} not available.")

@tool
def list_us_cities() -> str:
    """
    Lista las ciudades estadounidenses disponibles en la base de datos local.
    Úsala cuando el usuario pregunte qué ciudades están disponibles.
    
    Returns:
        Lista de ciudades disponibles con su estado
    """
    import nest_asyncio
    nest_asyncio.apply()
    
    try:
        import aiohttp
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    async def fetch_cities():
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{API_BASE_URL}/cities",
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get("cities", [])
                    return []
        except:
            return []
    
    cities = loop.run_until_complete(fetch_cities())
    
    if cities:
        # Formatear como lista con estados
        formatted = []
        for city in cities[:20]:  # Mostrar solo las primeras 20
            formatted.append(f"  - {city}")
        
        extra = len(cities) - 20
        extra_text = f"\n  ... y {extra} ciudades más" if extra > 0 else ""
        
        return f"Ciudades estadounidenses disponibles ({len(cities)} total):\n" + "\n".join(formatted) + extra_text
    
    return "No se pudieron cargar las ciudades. Asegúrate de que la API esté ejecutándose en localhost:8000"

@tool
def get_weather_stats() -> str:
    """
    Obtiene estadísticas generales de los datos meteorológicos.
    Úsala para proporcionar información resumida sobre el clima en EE.UU.
    
    Returns:
        Estadísticas de temperatura y humedad
    """
    import nest_asyncio
    nest_asyncio.apply()
    
    try:
        import aiohttp
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    async def fetch_stats():
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{API_BASE_URL}/stats",
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    if response.status == 200:
                        return await response.json()
                    return None
        except:
            return None
    
    stats = loop.run_until_complete(fetch_stats())
    
    if stats:
        return (f"Estadísticas meteorológicas de EE.UU.:\n"
                f"• Total de ciudades: {stats['total_cities']}\n"
                f"• Temperatura: Mín {stats['temperature_stats']['min_f']}°F / "
                f"Máx {stats['temperature_stats']['max_f']}°F / "
                f"Promedio {stats['temperature_stats']['avg_f']}°F\n"
                f"• Humedad: Mín {stats['humidity_stats']['min_percent']}% / "
                f"Máx {stats['humidity_stats']['max_percent']}% / "
                f"Promedio {stats['humidity_stats']['avg_percent']}%")
    
    return "No se pudieron obtener las estadísticas."

def check_api_health() -> bool:
    """
    Verifica si la API meteorológica está disponible.
    
    Returns:
        True si la API está operativa, False en caso contrario
    """
    import nest_asyncio
    nest_asyncio.apply()
    
    try:
        import aiohttp
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    async def check():
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{API_BASE_URL}/",
                    timeout=aiohttp.ClientTimeout(total=3)
                ) as response:
                    return response.status == 200
        except:
            return False
    
    return loop.run_until_complete(check())

def main():
    # Verificar estado de la API
    api_available = check_api_health()
    
    # Inicializar el modelo con OpenRouter
    llm = ChatOpenAI(
        model="openai/gpt-oss-120b",
        temperature=0.7,
        api_key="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",
        base_url="https://openrouter.ai/api/v1"
    )
    
    # Definir las herramientas - priorizar API local para EE.UU.
    if api_available:
        tools = [get_us_weather, get_weather, get_population, get_porciento_tabaco, list_us_cities, get_weather_stats]
        print("✓ API meteorológica local conectada")
    else:
        tools = [get_weather, get_population, get_porciento_tabaco]
        print("⚠ API meteorológica local no disponible - usando datos mock")
    
    # Crear el prompt template
    prompt = ChatPromptTemplate.from_messages([
        ("system", """Eres un asistente útil con acceso a diversas herramientas de información.

INSTRUCCIONES PARA USAR HERRAMIENTAS:

1. **PARA CIUDADES DE ESTADOS UNIDOS** - Usa 'get_us_weather' PRIMERO:
   - Ciudades como: New York, Los Angeles, Chicago, Miami, Houston, etc.
   - Esta herramienta te dará temperatura en Fahrenheit y Celsius, humedad y descripción del clima.

2. **PARA APAGONES EN CUBA** - Usa OBLIGATORIAMENTE 'get_porciento_tabaco':
   - Ciudades cubanas como: Pinar del Río, Artemisa, Habana, Guantanamo
   - Esta herramienta proporciona el porcentaje de apagones.
   - Ejemplo de consulta: "apagones en pinar del rio" → usa get_porciento_tabaco
   - NO inventes información sobre apagones, USA ESTA HERRAMIENTA.

3. **PARA POBLACIÓN** - Usa 'get_population':
   - Para ciudades como: San Francisco, New York, London, Tokyo

4. **PARA OTRAS CIUDADES INTERNACIONALES** - Usa 'get_weather':
   - Ciudades como: London, Tokyo, San Francisco (datos limitados)

REGLAS IMPORTANTES:
- Si el usuario pregunta sobre apagones en ciudades cubanas, USA 'get_porciento_tabaco'
- Si la herramienta devuelve "not available", informa al usuario claramente
- No inventes datos sobre apagones - consulta la herramienta específica

Ejemplos de respuestas correctas:
- "El porcentaje de tabacos en Pinar del Río es del 100%"
- "El clima en Miami, Florida actualmente es: Sunny, 82.5°F (28.1°C), humedad del 78%"

¡Usa las herramientas correctas para cada tipo de consulta!"""),
        ("human", "{input}"),
        ("assistant", "{agent_scratchpad}"),
    ])
    
    # Crear el agente usando la nueva sintaxis
    agent = create_openai_tools_agent(
        llm=llm,
        tools=tools,
        prompt=prompt,
    )
    
    # Crear el ejecutor del agente
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True
    )
    
    # Ejecutar consultas
    print("=" * 70)
    print("AGENTE METEOROLÓGICO LANGCHAN + API LOCAL (CSV)")
    print("=" * 70)
    
    if api_available:
        print("✓ Conectado a API local: http://localhost:8000")
    else:
        print("⚠ Modo sin conexión: API local no disponible")
    
    print("-" * 70)
    
    test_queries = [
        "What's the weather in New York?",
        "How's the weather in Miami?",
        "Tell me about Los Angeles weather",
        "What's the temperature in Chicago?",
        "What's the weather like in Seattle?",
        "Dime el clima en Houston",
        "List the available US cities",
        "Show me weather statistics for the US",
        "How many people live in New York?",
        "tabacos en pinar del rio"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Consulta: {query}")
        print("-" * 50)
        
        try:
            result = agent_executor.invoke({"input": query})
            print(f"✅ Respuesta: {result['output']}")
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        print()

if __name__ == "__main__":
    main()
