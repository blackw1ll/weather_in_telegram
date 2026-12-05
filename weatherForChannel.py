import requests
import json
from datetime import datetime, timedelta
import telebot
import schedule
import time
import pytz
import os
from dotenv import load_dotenv
import random

load_dotenv()


weather_key = os.environ.get('WEATHER_KEY')
bot_key = os.environ.get('BOT_KEY')
chat_id = os.environ.get('CHAT_ID')
lat = os.environ.get('LATITUDE')
lon = os.environ.get('LONGITUDE')
bot = telebot.TeleBot(bot_key)
bot_id = bot.get_me().id

MESSAGE_TEMPLATES = {
    'Clear': [
        "☀️ {description}! A perfect day to deliver smiles (and packages).\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☀️ {description}! Dry roads, clear skies. Time to set a new delivery record.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☀️ {description}! Sunglasses on. Today you're not just a courier, you're a ray of sunshine.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☀️ {description}! The weather says \"go to the beach\". The orders say otherwise.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☀️ {description}! Free vitamin D with every delivery. Great weather for great tips.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☀️ {description}! Meet a grumpy customer? Blind them with your sunny mood.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☀️ {description}! The kind of day when the A/C is your best friend.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☀️ {description}! The sky is as clear as the conscience of someone who tips well.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☀️ {description}! Windows down, favorite playlist up.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☀️ {description}! Leave the rain gear at home. You won't need it.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%"
    ],
    'Clouds': [
        "☁️ {description}. The sun is working from home today. Solid working weather.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☁️ {description}. The sky is in power-saving mode. At least nothing shines in your eyes.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☁️ {description}. Weather for people who just want to get the job done. No surprises.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☁️ {description}. The clouds are in charge, but no drama is planned (yet).\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☁️ {description}. Not too hot, not wet yet. A classic working day.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☁️ {description}. The sun took a day off. Can't blame it.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☁️ {description}. A \"maybe\" kind of sky. For now it's a maybe-not on rain.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☁️ {description}. The sky is buffering, but the connection looks stable.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☁️ {description}. A grey sky is no reason for a grey mood. Just a reason to deliver faster.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "☁️ {description}. Feels like a Monday. You just have to get through it.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%"
    ],
    'Rain': [
        "🌧️ Heads up: {description}! {pop}% chance of getting soaked. Wet roads, brake early.\n🌡️ {temp}°C | 💨 Wind: {wind_speed} m/s, gusts up to {wind_gust} m/s",
        "🌧️ {description}! Aquaman mode on. Check your rain gear before you head out.\n🌡️ {temp}°C | 💨 Wind: {wind_speed} m/s, gusts up to {wind_gust} m/s",
        "🌧️ {description}! Today's shower is sponsored by the sky, with a {pop}% chance it gets heavy.\n🌡️ {temp}°C | 💨 Wind: {wind_speed} m/s, gusts up to {wind_gust} m/s",
        "🌧️ {description}! The city gets a free car wash. Watch out, the asphalt is extra slippery.\n🌡️ {temp}°C | 💨 Wind: {wind_speed} m/s, gusts up to {wind_gust} m/s",
        "🌧️ {description}! A day when the best part of the shift is getting back inside. Stay strong.\n🌡️ {temp}°C | 💨 Wind: {wind_speed} m/s, gusts up to {wind_gust} m/s",
        "🌧️ {description}! The sky is crying. We're not. Raincoats on, keep going.\n🌡️ {temp}°C | 💨 Wind: {wind_speed} m/s, gusts up to {wind_gust} m/s",
        "🌧️ {description}! Great weather... for ducks. For everyone else: a {pop}% chance of rain.\n🌡️ {temp}°C | 💨 Wind: {wind_speed} m/s, gusts up to {wind_gust} m/s",
        "🌧️ {description}! If a package gets wet, tell the customer those are tears of joy.\n🌡️ {temp}°C | 💨 Wind: {wind_speed} m/s, gusts up to {wind_gust} m/s",
        "🌧️ {description}! Difficulty level: expert. A spare pair of dry socks is strongly recommended.\n🌡️ {temp}°C | 💨 Wind: {wind_speed} m/s, gusts up to {wind_gust} m/s",
        "🌧️ {description}! Look on the bright side: no need to pay for a car wash.\n🌡️ {temp}°C | 💨 Wind: {wind_speed} m/s, gusts up to {wind_gust} m/s"
    ],
    'Snow': [
        "❄️ {description}! Winter is coming... no wait, it's here. Roads may be icy.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s",
        "❄️ {description}! Winter ninja mode: smooth moves, nothing sudden.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s",
        "❄️ {description}! Looks pretty, drives ugly. Make sure your tires (or boots) are ready.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s",
        "❄️ {description}! Time to pretend you're a snowmobile. Just try not to get stuck.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s",
        "❄️ {description}! Under that pretty snow there's ice. Braking distance is now more of a suggestion.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s",
        "❄️ {description}! If the customer lives up a hill... may the odds be ever in your favor.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s",
        "❄️ {description}! Perfect weather for hot chocolate. Deliveries first, though.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s",
        "❄️ {description}! Tips should be doubled today. Call it hazard pay.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s",
        "❄️ {description}! The streets are a winter wonderland. Don't become part of the scenery.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s",
        "❄️ {description}! Keep your distance: everyone on the road is figure skating today.\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s"
    ],
    'Drizzle': [
        "💧 {description}. Not a downpour, but it soaks you slowly. Waterproof gear advised.\n🌡️ {temp}°C | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%",
        "💧 {description}. The sneakiest rain: looks like nothing, feels like everything an hour later.\n🌡️ {temp}°C | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%"
    ],
    'Thunderstorm': [
        "⛈️ DANGER: {description}! Lightning is out there. This is no time to be a hero.\nFIND SHELTER NOW! Gusts up to {wind_gust} m/s.",
        "⛈️ DANGER: {description}! Zeus is angry. Don't argue with a god, wait it out.\nFIND SHELTER NOW! Gusts up to {wind_gust} m/s."
    ],
    'Mist': [
        "🌫️ {description}! Visibility is about as clear as my future plans: just {visibility} km. Lights on.\n🌡️ {temp}°C | Drive slowly, like a hedgehog in the fog.",
        "🌫️ {description}! Welcome to Silent Hill. Visibility is down to {visibility} km.\n🌡️ {temp}°C | Keep your distance, even if you can't see anyone."
    ],
    'Fog': [
        "🌫️ {description}! Visibility is about as clear as my future plans: just {visibility} km. Lights on.\n🌡️ {temp}°C | Drive slowly, like a hedgehog in the fog.",
        "🌫️ {description}! Welcome to Silent Hill. Visibility is down to {visibility} km.\n🌡️ {temp}°C | Keep your distance, even if you can't see anyone."
    ],
    'Squall': [
        "💨 High winds! {description}. Hold the wheel tight, gusts up to {wind_gust} m/s.\n🌡️ {temp}°C | Extra care on bridges and open roads!"
    ],
    'hot_weather': [
        "🥵 HEATWAVE! {temp}°C out there (feels like {feels_like}°C).\n💧 Drink plenty of water. Today's main enemy isn't traffic, it's dehydration."
    ],
    'cold_weather': [
        "🥶 FREEZING! {temp}°C on the thermometer (feels like {feels_like}°C).\n🧤 Dress in layers. Frostbite is no joke."
    ],
    'default': [
        "🤔 Strange weather today: \"{description}\".\n🌡️ {temp}°C (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%"
    ]
}

def makeRequestForecast():
    forecast_request = f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={weather_key}&units=metric&lang=en"
    print(forecast_request)
    req = requests.get(forecast_request, timeout=5)
    return req

def telegramSendForecast():
    report = FormatForecastForToday()
    bot.send_message(chat_id=chat_id, text=report)

def SelectForecastForToday():
    data = makeRequestForecast().json()
    counter = 0
    selected_data = []
    for each in data["list"]:
        selected_data.append(each)
        counter+=1
        if counter >= 2:
            break
    return selected_data

def formatSingleBlock(forecast_data):
    weather_condition = forecast_data['weather'][0]['main']
    template_options = MESSAGE_TEMPLATES.get(weather_condition,MESSAGE_TEMPLATES['default'])
    if isinstance(template_options, list):
        template = random.choice(template_options)
    else:
        template = template_options
    time_str = forecast_data['dt_txt'].split(' ')[1][:5]
    temp = round(forecast_data['main']['temp'])
    feels_like = round(forecast_data['main']['feels_like'])
    description = forecast_data['weather'][0]['description'].capitalize()
    wind_speed = round(forecast_data['wind']['speed'])
    wind_gust = round(forecast_data['wind']['gust'])
    pop = int(forecast_data['pop'] * 100)
    visibility = round(forecast_data.get('visibility', 10000) / 1000)

    format_args = {
        'time': time_str,
        'temp': temp,
        'feels_like': feels_like,
        'description': description,
        'wind_speed': wind_speed,
        'wind_gust': wind_gust,
        'pop': pop,
        'visibility': visibility
    }

    return template.format(**format_args)

def FormatForecastForToday():
    data = SelectForecastForToday()
    if not data or len(data) < 2:
        return "Could not get the weather forecast."
    data1 = data[0]
    data2 = data[1]
    start_time1_str = data1['dt_txt'].split(' ')[1][:5] 
    start_dt1 = datetime.fromisoformat(data1['dt_txt']) 
    end_dt1 = start_dt1 + timedelta(hours=3)
    end_time1_str = end_dt1.strftime('%H:%M') 
    header1 = f"🕒 **Forecast for {start_time1_str} - {end_time1_str}**\n"
    body1 = formatSingleBlock(data1)
    
    start_time2_str = data2['dt_txt'].split(' ')[1][:5] 
    start_dt2 = datetime.fromisoformat(data2['dt_txt'])
    end_dt2 = start_dt2 + timedelta(hours=3)
    end_time2_str = end_dt2.strftime('%H:%M')
    header2 = f"🕒 **Forecast for {start_time2_str} - {end_time2_str}**\n"
    body2 = formatSingleBlock(data2)
    
    final_report = (
        "Weather forecast for Warsaw:\n\n"
        f"{header1}{body1}"
        "\n\n"
        f"{header2}{body2}"
    )
    return final_report


schedule.every().day.at("06:00", "Europe/Warsaw").do(telegramSendForecast)
schedule.every().day.at("12:00", "Europe/Warsaw").do(telegramSendForecast)
schedule.every().day.at("18:00", "Europe/Warsaw").do(telegramSendForecast)

while True:
    schedule.run_pending()
    time.sleep(60)