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
        """☀️ **{description}!** Looks like a perfect day to deliver smiles (and packages).
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☀️ **{description}!** Roads are dry, skies are clear. Time to set some new delivery records.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☀️ **{description}!** Sunglasses on. Today, you're not just a courier, you're a ray of sunshine.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☀️ **{description}!** The weather is whispering "go to the beach". But we know those orders won't deliver themselves.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☀️ **{description}!** Get your daily dose of Vitamin D! Great weather for great tips.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☀️ **{description}!** If you see someone in a bad mood, just blind them with your sunny disposition.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☀️ **{description}!** The kind of day when the A/C in your vehicle is your best friend.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☀️ **{description}!** The sky is as clear as the conscience of someone who tips well.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☀️ **{description}!** Perfect weather for cruising with your favorite tunes on full blast.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☀️ **{description}!** Leave the rain gear at home. You will absolutely not be needing it.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%"""
    ],
    'Clouds': [
        """☁️ **{description}**. The sun decided to work from home today. Decent working weather.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☁️ **{description}**. The sky is on power-saving mode. At least it's not blinding you.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☁️ **{description}**. Weather for those who just want to get the job done. No surprises.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☁️ **{description}**. Clouds are in charge, but they're not planning any drama (yet).
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☁️ **{description}**. The perfect balance: not too hot, not yet wet. Just a classic day.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☁️ **{description}**. The sun's taking a personal day. Can't blame it.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☁️ **{description}**. A "maybe" kind of weather. But for now, it's a maybe "no" on rain.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☁️ **{description}**. The sky is buffering... but the connection seems stable for now.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☁️ **{description}**. Grey skies are no reason for a grey mood. Just a reason for faster deliveries.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """☁️ **{description}**. Today's weather looks like a typical Monday. You just have to get through it.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%"""
    ],
    'Rain': [
        """🌧️ **Heads up, {description}!** And... it begins. **{pop}%** chance of getting soaked. Roads are wet, brake early.
        🌡️ **{temp}°C** | 💨 Wind: {wind_speed} m/s with gusts up to **{wind_gust} m/s**""",
        """🌧️ **{description}!** Time to engage 'Aquaman' mode. Make sure your rain gear is on point.
        🌡️ **{temp}°C** | 💨 Wind: {wind_speed} m/s with gusts up to **{wind_gust} m/s**""",
        """🌧️ **{description}!** Today's shower is sponsored by the sky. A **{pop}%** chance it's a heavy one.
        🌡️ **{temp}°C** | 💨 Wind: {wind_speed} m/s with gusts up to **{wind_gust} m/s**""",
        """🌧️ **{description}!** The city is getting a free car wash. Be careful, the asphalt is extra slippery.
        🌡️ **{temp}°C** | 💨 Wind: {wind_speed} m/s with gusts up to **{wind_gust} m/s**""",
        """🌧️ **{description}!** The kind of day when 'returning to base' is the best part of the job. Stay strong out there.
        🌡️ **{temp}°C** | 💨 Wind: {wind_speed} m/s with gusts up to **{wind_gust} m/s**""",
        """🌧️ **{description}!** The sky is crying. We are not. We just put on our raincoats and keep going.
        🌡️ **{temp}°C** | 💨 Wind: {wind_speed} m/s with gusts up to **{wind_gust} m/s**""",
        """🌧️ **{description}!** Great weather... if you're a duck. For the rest of us, there's a **{pop}%** chance of precipitation.
        🌡️ **{temp}°C** | 💨 Wind: {wind_speed} m/s with gusts up to **{wind_gust} m/s**""",
        """🌧️ **{description}!** If the package gets wet, just tell the client they are tears of joy.
        🌡️ **{temp}°C** | 💨 Wind: {wind_speed} m/s with gusts up to **{wind_gust} m/s**""",
        """🌧️ **{description}!** Today's difficulty level: Expert. A spare pair of dry socks is highly recommended.
        🌡️ **{temp}°C** | 💨 Wind: {wind_speed} m/s with gusts up to **{wind_gust} m/s**""",
        """🌧️ **{description}!** At least you don't have to pay for a car wash. Gotta find the silver lining.
        🌡️ **{temp}°C** | 💨 Wind: {wind_speed} m/s with gusts up to **{wind_gust} m/s**"""
    ],
    'Snow': [
        """❄️ **{description}!** Winter is coming... oh wait, it's here. Roads might be icy.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s""",
        """❄️ **{description}!** Time to activate 'Winter Ninja' mode. Move smoothly, no sudden moves.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s""",
        """❄️ **{description}!** Looks pretty, drives ugly. Make sure your tires (or boots) are up for the task.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s""",
        """❄️ **{description}!** Time to pretend you're a snowmobile. Just try not to get stuck.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s""",
        """❄️ **{description}!** Remember: beneath that beautiful snow lies treacherous ice. Your brake distance is now a suggestion.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s""",
        """❄️ **{description}!** If the client lives on a hill... may the odds be ever in your favor.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s""",
        """❄️ **{description}!** Perfect weather for a cup of hot chocolate. But first, deliveries.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s""",
        """❄️ **{description}!** Tips should be doubled today. Call it 'hazard pay'.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s""",
        """❄️ **{description}!** The streets are turning into a winter wonderland. Try not to become a casualty of it.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s""",
        """❄️ **{description}!** Keep your distance. Everyone on the road is a bit of a 'cow on ice' today.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s"""
    ],
    'Drizzle': [
        """💧 **{description}**. Not a downpour, but it's the kind of rain that gets you soaked over time. Waterproof gear advised.
        🌡️ **{temp}°C** | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%""",
        """💧 **{description}**. The most treacherous type of rain: looks like nothing, feels like everything after an hour.
        🌡️ **{temp}°C** | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%"""
    ],
    'Thunderstorm': [
        """⛈️ **DANGER, {description}!** The sky is throwing a tantrum with lightning. This is no time to be a hero.
        **FIND SHELTER IMMEDIATELY!** Strong gusts up to **{wind_gust} m/s**.""",
        """⛈️ **DANGER, {description}!** Zeus is angry. Don't argue with a god - wait for the storm to pass.
        **FIND SHELTER IMMEDIATELY!** Strong gusts up to **{wind_gust} m/s**."""
    ],
    'Mist': [
        """🌫️ **{description}!** Visibility is about as clear as my future plans. Just **{visibility} km**. Turn on your lights.
        🌡️ **{temp}°C** | Driving carefully, like a hedgehog in the fog.""",
        """🌫️ **{description}!** Welcome to Silent Hill. Visibility is down to **{visibility} km**. Be extra cautious.
        🌡️ **{temp}°C** | Keep your distance, even if you can't see anyone."""
    ],
    'Fog': [
        """🌫️ **{description}!** Visibility is about as clear as my future plans. Just **{visibility} km**. Turn on your lights.
        🌡️ **{temp}°C** | Driving carefully, like a hedgehog in the fog.""",
        """🌫️ **{description}!** Welcome to Silent Hill. Visibility is down to **{visibility} km**. Be extra cautious.
        🌡️ **{temp}°C** | Keep your distance, even if you can't see anyone."""
    ],
    'Squall': [
        """💨 **High winds!** {description}. Hold on to your steering wheel, gusts up to **{wind_gust} m/s**.
        🌡️ **{temp}°C** | Be extra careful on bridges and open roads!"""
    ],
    'hot_weather': [
        """🥵 **HEATWAVE!** It's **{temp}°C** out there (but it feels like {feels_like}°C).
        💧 Drink plenty of water. Your main enemy today isn't traffic, it's dehydration."""
    ],
    'cold_weather': [
        """🥶 **FREEZING!** The thermometer shows **{temp}°C** (but it feels like {feels_like}°C).
        🧤 Dress in layers. Frostbite is no joke."""
    ],
    'default': [
        """🤔 The weather today is... weird: **"{description}"**.
        🌡️ **{temp}°C** (feels like {feels_like}°C) | 💨 Wind: {wind_speed} m/s | 💧 Precip: {pop}%"""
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
        return "Не вдалося отримати прогноз погоди."
    data1 = data[0]
    data2 = data[1]
    start_time1_str = data1['dt_txt'].split(' ')[1][:5] 
    start_dt1 = datetime.fromisoformat(data1['dt_txt']) 
    end_dt1 = start_dt1 + timedelta(hours=3)
    end_time1_str = end_dt1.strftime('%H:%M') 
    header1 = f"🕒 **Прогноз на {start_time1_str} - {end_time1_str}**\n"
    body1 = formatSingleBlock(data1)
    
    start_time2_str = data2['dt_txt'].split(' ')[1][:5] 
    start_dt2 = datetime.fromisoformat(data2['dt_txt'])
    end_dt2 = start_dt2 + timedelta(hours=3)
    end_time2_str = end_dt2.strftime('%H:%M')
    header2 = f"🕒 **Прогноз на {start_time2_str} - {end_time2_str}**\n"
    body2 = formatSingleBlock(data2)
    
    final_report = (
        "Прогноз погоди у Варшаві:\n\n"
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