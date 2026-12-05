# Weather in Telegram

A small Python bot that posts a weather forecast to a Telegram channel three times a day.
Data comes from the [OpenWeatherMap](https://openweathermap.org/) 5-day / 3-hour forecast API.

Each post covers the **next two 3-hour windows** and picks a random, light-hearted message for the
weather type (clear, clouds, rain, snow, drizzle, thunderstorm, mist/fog, squall). The messages are
written with couriers and drivers in mind: road conditions, rain gear, visibility, wind gusts.

Example post (one of the two blocks):

```
Прогноз погоди у Варшаві:

🕒 **Прогноз на 12:00 - 15:00**
🌧️ **Light rain!** The city is getting a free car wash. Be careful, the asphalt is extra slippery.
🌡️ **9°C** | 💨 Wind: 4 m/s with gusts up to **8 m/s**
```

## Features

- Scheduled posts at **06:00, 12:00 and 18:00** (Europe/Warsaw time).
- About 50 message templates across 9 weather types, chosen at random so posts don't repeat.
- Temperature, "feels like", wind and gusts, chance of precipitation, visibility.
- Keys and IDs are read from a `.env` file, nothing secret lives in the code.

## Requirements

- Python 3.9+
- A Telegram bot token: create a bot with [@BotFather](https://t.me/BotFather).
- A free OpenWeatherMap API key: [openweathermap.org/api](https://openweathermap.org/api).

## Setup

```sh
git clone https://github.com/blackw1ll/weather_in_telegram.git
cd weather_in_telegram
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # then fill in your values
```

`.env` settings:

| Variable | What it is |
|---|---|
| `WEATHER_KEY` | OpenWeatherMap API key |
| `BOT_KEY` | Telegram bot token from @BotFather |
| `CHAT_ID` | Channel to post to: `@your_channel` or its numeric ID (e.g. `-100…`) |
| `LATITUDE`, `LONGITUDE` | Location of the forecast |

Add the bot to your channel as an **administrator** with the right to post messages.

## Run

```sh
python3 weatherForChannel.py
```

The script runs forever and posts on schedule. To keep it running on a server, use `tmux`/`screen`,
or a systemd service:

```ini
# /etc/systemd/system/weather-bot.service
[Unit]
Description=Weather in Telegram bot
After=network-online.target

[Service]
WorkingDirectory=/path/to/weather_in_telegram
ExecStart=/path/to/weather_in_telegram/.venv/bin/python weatherForChannel.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## Customizing

Everything is in `weatherForChannel.py`:

- **Schedule and time zone:** the `schedule.every().day.at(...)` lines at the bottom.
- **City name in the header:** `FormatForecastForToday()` (currently Warsaw, in Ukrainian).
- **Messages:** the `MESSAGE_TEMPLATES` dictionary. Placeholders: `{description}`, `{temp}`,
  `{feels_like}`, `{wind_speed}`, `{wind_gust}`, `{pop}`, `{visibility}`, `{time}`.

## Known limitations

- The header is in Ukrainian and the messages are in English.
- Messages use `**bold**`, but they are sent without a parse mode, so Telegram shows the asterisks as is.
- The script prints the full API request URL, including the OpenWeatherMap key, to the console.
  Don't share its logs.
- If a forecast entry has no wind gust value, formatting fails for that post.

## License

[MIT](LICENSE). Weather data: © OpenWeatherMap, used under their
[terms](https://openweathermap.org/terms).
