import requests
import xml.etree.ElementTree as ET

def get_weather(location: str = "") -> str:
    """Fetches current weather for a location using wttr.in."""
    try:
        url = f"https://wttr.in/{location}?format=%C+%t"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            condition_and_temp = response.text.strip()
            loc_str = f" in {location}" if location else ""
            return f"The current weather{loc_str} is {condition_and_temp}."
        else:
            return "I couldn't fetch the weather right now."
    except Exception as e:
        return "I'm having trouble connecting to the weather service."

def get_news() -> str:
    """Fetches top news headlines from an RSS feed (e.g., BBC)."""
    try:
        url = "http://feeds.bbci.co.uk/news/rss.xml"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            root = ET.fromstring(response.content)
            headlines = []
            # Get the top 3 headlines
            for item in root.findall('./channel/item')[:3]:
                title = item.find('title').text
                headlines.append(title)
            
            if headlines:
                news_text = "Here are the top headlines: " + ". ".join(headlines) + "."
                return news_text
            else:
                return "I couldn't find any headlines."
        else:
            return "I couldn't fetch the news right now."
    except Exception as e:
        return "I'm having trouble connecting to the news service."
