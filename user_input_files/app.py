from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langchain_core.prompts import ChatPromptTemplate
import os

# Configurar tu API key de OpenRouter
os.environ["OPENAI_API_KEY"] = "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"  # OpenRouter usa OpenAI-compatible API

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
def get_porciento_apagones(city: str) -> str:
    """Get apagones for a given city. Input should be a city name."""
    porciento_apagones = {
        "pinar del rio": "100",
        "artemisa": "79",
        "habana": "3",
        "guantanamo": "99"
    }
    
    city_lower = city.lower()
    return porciento_apagones.get(city_lower, f"Apagones for {city} not available. It's probably nice!")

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

def main():
    # Inicializar el modelo con OpenRouter
    llm = ChatOpenAI(
        model="openai/gpt-oss-120b",  # Modelo gratuito en OpenRouter
        # model="openai/gpt-oss-120b",  # Modelo gratuito en OpenRouter
        temperature=0.7,
        api_key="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",  # Tu API key de OpenRouter
        base_url="https://openrouter.ai/api/v1"  # OpenRouter endpoint
    )
    
    # Definir las herramientas
    tools = [get_weather, get_population, get_porciento_apagones]
    
    # Crear el prompt template
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant. Use tools when available."),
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
        verbose=True,  # Para ver el proceso paso a paso
        handle_parsing_errors=True  # Manejar errores de parsing
    )
    
    # Ejecutar consultas
    print("=" * 60)
    print("AGENTE CON ChatOpenAI + OpenRouter")
    print("=" * 60)
    
    test_queries = [
        "What's the weather in San Francisco?",
        "How many people live in New York?",
        "Tell me about Tokyo - both weather and population",
        "What's the weather like in Paris?", # Ciudad no en la base de datos
        "apagones en pinar del rio"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Consulta: {query}")
        print("-" * 40)
        
        try:
            result = agent_executor.invoke({"input": query})
            print(f"✅ Respuesta: {result['output']}")
        except Exception as e:
            print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    main()