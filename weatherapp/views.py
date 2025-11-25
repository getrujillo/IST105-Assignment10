import os
import requests
import random
from django.shortcuts import render
from .forms import ContinentForm
from pymongo import MongoClient
from datetime import datetime
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Obtener API key
OPENWEATHER_API_KEY = os.getenv('OPENWEATHERMAP_API_KEY')

# IP privada de MongoDB-EC2
MONGODB_HOST = '172.31.30.244'


def continent_search(request):
    """Vista principal para buscar países y clima por continente"""
    if request.method == 'POST':
        form = ContinentForm(request.POST)
        if form.is_valid():
            continent = form.cleaned_data['continent']
            
            try:
                # Llamar a REST Countries API
                countries_response = requests.get(
                    f'https://restcountries.com/v3.1/region/{continent}',
                    timeout=10
                )
                countries_response.raise_for_status()
                countries_data = countries_response.json()
                
                # Seleccionar 5 países aleatorios
                random_countries = random.sample(
                    countries_data, 
                    min(5, len(countries_data))
                )
                
                results = []
                
                # Procesar cada país
                for country in random_countries:
                    country_name = country['name']['common']
                    capital = country.get('capital', ['N/A'])[0] if country.get('capital') else 'N/A'
                    population = country.get('population', 'N/A')
                    
                    # Obtener clima de la capital
                    weather_data = get_weather(capital)
                    
                    result = {
                        'country': country_name,
                        'capital': capital,
                        'population': population,
                        'temperature': weather_data.get('temperature', 'Error'),
                        'description': weather_data.get('description', 'Could Not Fetch Weather')
                    }
                    
                    results.append(result)
                    
                    # Guardar en MongoDB
                    save_to_mongodb(result, continent)
                
                return render(request, 'search_results.html', {
                    'results': results,
                    'continent': continent
                })
                
            except requests.exceptions.RequestException as e:
                return render(request, 'continent_form.html', {
                    'form': form,
                    'error': f'Error fetching countries: {str(e)}'
                })
            except Exception as e:
                return render(request, 'continent_form.html', {
                    'form': form,
                    'error': f'Unexpected error: {str(e)}'
                })
    else:
        form = ContinentForm()
    
    return render(request, 'continent_form.html', {'form': form})


def get_weather(city):
    """Obtener clima de una ciudad usando OpenWeatherMap API"""
    if not OPENWEATHER_API_KEY:
        return {
            'temperature': 'Error',
            'description': 'API key not configured'
        }
    
    if city == 'N/A':
        return {
            'temperature': 'N/A',
            'description': 'No capital available'
        }
    
    try:
        url = f'https://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric'
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        return {
            'temperature': round(data['main']['temp'], 2),
            'description': data['weather'][0]['description']
        }
    except requests.exceptions.HTTPError as e:
        return {
            'temperature': 'Error',
            'description': f'HTTP Error: {e.response.status_code}'
        }
    except Exception as e:
        return {
            'temperature': 'Error',
            'description': f'Could Not Fetch Weather: {str(e)}'
        }


def save_to_mongodb(data, continent):
    """Guardar resultado en MongoDB"""
    try:
        # Conectar a MongoDB
        client = MongoClient(f'mongodb://{MONGODB_HOST}:27017/', serverSelectionTimeoutMS=5000)
        db = client['weather_db']
        collection = db['searches']
        
        # Agregar información adicional
        data['continent'] = continent
        data['timestamp'] = datetime.now()
        
        # Insertar documento
        collection.insert_one(data)
        client.close()
        
    except Exception as e:
        print(f"MongoDB error: {str(e)}")


def view_history(request):
    """Ver historial de búsquedas desde MongoDB"""
    try:
        client = MongoClient(f'mongodb://{MONGODB_HOST}:27017/', serverSelectionTimeoutMS=5000)
        db = client['weather_db']
        collection = db['searches']
        
        # Obtener últimas 20 búsquedas
        history = list(collection.find().sort('timestamp', -1).limit(20))
        client.close()
        
        return render(request, 'history.html', {'history': history})
        
    except Exception as e:
        return render(request, 'history.html', {
            'error': f'Database error: {str(e)}'
        })
